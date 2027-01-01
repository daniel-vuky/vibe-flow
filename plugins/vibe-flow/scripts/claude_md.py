"""Works out what setup would change in a project. Reads only; claude_md_apply.py writes.

What differs between the tools this plugin is made for is in host.json, which the build writes.
Python 3.9, standard library only: this runs on the owner's machine.
"""

import argparse
import difflib
import hashlib
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

BLOCKS = Path(__file__).resolve().parent.parent / "templates" / "blocks"
try:
    HOST = json.loads((Path(__file__).resolve().parent / "host.json").read_text(encoding="utf-8"))
except (OSError, ValueError) as why:
    print(f"refused: this plugin is not complete: {why}. Install it again.")
    raise SystemExit(2)
RULES = HOST["targets"][0]
BEGIN = re.compile(r"^<!-- vibe-flow:begin " + HOST["marker"] + r"version=(\d+) -->\s*$")
OTHER_BEGIN = re.compile(r"^\s*<!-- vibe-flow:begin " + HOST["other"]["marker"] + r"version=\d+ -->\s*$")
END = re.compile(r"^<!-- vibe-flow:end -->\s*$")
MARKER = re.compile(r"^\s*<!--\s*vibe-flow:")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
SETTING = re.compile(r"^\s*[-*]\s+[*`]*([A-Za-z_]+)[*`]*\s*:[*`]*\s*(.*?)\s*$")
SETTINGS_HEADING = "## Flow settings"
OVERRIDES_HEADING = "## Project overrides"
UNSET = "unset"
PROJECT_SECTIONS = """

## Project overrides

<!-- Rules of this project that differ from the shared ones, and why. -->

## Commands

<!-- How to run, test, lint and build. -->

## Architecture

<!-- A few lines, and links to the ADRs. -->"""
DEFAULTS = [
    ("chat_language", "Vietnamese"),
    ("code_model", HOST["code_model"]),
    ("review_model", HOST["review_model"]),
    ("tracker", UNSET),
    ("tracker_project", UNSET),
    ("tracker_statuses", "Backlog, Ready, In progress, In review, Done"),
    ("assignee", UNSET),
    ("code_graph", UNSET),
]
# Where the planning documents are: a file or folder in the project, or "none".
DOCUMENTS = {
    "brief": "docs/product/brief.md",
    "use_cases": "docs/use-cases",
    "ui_design": "docs/ui-design",
    "adrs": "docs/decisions",
}


class Refused(Exception):
    """Setup cannot go on until the owner fixes or decides something."""


@dataclass
class Change:
    path: Path
    old: Optional[bytes]
    new: bytes


@dataclass
class Plan:
    state: str
    target: Path
    changes: List[Change] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    hand_edits: str = ""

    def id(self) -> str:
        """Names exactly this result, so what is written is what was approved."""
        digest = hashlib.sha256()
        for change in self.changes:
            for part in (str(change.path).encode(), change.old or b"", change.new):
                digest.update(len(part).to_bytes(8, "big") + part)
            digest.update(b"new" if change.old is None else b"existing")
        return digest.hexdigest()[:16]


def normal(text: str) -> str:
    return text.replace("\r\n", "\n").strip("\n")


def released(version: int) -> str:
    path = BLOCKS / f"{version}.md"
    if not path.is_file():
        raise Refused(
            f"The block says version {version}, which this plugin does not know. Update the plugin first."
        )
    return normal(path.read_text(encoding="utf-8"))


def latest() -> int:
    return max(int(p.stem) for p in BLOCKS.glob("*.md") if p.stem.isdigit())


def render_block() -> str:
    version = latest()
    return f"<!-- vibe-flow:begin {HOST['marker']}version={version} -->\n{released(version)}\n<!-- vibe-flow:end -->"


def outside_fences(lines: List[str]) -> List[bool]:
    """For each line, whether it is ordinary Markdown rather than part of a code fence."""
    result, fence = [], ""
    for line in lines:
        match = FENCE.match(line)
        if fence:
            result.append(False)
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match and not (match[1][0] == "`" and "`" in match[2]):
            fence = match[1]
            result.append(False)
        else:
            result.append(True)
    return result


def find_block(lines: List[str]) -> Optional[Tuple[int, int]]:
    plain = outside_fences(lines)
    markers = [i for i, line in enumerate(lines) if plain[i] and MARKER.match(line)]
    # An open fence could hide a real block or settings, and would swallow new ones.
    if not outside_fences(lines + [""])[-1]:
        raise Refused("The file has a code fence that is never closed. Close it first.")
    if not markers:
        return None
    if len(markers) == 2 and BEGIN.match(lines[markers[0]]) and END.match(lines[markers[1]]):
        return markers[0], markers[1]
    where = ", ".join(str(i + 1) for i in markers)
    raise Refused(f"The vibe-flow markers are damaged or repeated (lines {where}). There must be one begin and one end.")


def section(lines: List[str], heading: str) -> Optional[Tuple[int, int]]:
    """The heading's line and the line after its last one."""
    plain = outside_fences(lines)
    starts = [i for i, line in enumerate(lines) if plain[i] and line.strip().lower() == heading.lower()]
    if not starts:
        return None
    if len(starts) > 1:
        raise Refused(f"'{heading}' appears more than once (lines {', '.join(str(i + 1) for i in starts)}).")
    for i in range(starts[0] + 1, len(lines)):
        if plain[i] and (re.match(r"^#{1,2}\s", lines[i]) or MARKER.match(lines[i])):
            return starts[0], i
    return starts[0], len(lines)


def last_text(lines: List[str], start: int, end: int) -> int:
    while end > start + 1 and not lines[end - 1].strip():
        end -= 1
    return end


def document_defaults(root: Path, notes: List[str]) -> Dict[str, str]:
    result, named = dict(DOCUMENTS), root / ".adr-dir"
    if named.is_file():
        folder = (named.read_text("utf-8", "replace").strip().splitlines() or [""])[0].strip()
        try:
            result["adrs"] = inside_path(root, "adrs", folder)
        except Refused as why:
            notes.append(f".adr-dir was not used. {why}")
    return result


def inside_path(root: Path, key: str, value: str) -> str:
    path = Path(value)
    odd = value.lower() == "none" or re.search(r"\s#|[\x00-\x1f`*\ufffd]", value)
    try:
        if odd or path.is_absolute() or ".." in path.parts or root not in (root / path).resolve().parents:
            raise Refused(f"{key}: '{value}' is not a path inside the project that can be used here.")
    except (OSError, RuntimeError):  # links that go round
        raise Refused(f"{key}: '{value}' cannot be followed.")
    return path.as_posix()


def document_path(root: Path, key: str, value: str, default: str) -> str:
    """The owner's path as it is stored; refuses one that leads nowhere."""
    if value.lower() == "none":
        return "none"
    path = inside_path(root, key, value)
    if path != default and not (root / path).exists():
        raise Refused(f"{key}: '{value}' does not exist.")
    return path


def merge_settings(
    lines: List[str], wanted: Dict[str, str], replace: Set[str], notes: List[str], documents: Dict[str, str]
) -> List[str]:
    values = {**dict(DEFAULTS), **documents, **wanted}
    found = section(lines, SETTINGS_HEADING)
    if found is None:
        listing = [f"- {key}: {value}" for key, value in values.items()]
        block = find_block(lines)
        if block:
            return lines[: block[0]] + [SETTINGS_HEADING, "", *listing, ""] + lines[block[0] :]
        return lines + ["", SETTINGS_HEADING, "", *listing]
    start, end = found
    result, present = list(lines), set()
    plain = outside_fences(lines)
    for i in range(start + 1, end):
        match = SETTING.match(lines[i]) if plain[i] else None
        if not match:
            continue
        key = match[1].lower()
        value = re.split(r"\s+#", match[2])[0].strip().strip("`*")
        comment = re.search(r"\s+#.*$", match[2])
        present.add(key)
        if key in wanted and value != wanted[key]:
            if key in replace or value in ("", UNSET, documents.get(key)) or value.startswith("<"):
                result[i] = f"- {key}: {wanted[key]}" + ("  " + comment[0].strip() if comment else "")
            else:
                notes.append(f"{key} is already '{value}'; '{wanted[key]}' was not written.")
    missing = [f"- {key}: {value}" for key, value in values.items() if key not in present]
    at = last_text(result, start, end)
    if at == start + 1 and missing:
        missing.insert(0, "")
    return result[:at] + missing + result[at:]


def add_overrides(lines: List[str], text: str) -> List[str]:
    addition = normal(text).split("\n")
    if any(MARKER.match(line) for line in addition):
        raise Refused("The text for Project overrides contains a vibe-flow marker.")
    found = section(lines, OVERRIDES_HEADING)
    if found:
        if any(lines[i : i + len(addition)] == addition for i in range(*found)):
            return lines
        at = last_text(lines, *found)
        return lines[:at] + ["", *addition] + lines[at:]
    block = find_block(lines)
    assert block is not None
    after = block[1] + 1
    return lines[:after] + ["", OVERRIDES_HEADING, "", *addition] + lines[after:]


def new_file(name: str, imports: bool) -> List[str]:
    text = f"# {name}\n\n"
    if imports:
        text += f"@{HOST['imports']}\n\n"
    return (text + render_block() + PROJECT_SECTIONS).split("\n")


def rev_parse(root: Path, *args: str) -> Optional[Path]:
    run = subprocess.run(["git", "-C", str(root), "rev-parse", *args], capture_output=True, text=True, check=False)
    return (root / run.stdout.strip()) if run.returncode == 0 else None


def inside(root: Path, path: Path) -> Path:
    real = path.resolve()
    if root.resolve() not in real.parents:
        raise Refused(f"{path.relative_to(root)} leads to {real}, outside the project.")
    return real


def find_target(root: Path, local: bool, chosen: Optional[str]) -> Path:
    names = HOST["targets"]
    if local:
        path = root / HOST["local_file"]
    elif chosen:
        path = root / chosen
        if chosen not in names:
            raise Refused(f"--target is {' or '.join(names)}.")
    else:
        both = [root / name for name in names if (root / name).exists() or (root / name).is_symlink()]
        if len(both) == 2:
            raise Refused(f"Both {' and '.join(names)} exist. Ask which one to use, then pass it as --target.")
        path = both[0] if both else root / names[0]
    if path.is_symlink() and not path.exists():
        raise Refused(f"{path.name} is a link to a file that does not exist.")
    return inside(root, path)


def refuse_other_tool(root: Path, target: Path) -> None:
    """Rules for two tools in one project would send each of them after the models of the other."""
    for path in [root / name for name in HOST["other"]["files"]] + [target]:
        if not path.is_file():
            continue
        lines = path.read_text("utf-8", "replace").splitlines()
        if any(plain and OTHER_BEGIN.match(line) for plain, line in zip(outside_fences(lines), lines)):
            raise Refused(
                f"{path.relative_to(root)} has the vibe-flow rules for {HOST['other']['tool']}, and a project uses vibe-flow in one tool."
                f" To change over to {HOST['tool']}: finish open runs, remove that block and '{SETTINGS_HEADING}' from the file, and run setup again."
            )


def ignore_change(path: Path, entries: List[str]) -> Optional[Change]:
    old = path.read_bytes() if path.exists() else None
    present = {line.strip().strip("/") for line in (old or b"").decode("utf-8", "surrogateescape").splitlines()}
    missing = [entry for entry in entries if entry.strip("/") not in present]
    if not missing:
        return None
    end = b"\r\n" if old and b"\r\n" in old else b"\n"
    gap = end if old and not old.endswith(b"\n") else b""
    return Change(path, old, (old or b"") + gap + b"".join(entry.encode() + end for entry in missing))


def attribution_change(path: Path, notes: List[str]) -> Optional[Change]:
    old = path.read_bytes() if path.exists() else None
    try:
        settings = json.loads(old) if old and old.strip() else {}
    except ValueError:
        settings = None
    if not isinstance(settings, dict):
        notes.append(f"{path.name} is not a JSON object, so attribution was left alone.")
        return None
    current = settings.get("attribution")
    if current is False:
        return None
    wanted = {**(current if isinstance(current, dict) else {}), "commit": "", "pr": ""}
    if current == wanted:
        return None
    settings["attribution"] = wanted
    return Change(path, old, (json.dumps(settings, indent=2, ensure_ascii=False) + "\n").encode())


def make_plan(args: argparse.Namespace) -> Plan:
    root = Path(args.root).resolve()
    target = find_target(root, args.local, args.target)
    for name in HOST["hidden_by"]:
        if (root / name).exists():
            raise Refused(f"{name} makes {HOST['tool']} ignore {RULES}, so the rules would have no effect. Ask the owner to merge the two first.")
    refuse_other_tool(root, target)
    info_exclude = None
    if args.local:
        info_exclude = rev_parse(root, "--git-path", "info/exclude")
        top = rev_parse(root, "--show-toplevel")
        if info_exclude is None or top is None:
            raise Refused(f"{HOST['local_file']} is kept out of Git through .git/info/exclude, and this is not a repository.")
        if top.resolve() != root:
            raise Refused(f"With --local, run this from the repository's top folder: {top}.")
    elif HOST["local_file"]:
        local = root / HOST["local_file"]
        if local.is_file() and any(BEGIN.match(x) for x in local.read_text("utf-8", "replace").splitlines()):
            raise Refused(f"This project keeps the rules in {local.name}. Run again with --local.")

    notes: List[str] = []
    old = target.read_bytes() if target.exists() else None
    try:
        text = (old or b"").decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(f"{target.name} is not UTF-8.")
    bom = "\ufeff" if text.startswith("\ufeff") else ""
    text = text[len(bom) :]
    crlf = "\r\n" in text
    if text.count("\r") != text.count("\r\n") or (crlf and text.count("\r\n") != text.count("\n")):
        raise Refused(f"{target.name} mixes kinds of line endings. Settle on one first.")
    unix = text.replace("\r\n", "\n")
    content = unix.rstrip("\n")
    ending = unix[len(content) :] if text.strip() else "\n"
    lines = content.split("\n") if text.strip() else []

    documents = document_defaults(root, notes)
    known = {**dict(DEFAULTS), **documents}
    wanted = {}
    replace = {pair.partition("=")[0] for pair in args.change}
    if replace & {pair.partition("=")[0] for pair in args.set}:
        raise Refused("Use --set or --change for a setting, not both.")
    for pair in args.set + args.change:
        key, _, value = pair.partition("=")
        if key not in known or not value.strip() or "\n" in value:
            raise Refused(f"{pair}: use one of {', '.join(known)} with a value.")
        wanted[key] = value.strip()
        if key in documents:
            wanted[key] = document_path(root, key, wanted[key], documents[key])

    hand_edits = ""
    imports = bool(HOST["imports"]) and (root / HOST["imports"]).exists() and not (args.local and (root / RULES).exists())
    if not lines:
        state = "new"
        lines = new_file(args.name or root.name, imports)
    else:
        block = find_block(lines)
        if block is None:
            state = "no-block"
            lines = lines + ["", *render_block().split("\n")]
        else:
            begin = BEGIN.match(lines[block[0]])
            assert begin is not None
            body = "\n".join(lines[block[0] + 1 : block[1]])
            original = released(int(begin[1]))
            if normal(body) != original:
                state = "edited"
                hand_edits = "\n".join(
                    difflib.unified_diff(
                        original.split("\n"), normal(body).split("\n"), "as released", "as edited here", lineterm=""
                    )
                )
                if not args.replace_edited:
                    return Plan(state, target, [], notes, hand_edits)
            else:
                state = "current" if int(begin[1]) == latest() else "outdated"
            lines = lines[: block[0]] + render_block().split("\n") + lines[block[1] + 1 :]
    lines = merge_settings(lines, wanted, replace, notes, documents)
    if args.overrides:
        lines = add_overrides(lines, Path(args.overrides).read_text(encoding="utf-8"))

    result = "\n".join(lines) + ending
    new = (bom + (result.replace("\n", "\r\n") if crlf else result)).encode("utf-8")
    plan = Plan(state, target, [], notes, hand_edits)
    if new != old:
        plan.changes.append(Change(target, old, new))
    if HOST["size_limit"] and len(new) > HOST["size_limit"]:
        notes.append(f"{target.name} would have {len(new)} bytes. {HOST['tool']} reads only the first {HOST['size_limit']} of all such files together, so rules at the end are lost.")

    if args.local:
        assert info_exclude is not None
        entries = [f"/{HOST['local_file']}", "/docs/superpowers/"]
        if args.attribution_off:
            entries.append("/.claude/settings.local.json")
        extra = ignore_change(info_exclude.resolve(), entries)
    else:
        extra = ignore_change(inside(root, root / ".gitignore"), ["docs/superpowers/"])
    if extra:
        plan.changes.append(extra)
    if args.attribution_off:
        name = "settings.local.json" if args.local else "settings.json"
        extra = attribution_change(inside(root, root / ".claude" / name), notes)
        if extra:
            plan.changes.append(extra)
    return plan


def parser(description: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--root", default=".", help="the project's top folder")
    p.add_argument("--name", help=f"title of a new {RULES}")
    p.set_defaults(target=None, local=False, attribution_off=False)
    if len(HOST["targets"]) > 1:
        p.add_argument("--target", help=f"{' or '.join(HOST['targets'])}, when both exist")
    if HOST["local_file"]:
        p.add_argument("--local", action="store_true", help=f"use {HOST['local_file']} and change no tracked file")
    p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="fill in a setting that has no value")
    p.add_argument("--change", action="append", default=[], metavar="KEY=VALUE", help="replace the value a setting has")
    p.add_argument("--replace-edited", action="store_true", help="the owner decided what happens to the hand edits")
    p.add_argument("--overrides", metavar="FILE", help="text to add under Project overrides")
    if HOST["attribution"]:
        p.add_argument("--attribution-off", action="store_true", help="turn off commit and pull request attribution")
    return p


def show(plan: Plan) -> str:
    out = [f"state: {plan.state}", f"file: {plan.target}"]
    out += [f"note: {note}" for note in plan.notes]
    if plan.hand_edits:
        out += ["", "Hand edits in the block:", plan.hand_edits]
    if plan.state == "edited" and not plan.changes:
        out += ["", "Nothing is planned until the owner decides about these edits."]
        return "\n".join(out)
    if not plan.changes:
        return "\n".join(out + ["", "Nothing to change."])
    for change in plan.changes:
        name = str(change.path)
        before = (change.old or b"").decode("utf-8", "replace").replace("\r\n", "\n").split("\n")
        after = change.new.decode("utf-8", "replace").replace("\r\n", "\n").split("\n")
        out += ["", *difflib.unified_diff(before, after, name if change.old is not None else "/dev/null", name, lineterm="")]
    return "\n".join(out + ["", f"plan: {plan.id()}"])
