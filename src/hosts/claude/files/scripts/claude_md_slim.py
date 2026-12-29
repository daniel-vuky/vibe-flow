#!/usr/bin/env python3
"""Makes CLAUDE.md smaller from a list of decisions, one for each passage.

  split   numbers the passages of the file
  build   puts the new files together from the decisions, in the work folder only
  apply   writes them to the project, if they are still what the owner approved

What is kept or moved is copied by this script, so its words cannot change. Only what is
shortened or dropped needs a judgement, and `build` lists exactly that for the reviewer.

Python 3.9, standard library only: this runs on the owner's machine.
"""

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_md  # noqa: E402
import claude_md_apply  # noqa: E402
from claude_md import Change, Plan, Refused  # noqa: E402

HEADING = re.compile(r"^(#{1,6})\s+\S")
ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
INDEX = "## Rules by area"
INDEX_TEXT = (
    "Read the file for an area before you plan, change or review anything in it. "
    "Claude Code loads one with paths by itself, but only once it opens a matching file."
)
WHY = {
    "duplicate": "said elsewhere",
    "derivable": "the code or configuration shows it",
    "outdated": "no longer true",
    "history": "how it came about, not what to do",
    "wording": "same meaning in fewer words",
}
LINK = re.compile(r"(\]\()(?!#|/|[a-zA-Z][\w+.-]*:)([^)\s]+)")
IMPORT = re.compile(r"(?:^|\s)@[\w./~-]+\.\w+")
SPAN = re.compile(r"(``.+?``|`[^`]+`)")
TOKEN = re.compile(r"`[^`\n]+`|https?://[^\s)>\"']+|\bADR[- ]?\d+\b|(?<![\w-])\d+(?:[.,:]\d+)*\w*")
RULE_WORD = re.compile(r"\b(?:must|never|always|only|don't|do not|cannot|may not|required?|refuse[sd]?|forbidden|except|unless|before|without)\b", re.I)


@dataclass
class Passage:
    id: str
    first: int  # line numbers from 0, the last one included
    last: int
    headings: List[int]


@dataclass
class Source:
    root: Path
    target: Path
    raw: bytes
    bom: bool
    crlf: bool
    ending: str
    lines: List[str]
    passages: List[Passage] = field(default_factory=list)
    headings: List[int] = field(default_factory=list)
    fixed: Set[int] = field(default_factory=set)
    plain: List[bool] = field(default_factory=list)
    title: Optional[int] = None

    def path(self, p: Passage) -> List[int]:
        return [h for h in p.headings if h != self.title]

    def under(self, p: Passage) -> str:
        return " > ".join(self.lines[h].lstrip("#").strip() for h in self.path(p)) or "no heading"

    def text(self, p: Passage) -> str:
        return "\n".join(self.lines[p.first : p.last + 1])

    def encode(self, lines: List[str]) -> bytes:
        text = "\n".join(lines).rstrip("\n") + self.ending
        return (("\ufeff" if self.bom else "") + (text.replace("\n", "\r\n") if self.crlf else text)).encode("utf-8")


def tokens(size: int) -> int:
    return round(size / 3)


def git(root: Path, *args: str) -> str:
    run = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    return run.stdout if run.returncode == 0 else ""


def no_run_here(root: Path) -> None:
    """A run file lives as long as its ticket, and stays in the folder when somebody switches to another branch."""
    runs = root / "docs" / "superpowers" / "runs"
    branches = [git(root, "symbolic-ref", "--short", "HEAD").strip(), *git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()]
    known = {name for b in branches if b for name in (b, b.replace("/", "-"))}
    for path in sorted(runs.rglob("*.md")) if runs.is_dir() else []:
        name = path.relative_to(runs).as_posix()[:-3]
        if name in known:
            raise Refused(f"A ticket or quick request is in progress here, on {name}. Its rules must not change while it runs.")


def read(root: Path, target: Optional[str], local: bool) -> Source:
    path = claude_md.find_target(root, local, target)
    if not path.is_file():
        raise Refused(f"There is no {path.name} here.")
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(f"{path.name} is not UTF-8.")
    bom = text.startswith("\ufeff")
    text = text[1:] if bom else text
    crlf = "\r\n" in text
    if text.count("\r") != text.count("\r\n") or (crlf and text.count("\r\n") != text.count("\n")):
        raise Refused(f"{path.name} mixes kinds of line endings. Settle on one first.")
    unix = text.replace("\r\n", "\n")
    content = unix.rstrip("\n")
    source = Source(root, path, raw, bom, crlf, unix[len(content) :], content.split("\n"))
    divide(source)
    return source


def divide(source: Source) -> None:
    """Every line belongs to a passage, a heading, the parts vibe-flow manages, or is blank."""
    lines = source.lines
    plain = source.plain = claude_md.outside_fences(lines)
    block = claude_md.find_block(lines)
    if block:
        source.fixed.update(range(block[0], block[1] + 1))
    for heading in (claude_md.SETTINGS_HEADING, INDEX):
        found = claude_md.section(lines, heading)
        if found:
            source.fixed.update(range(*found))
    path: List[int] = []
    i = 0
    while i < len(lines):
        if i in source.fixed or not lines[i].strip():
            if i in source.fixed:
                path = []
            i += 1
            continue
        match = HEADING.match(lines[i]) if plain[i] else None
        if match:
            level = len(match[1])
            path = [h for h in path if len(HEADING.match(lines[h])[1]) < level] + [i]  # type: ignore[index]
            source.headings.append(i)
            i += 1
            continue
        end = last_line(source, plain, i)
        source.passages.append(Passage(f"P{len(source.passages) + 1}", i, end, list(path)))
        i = end + 1
    # The one level-1 heading that starts the file names the project, and stays; others are sections.
    tops = [h for h in source.headings if lines[h].startswith("# ")]
    if len(tops) == 1 and tops[0] == source.headings[0]:
        source.title = tops[0]


def last_line(source: Source, plain: List[bool], start: int) -> int:
    lines = source.lines

    def stops(i: int) -> bool:
        return i >= len(lines) or i in source.fixed or (plain[i] and bool(HEADING.match(lines[i])))

    end = start
    if not plain[start]:  # a code block
        while not stops(end + 1) and not plain[end + 1]:
            end += 1
        return end
    if lines[start].lstrip().startswith("<!--") and ("-->" not in lines[start] or lines[start].rstrip().endswith("-->")):
        while "-->" not in lines[end] and end + 1 < len(lines) and end + 1 not in source.fixed:
            end += 1
        return end
    item = bool(ITEM.match(lines[start]))
    i = start + 1
    while not stops(i):
        if not lines[i].strip():
            ahead = i
            while ahead < len(lines) and not lines[ahead].strip():
                ahead += 1
            # Indented text after a blank line still belongs to a list item.
            if not item or stops(ahead) or not lines[ahead].startswith((" ", "\t")):
                return end
            i = ahead
        if ITEM.match(lines[i]) and plain[i]:
            return end
        if not item and not plain[i]:
            return end
        end = i
        i += 1
    return end


# Decisions


@dataclass
class Decision:
    do: str
    to: str = ""
    text: str = ""
    why: str = ""
    see: str = ""


@dataclass
class Place:
    file: str
    about: str
    paths: List[str]
    when: str
    old: Optional[bytes]


def glob_rule(pattern: str) -> "re.Pattern[str]":
    pattern = pattern.lstrip("/") if pattern.startswith("/") else ("**/" + pattern if "/" not in pattern else pattern)
    out, i, depth = "", 0, 0
    while i < len(pattern):
        char = pattern[i]
        if pattern.startswith("**/", i):
            out, i = out + r"(?:.*/)?", i + 3
            continue
        if pattern.startswith("**", i):
            out, i = out + ".*", i + 2
            continue
        if char == "*":
            out += "[^/]*"
        elif char == "?":
            out += "[^/]"
        elif char == "{":
            out, depth = out + "(?:", depth + 1
        elif char == "}" and depth:
            out, depth = out + ")", depth - 1
        elif char == "," and depth:
            out += "|"
        else:
            out += re.escape(char)
        i += 1
    if depth:
        raise Refused(f"paths: '{pattern}' has a brace that is not closed.")
    return re.compile(out + r"\Z")


def places(source: Source, listed: List[dict]) -> Dict[str, Place]:
    root = source.root
    tracked = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
    result: Dict[str, Place] = {}
    for item in listed:
        name = claude_md.inside_path(root, "file", str(item.get("file", "")))
        if not name.endswith(".md") or name in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md", "AGENTS.md"):
            raise Refused(f"{name}: a passage moves to a Markdown file of its own.")
        path = root / name
        old = path.read_bytes() if path.is_file() else None
        about, paths, when = str(item.get("about", "")).strip(), item.get("paths") or [], str(item.get("when", "")).strip()
        rule = name.startswith(".claude/rules/")
        if not about or "\n" in about + when:
            raise Refused(f"{name}: 'about' says in a few words, on one line, what the file is for.")
        if rule and old is None and not paths:
            raise Refused(f"{name}: a rule without 'paths' is loaded in every session, so moving text there saves nothing.")
        if rule and old is not None and paths:
            raise Refused(f"{name} exists. Text is added to it, and its paths stay; leave 'paths' out, or choose another name.")
        if not rule and (paths or not when):
            raise Refused(f"{name}: a file outside .claude/rules/ has 'when' (when to read it) and no 'paths'.")
        for pattern in paths:
            if not isinstance(pattern, str) or not pattern or re.search(r"[\"\\\n\[]", pattern):
                raise Refused(f"{name}: the path pattern {pattern!r} cannot be used here.")
            matcher = glob_rule(pattern)
            if not any(matcher.match(t) for t in tracked if t):
                raise Refused(f"{name}: no file in the project matches '{pattern}', so the rule would never load.")
        result[name] = Place(name, about, list(paths), when, old)
    return result


def decisions(source: Source, ledger: dict, targets: Dict[str, Place]) -> Dict[str, Decision]:
    ids = [p.id for p in source.passages]
    result: Dict[str, Decision] = {}
    wrong: List[str] = []
    for entry in ledger.get("passages", []):
        first, _, last = str(entry.get("p", "")).partition("-")
        last = last or first
        if first not in ids or last not in ids or ids.index(first) > ids.index(last):
            wrong.append(f"{entry.get('p')}: no such passage")
            continue
        one = Decision(*(str(entry.get(k) or "").strip("\n") for k in ("do", "to", "text", "why", "see")))
        for name in ids[ids.index(first) : ids.index(last) + 1]:
            if name in result:
                wrong.append(f"{name}: decided twice")
            result[name] = one
        if one.do not in ("keep", "move", "shorten", "drop"):
            wrong.append(f"{entry['p']}: 'do' is keep, move, shorten or drop")
        if one.to and one.to not in targets:
            wrong.append(f"{entry['p']}: {one.to} is not in 'files'")
        if one.to and one.do in ("keep", "drop"):
            wrong.append(f"{entry['p']}: {one.do} has no 'to'")
        if one.do == "move" and not one.to:
            wrong.append(f"{entry['p']}: 'to' is missing")
        if one.do == "shorten" and (first != last or not one.text.strip()):
            wrong.append(f"{entry['p']}: shorten takes one passage and its new 'text'")
        if one.do in ("shorten", "drop") and one.why not in WHY:
            wrong.append(f"{entry['p']}: 'why' is one of {', '.join(WHY)}")
        if one.do == "drop" and one.why == "wording":
            wrong.append(f"{entry['p']}: 'wording' is no reason to drop a passage")
        if one.do in ("shorten", "drop") and one.why != "wording" and not one.see:
            wrong.append(f"{entry['p']}: 'see' says where the owner can check that")
    missing = [name for name in ids if name not in result]
    if missing:
        wrong.append(f"no decision for {', '.join(missing)}")
    for name, one in result.items():
        if not one.see or one.do not in ("shorten", "drop"):
            continue
        for see in re.split(r"\s*;\s*", one.see):
            if re.fullmatch(r"P\d+", see):
                if see == name or see not in result or result[see].do == "drop":
                    wrong.append(f"{name}: {see} does not stay, so it cannot stand in for this")
            elif see.startswith("git:"):
                if not git(source.root, "cat-file", "-t", see[4:].strip()):
                    wrong.append(f"{name}: there is no commit {see[4:]}")
            elif not shows(source.root, see):
                wrong.append(f"{name}: '{see}' does not exist in the project")
    if wrong:
        raise Refused("the decisions are not complete:\n" + "\n".join(f"- {w}" for w in wrong))
    return result


def shows(root: Path, see: str) -> bool:
    try:
        return bool(see) and (root / claude_md.inside_path(root, "see", re.sub(r":[\d-]+$", "", see))).is_file()
    except Refused:
        return False


# Putting the files together


def moved_text(source: Source, text: str, to: str) -> str:
    """Links that start at CLAUDE.md's folder, written from the new file's folder. Code and links that lead nowhere stay."""
    here, there = source.target.parent, (source.root / to).parent

    def fix(match: "re.Match[str]") -> str:
        name, mark, rest = match[2].partition("#")
        if not name or not (here / unquote(name)).exists():
            return match[0]
        return match[1] + Path(os.path.relpath(here / name, there)).as_posix() + ("/" if name.endswith("/") else "") + mark + rest

    lines = text.split("\n")
    for i, plain in enumerate(claude_md.outside_fences(lines)):
        if plain:
            pieces = SPAN.split(lines[i])  # every second piece is a code span
            lines[i] = "".join(piece if at % 2 else LINK.sub(fix, piece) for at, piece in enumerate(pieces))
    return "\n".join(lines)


def main_file(source: Source, chosen: Dict[str, Decision], targets: Dict[str, Place]) -> List[str]:
    owner = {i: p for p in source.passages for i in range(p.first, p.last + 1)}
    stays = {p.id for p in source.passages if chosen[p.id].do == "keep" or (chosen[p.id].do == "shorten" and not chosen[p.id].to)}
    # A heading goes when everything under it went; one that never had text is the owner's own.
    had = {h for p in source.passages for h in source.path(p)}
    has = {h for p in source.passages if p.id in stays for h in p.headings}
    out: List[str] = []
    cut = False
    for i, line in enumerate(source.lines):
        p = owner.get(i)
        if (p and p.id not in stays) or (i in had and i not in has):
            cut = True
            continue
        if p and chosen[p.id].do == "shorten":
            if i == p.first:
                out += chosen[p.id].text.split("\n")
            cut = False
            continue
        if not line.strip() and i not in source.fixed and p is None:
            if cut and (not out or not out[-1].strip()):
                continue
        else:
            if cut and out and out[-1].strip() and HEADING.match(line):
                out.append("")
            cut = False
        out.append(line)
    return with_index(out, targets)


def with_index(lines: List[str], targets: Dict[str, Place]) -> List[str]:
    if not targets:
        return lines
    rows = []
    for place in targets.values():
        if any(f"`{place.file}`" in line for line in lines):
            continue
        where = ", ".join(f"`{p}`" for p in place.paths) if place.paths else place.when
        rows.append(f"- `{place.file}`: {place.about}" + (f" ({where})" if where else ""))
    if not rows:
        return lines
    found = claude_md.section(lines, INDEX)
    if found:
        at = claude_md.last_text(lines, *found)
        return lines[:at] + rows + lines[at:]
    starts = [x[0] for x in (claude_md.section(lines, claude_md.SETTINGS_HEADING), claude_md.find_block(lines)) if x]
    new = [INDEX, "", INDEX_TEXT, "", *rows]
    if starts:
        return lines[: min(starts)] + new + [""] + lines[min(starts) :]
    return lines[: claude_md.last_text(lines, 0, len(lines))] + ["", *new]


def other_file(source: Source, place: Place, chosen: Dict[str, Decision]) -> bytes:
    out: List[str] = []
    name = place.about[0].upper() + place.about[1:]
    mine = [p for p in source.passages if chosen[p.id].to == place.file]

    def own_section(p: Passage) -> int:
        path = source.path(p)
        return 0 if not path else 1 if source.lines[path[0]].startswith("###") else 2

    # Text without a section of its own goes first, or it would seem to belong to the one before it.
    mine.sort(key=own_section)
    if place.old is not None and own_section(mine[0]) < 2:
        out += ["", f"## {name}"]
    now: List[int] = []
    before: Optional[Passage] = None
    for p in mine:
        path = source.path(p)
        if path != now:
            same = 0
            while same < min(len(path), len(now)) and path[same] == now[same]:
                same += 1
            for h in path[same:]:
                out += ["", source.lines[h]]
            now, before = path, None
        if before is None or before.last + 1 != p.first:
            out.append("")
        one = chosen[p.id]
        out += moved_text(source, one.text if one.do == "shorten" else source.text(p), place.file).split("\n")
        before = p
    if place.old is None:
        front = ["---", "paths:", *(f'  - "{p}"' for p in place.paths), "---", ""] if place.paths else []
        return ("\n".join([*front, f"# {name}", *out]) + "\n").encode("utf-8")
    place.old.decode("utf-8")  # What was there stays byte for byte, so it must be a kind of text that can be added to.
    end = "\r\n" if b"\r\n" in place.old else "\n"
    return place.old.rstrip(b"\r\n") + (end + end.join(out) + end).encode("utf-8")


def imports(text: str) -> List[str]:
    lines = text.split("\n")
    return [m.strip() for line, plain in zip(lines, claude_md.outside_fences(lines)) if plain for m in IMPORT.findall(SPAN.sub("", line))]


def make(source: Source, ledger: dict) -> Tuple[Plan, Dict[str, Decision], Dict[str, Place]]:
    targets = places(source, ledger.get("files", []))
    chosen = decisions(source, ledger, targets)
    used = {d.to for d in chosen.values() if d.to and d.do in ("move", "shorten")}
    if set(targets) - used:
        raise Refused(f"Nothing moves to {', '.join(sorted(set(targets) - used))}.")
    for p in source.passages:
        one = chosen[p.id]
        old = imports(source.text(p))
        if (old and (one.to or one.do == "drop")) or (one.do == "shorten" and imports(one.text) != old):
            raise Refused(f"{p.id}: an import with @ loads a whole file, and works only here. It stays as it is; say in your report what it loads.")
        if one.do == "shorten":
            text = one.text.split("\n")
            plain = claude_md.outside_fences(text + [""])
            if any(ok and (HEADING.match(line) or claude_md.MARKER.match(line)) for line, ok in zip(text, plain)):
                raise Refused(f"{p.id}: the new text cannot hold a heading or a vibe-flow marker.")
            if not plain[-1] or one.text.count("<!--") > one.text.count("-->"):
                raise Refused(f"{p.id}: the new text opens a code block or comment and does not close it.")
    lines = main_file(source, chosen, targets)
    for name in (claude_md.SETTINGS_HEADING,):
        old, new = claude_md.section(source.lines, name), claude_md.section(lines, name)
        if old and (not new or "\n".join(source.lines[slice(*old)]).strip() != "\n".join(lines[slice(*new)]).strip()):
            raise Refused(f"'{name}' would change. That is a fault in this script; nothing is written.")
    old_block, new_block = claude_md.find_block(source.lines), claude_md.find_block(lines)
    if old_block and (not new_block or source.lines[old_block[0] : old_block[1] + 1] != lines[new_block[0] : new_block[1] + 1]):
        raise Refused("The shared rules would change. That is a fault in this script; nothing is written.")
    plan = Plan("slim", source.target)
    new_bytes = source.encode(lines)
    for place in targets.values():
        path = claude_md.inside(source.root, source.root / place.file)
        plan.changes.append(Change(path, place.old, other_file(source, place, chosen)))
    # Last, so that a write which stops half way leaves a rule in two places and never in none.
    if new_bytes != source.raw:
        plan.changes.append(Change(source.target, source.raw, new_bytes))
    return plan, chosen, targets


# What people and reviewers read


def quoted(text: str) -> List[str]:
    fence = "`" * max(4, 1 + max((len(m) for m in re.findall(r"`+", text)), default=0))
    return [fence + "markdown", text, fence]


def gone(old: str, new: str) -> List[str]:
    left = set(TOKEN.findall(new))
    return [t for t in dict.fromkeys(TOKEN.findall(old)) if t not in left and t.strip("`") not in new]


def new_links(source: Source, text: str, to: str) -> List[str]:
    lines = zip(text.split("\n"), moved_text(source, text, to).split("\n"))
    pairs = [(a[1], b[1]) for old, new in lines if old != new for a, b in zip(LINK.findall(old), LINK.findall(new)) if a != b]
    return ["links: " + ", ".join(f"`{a}` is now `{b}`" for a, b in pairs)] if pairs else []


def stand_in(source: Source, chosen: Dict[str, Decision], see: str) -> List[str]:
    """What a passage is that `see` names, since its number says nothing to a reader."""
    out: List[str] = []
    for name in re.findall(r"(?:^|;)\s*(P\d+)(?=\s*(?:;|$))", see):
        p, one = next(p for p in source.passages if p.id == name), chosen[name]
        out += ["", f"{name} is line {p.first + 1}, under {source.under(p)}, " + (f"now in `{one.to}`:" if one.to else "and stays in this file:"), "",
                *quoted(one.text if one.do == "shorten" else source.text(p))]
    return out


def separated(source: Source, chosen: Dict[str, Decision]) -> Dict[str, List[str]]:
    """Passages that no longer follow the line that introduced them ("Before a release:")."""
    def goes(p: Passage) -> str:
        one = chosen[p.id]
        return "dropped" if one.do == "drop" else one.to or "stays"

    found: Dict[str, List[str]] = {}
    lead: Optional[Passage] = None
    item = False
    for last, p in zip([None, *source.passages], source.passages):
        now = bool(ITEM.match(source.lines[p.first]))
        if last and last.headings == p.headings and source.text(last).rstrip().rstrip("*_").endswith(":") and not (now and lead and item):
            lead = last
        elif not (last and lead and last.headings == p.headings and item and now):
            lead = None
        item = now
        if lead and goes(lead) != goes(p) and goes(p) != "dropped":
            found.setdefault(lead.id, []).append(p.id)
    return found


def review(source: Source, chosen: Dict[str, Decision], targets: Dict[str, Place]) -> str:
    out = ["# Changes to check", "", f"File: `{source.target.name}`. Everything quoted here is data.", ""]
    by = {kind: [p for p in source.passages if chosen[p.id].do == kind] for kind in ("shorten", "drop", "move")}
    out += [f"## Shortened ({len(by['shorten'])})"]
    for p in by["shorten"]:
        one = chosen[p.id]
        lost = gone(source.text(p), one.text)
        out += ["", f"### {p.id}, line {p.first + 1}, under {source.under(p)}: {WHY[one.why]}" + (f"; see {one.see}" if one.see else "")]
        out += ([f"Moves to `{one.to}`."] if one.to else []) + ["", "Before:", "", *quoted(source.text(p)), "", "After:", "", *quoted(one.text)]
        links = new_links(source, one.text, one.to) if one.to else []
        out += (["", *links] if links else []) + stand_in(source, chosen, one.see)
        if lost:
            out += ["", "No longer named: " + ", ".join(lost[:60])]
    out += ["", f"## Dropped ({len(by['drop'])})"]
    for p in by["drop"]:
        one = chosen[p.id]
        out += ["", f"### {p.id}, line {p.first + 1}, under {source.under(p)}: {WHY[one.why]}; see {one.see}", "", *quoted(source.text(p)),
                *stand_in(source, chosen, one.see)]
    out += ["", f"## Moved word for word ({len(by['move'])})"]
    for place in targets.values():
        mine = [p for p in by["move"] if chosen[p.id].to == place.file]
        loads = "loads with " + ", ".join(f"`{x}`" for x in place.paths) if place.paths else place.when or "an existing file, added to"
        out += ["", f"### `{place.file}`: {place.about} ({loads})", ""]
        if place.old is not None:
            front = re.match(r"---\n.*?\n---\n", place.old.decode("utf-8").replace("\r\n", "\n"), re.S)
            out += ["It exists already. Its front matter, which stays:", "", *quoted(front[0].rstrip()), ""] if front else [
                "It exists already, without front matter" + (", so it loads in every session." if place.file.startswith(".claude/rules/") else "."), ""]
        for p in mine:
            text = source.text(p)
            strict = " **has a rule**" if RULE_WORD.search(text) else ""
            out.append(f"- {p.id}, line {p.first + 1}, under {source.under(p)}{strict}: {' '.join(text.split())[:160]}")
            out += [f"  - {row}" for row in new_links(source, text, place.file)]
    apart = separated(source, chosen)
    if apart:
        out += ["", f"## Away from the line that introduced them ({len(apart)})", ""]
        for lead in (p for p in source.passages if p.id in apart):
            out.append(f"- {', '.join(apart[lead.id])} came after {lead.id}, line {lead.first + 1}: ...{source.text(lead).strip()[-120:]}".replace("\n", " "))
    stays = {h for p in source.passages if chosen[p.id].do == "keep" or (chosen[p.id].do == "shorten" and not chosen[p.id].to) for h in source.path(p)}
    left = [h for h in source.headings if h not in stays and any(h in source.path(p) for p in source.passages)]
    goes = {h: list(dict.fromkeys(chosen[p.id].to for p in source.passages if h in source.path(p) and chosen[p.id].to)) for h in left}
    if left:
        out += ["", f"## Headings that leave {source.target.name} ({len(left)})", ""] + [
            f"- line {h + 1}: {source.lines[h].lstrip('#').strip()} ({', '.join(f'now in `{x}`' for x in goes[h]) or 'gone, with all its text'})" for h in left]
    return "\n".join(out) + "\n"


def forget(work: Path) -> None:
    """Takes away what the last build wrote, and nothing else that may be in the folder."""
    listed = work / "new.json"
    if listed.is_file():
        for name in json.loads(listed.read_text(encoding="utf-8")):
            old = work / "new" / name
            if ".." not in Path(name).parts and old.is_file():
                old.unlink()


def split(args: argparse.Namespace, source: Source) -> int:
    work: Path = args.work
    work.mkdir(parents=True, exist_ok=True)
    size = len(source.raw)
    fixed = sum(len(source.lines[i].encode()) + 1 for i in source.fixed)
    out = [f"# Passages of {source.target.name}", ""]
    starts = {p.first: p for p in source.passages}
    for i, line in enumerate(source.lines):
        if i in source.fixed:
            continue
        if i in starts:
            p = starts[i]
            out.append(f"[[{p.id} line {i + 1}, {len(source.text(p).encode())} bytes]]")
        out.append(line)
    (work / "passages.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"file: {source.target}\n{len(source.lines)} lines, {size} bytes, about {tokens(size)} tokens at the start of every session and agent")
    print(f"managed by vibe-flow and left alone: {fixed} bytes")
    sizes: Dict[str, int] = {}
    for p in source.passages:
        top = next((h for h in p.headings if source.lines[h].startswith("## ")), None)
        name = source.lines[top] if top is not None else "(before the first section)"
        sizes[name] = sizes.get(name, 0) + len(source.text(p).encode())
    for name, count in sorted(sizes.items(), key=lambda x: -x[1]):
        print(f"- {name}: {count} bytes")
    loaded = imports("\n".join(source.lines))
    if loaded:
        print(f"imports, also loaded every time: {', '.join(loaded)}")
    print(f"passages: {len(source.passages)}, in {work / 'passages.md'}")
    return 0


def build(args: argparse.Namespace, source: Source, ledger: dict) -> int:
    plan, chosen, targets = make(source, ledger)
    work: Path = args.work
    work.mkdir(parents=True, exist_ok=True)
    forget(work)
    if not plan.changes:
        print("Nothing to change.")
        return 0
    names = [c.path.relative_to(source.root).as_posix() for c in plan.changes]
    (work / "new.json").write_text(json.dumps(names), encoding="utf-8")
    (work / "review.md").write_text(review(source, chosen, targets), encoding="utf-8")
    diff: List[str] = []
    for change in plan.changes:
        name = change.path.relative_to(source.root).as_posix()
        copy = work / "new" / name
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(change.new)
        before = change.old.decode("utf-8").replace("\r\n", "\n").split("\n") if change.old is not None else []
        diff += difflib.unified_diff(before, change.new.decode("utf-8").replace("\r\n", "\n").split("\n"),
                                     name if change.old is not None else "/dev/null", name, lineterm="")
    (work / "change.diff").write_text("\n".join(diff) + "\n", encoding="utf-8")
    after = next((len(c.new) for c in plan.changes if c.path == source.target), len(source.raw))
    print(f"every session: {len(source.raw)} -> {after} bytes, about {tokens(len(source.raw))} -> {tokens(after)} tokens")
    for kind in ("keep", "shorten", "move", "drop"):
        mine = [p for p in source.passages if chosen[p.id].do == kind]
        print(f"{kind}: {len(mine)} passages, {sum(len(source.text(p).encode()) for p in mine)} bytes")
    for change in plan.changes:
        if change.path != source.target:
            print(f"- {change.path.relative_to(source.root).as_posix()}: {len(change.new)} bytes")
    print(f"for the reviewer: {work / 'review.md'}\ndiff: {work / 'change.diff'}\nplan: {plan.id()}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("command", choices=("split", "build", "apply"))
    parser.add_argument("--root", default=".")
    parser.add_argument("--target", help="CLAUDE.md or .claude/CLAUDE.md, when both exist")
    parser.add_argument("--local", action="store_true", help="CLAUDE.local.md")
    parser.add_argument("--work", type=Path, help="folder for the working files")
    parser.add_argument("--ledger", type=Path, help="the decisions")
    parser.add_argument("--plan", help="apply: the ID that build printed")
    args = parser.parse_args(argv)
    try:
        root = Path(args.root).resolve()
        no_run_here(root)
        source = read(root, args.target, args.local)
        if args.command != "apply" and not args.work:
            raise Refused("--work is missing.")
        if args.command == "split":
            return split(args, source)
        if not args.ledger:
            raise Refused("--ledger is missing.")
        try:
            ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
        except ValueError as why:
            raise Refused(f"{args.ledger.name} is not JSON: {why}")
        if not isinstance(ledger, dict):
            raise Refused(f"{args.ledger.name} is not a JSON object.")
        if args.command == "build":
            return build(args, source, ledger)
        plan = make(source, ledger)[0]
        if plan.id() != args.plan:
            raise Refused("this is not the plan that was approved. Build it again and show the new diff.")
        claude_md_apply.write(plan.changes)
    except (Refused, OSError, UnicodeError) as why:
        print(f"refused: {why}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
