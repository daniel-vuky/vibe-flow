#!/usr/bin/env python3
"""Writes one plugin per tool from src/. With --check it only compares.

Python 3.9, standard library only. src/README.md explains the source.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, NamedTuple

LEAVE = {"__pycache__", ".DS_Store"}
VENDORED = "skills/security-audit/"  # an unchanged copy of another project
ONLY = re.compile(r"^<!-- only: ([a-z]+) -->$")
END_ONLY = "<!-- end only -->"
NAMED = re.compile(r"\{\{(command|skill|agent):([a-z-]+)\}\}")
VALUE = re.compile(r"\{\{([a-z_]+)\}\}")
FOLDER = re.compile(r"plugins/[a-z0-9-]+")  # the build deletes what it did not write there
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


class Stop(Exception):
    """The source is wrong. Nothing was written."""


class File(NamedTuple):
    content: bytes
    executable: bool


def files_in(folder: Path) -> Dict[str, Path]:
    return {
        path.relative_to(folder).as_posix(): path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not LEAVE & set(path.relative_to(folder).parts)
    }


def read(path: Path) -> File:
    return File(path.read_bytes(), bool(path.stat().st_mode & 0o100))


def for_tool(text: str, tool: str, tools: List[str], where: str) -> str:
    """Drops what is only for another tool."""
    for name in tools:
        text = re.sub(r"\{\{" + name + r":(.*?)\}\}", (lambda m: m[1]) if name == tool else "", text)
    kept, now = [], ""
    for number, line in enumerate(text.split("\n"), 1):
        match = ONLY.match(line)
        if match:
            now = match[1]
            if now not in tools:
                raise Stop(f"{where}:{number}: there is no tool '{now}'")
        elif line == END_ONLY:
            if not now:
                raise Stop(f"{where}:{number}: 'end only' without a start")
            now = ""
        elif now in ("", tool):
            kept.append(line)
    if now:
        raise Stop(f"{where}: 'only: {now}' is never closed")
    return "\n".join(kept)


class Host:
    def __init__(self, root: Path, name: str, tools: List[str]):
        self.name, self.tools = name, tools
        self.core = root / "src" / "core"
        self.own = root / "src" / "hosts" / name / "files"
        self.settings = json.loads((root / "src" / "hosts" / name / "host.json").read_text(encoding="utf-8"))
        if not FOLDER.fullmatch(self.settings["folder"]):
            raise Stop(f"{name}: the folder '{self.settings['folder']}' is not one directly in plugins/")
        self.folder = root / self.settings["folder"]
        self.version = (root / "src" / "version").read_text(encoding="utf-8").strip()
        self.everything = set(files_in(self.core))
        for tool in tools:
            self.everything |= set(files_in(root / "src" / "hosts" / tool / "files"))

    def render(self, text: str, where: str) -> str:
        text = for_tool(text, self.name, self.tools, where)
        text = NAMED.sub(lambda m: self.settings["names"].get(m[1], m[0]).replace("{}", m[2]), text)
        text = VALUE.sub(lambda m: self.settings["values"].get(m[1], m[0]), text)
        left = re.search(r"\{\{.*", text)
        if left:
            raise Stop(f"{where}: unknown placeholder {left[0][:60]}")
        return text

    def with_frontmatter(self, text: str, name: str) -> str:
        found = FRONTMATTER.match(text)
        if not found:
            return text
        if name.split("/")[0] in self.settings.get("without_frontmatter", []):
            return text[found.end() :].lstrip("\n")
        head = "\n".join([found[1], *self.settings["frontmatter"].get(name, [])])
        extra = self.settings.get("preamble", "") if name.startswith("skills/") else ""
        return f"---\n{head}\n---\n" + (f"\n{extra}\n" if extra else "") + text[found.end() :]

    def files(self) -> Dict[str, File]:
        result: Dict[str, File] = {}
        commands = {}
        left_out = tuple(self.settings.get("left_out", []))
        for name, path in files_in(self.core).items():
            if name == "templates/block.md" or (left_out and name.startswith(left_out)):
                continue
            result[name] = read(path)
            if name.endswith(".md") and not name.startswith(VENDORED):
                text = path.read_text(encoding="utf-8")
                for kind, used in NAMED.findall(for_tool(text, self.name, self.tools, name)):
                    commands.setdefault(name, set()).add(f"agents/{used}.md" if kind == "agent" else f"skills/{used}/SKILL.md")
                text = self.with_frontmatter(self.render(text, name), name)
                result[name] = File(text.encode(), result[name].executable)
        for name, path in files_in(self.own).items():
            if name in result:
                raise Stop(f"{self.name}: {name} is in src/core too")
            result[name] = read(path)
            if name.endswith(".md") and not name.startswith("templates/blocks/"):
                command = re.escape(self.settings["names"]["command"]).replace(r"\{\}", "([a-z][a-z-]*)")
                commands[name] = {f"skills/{used}/SKILL.md" for used in re.findall(command, path.read_text(encoding="utf-8"))}
        manifest = self.settings["manifest"]
        result[manifest] = File(result[manifest].content.replace(b"{{version}}", self.version.encode()), False)
        for name, content in self.settings.get("generated", {}).items():
            result[name] = File((json.dumps(content, indent=2, ensure_ascii=False) + "\n").encode(), False)
        for skill in sorted({name.split("/")[1] for name in result if name.startswith("skills/")}):
            for name, text in self.settings.get("in_each_skill", {}).items():
                result[f"skills/{skill}/{name}"] = File(text.encode(), False)
        self.check(result, commands)
        return result

    def check(self, result: Dict[str, File], commands: Dict[str, set]) -> None:
        for name, used in commands.items():
            for path in sorted(used - {f"skills/{command}/SKILL.md" for command in self.settings["missing"]}):
                if path not in result:
                    raise Stop(f"{self.name}: {name} names what is in {path}, which this plugin does not have")
        for name in self.settings.get("forbidden_files", []):
            if name in result:
                raise Stop(f"{self.name}: {name} must not be in this plugin")
        elsewhere = {Path(name).name for name in self.everything} - {Path(name).name for name in result}
        for name, file in result.items():
            if not name.endswith(".md") or name.startswith((VENDORED, "templates/blocks/")):
                continue
            text = file.content.decode()
            for path in re.findall(re.escape(self.settings["values"]["root"]) + r"/([\w./-]+\.\w+)", text):
                if path not in result:
                    raise Stop(f"{self.name}: {name} names {path}, which this plugin does not have")
            for word in re.findall(r"`(?:[\w.-]+/)*([\w-]+\.(?:md|py))`", text):
                if word in elsewhere and word != "block.md":
                    raise Stop(f"{self.name}: {name} names {word}, which only another tool has")
            for allowed in self.settings["allowed"]:
                text = text.replace(allowed, "")
            for pattern in self.settings["forbidden"]:
                found = re.search(pattern, text)
                if found:
                    line = text[: found.start()].count("\n") + 1
                    raise Stop(f"{self.name}: {name}:{line} still has '{found[0]}'")
        blocks = [name for name in result if name.startswith("templates/blocks/")]
        for name in blocks:
            if not Path(name).stem.isdigit():
                raise Stop(f"{self.name}: {name} has no number for a name")
        newest = max(blocks, key=lambda name: int(Path(name).stem))
        block = self.render((self.core / "templates" / "block.md").read_text(encoding="utf-8"), "templates/block.md")
        if result[newest].content.decode() != block:
            raise Stop(f"{self.name}: templates/block.md differs from the released {newest}. A change gets a new number")


def run(root: Path, check: bool) -> List[str]:
    """The files that differ from what is on disk. Writes them, unless it only checks."""
    tools = sorted(path.parent.name for path in (root / "src" / "hosts").glob("*/host.json"))
    hosts = [Host(root, tool, tools) for tool in tools]
    if len({host.folder for host in hosts}) < len(hosts):
        raise Stop("two tools have the same folder")
    wanted = {host.folder: host.files() for host in hosts}  # all of it first, so a mistake writes nothing
    differ = []
    for folder, files in wanted.items():
        there = files_in(folder)
        for name in sorted(set(files) | set(there)):
            path = folder / name
            if name in files and name in there and read(path) == files[name]:
                continue
            differ.append(path.relative_to(root).as_posix())
            if check:
                continue
            if name not in files:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(files[name].content)
            path.chmod(0o755 if files[name].executable else 0o644)
    return differ


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing; fail when plugins/ is not what the build writes")
    args = parser.parse_args()
    try:
        differ = run(Path(__file__).resolve().parent.parent, args.check)
    except Stop as why:
        print(f"stopped: {why}")
        return 2
    for name in differ:
        print(("differs: " if args.check else "wrote: ") + name)
    return 1 if args.check and differ else 0


if __name__ == "__main__":
    sys.exit(main())
