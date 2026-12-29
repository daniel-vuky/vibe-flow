#!/usr/bin/env python3
"""PreToolUse hook: during a start-ticket run, refuse merging and pushing to the default branch.

A run is on when its branch is checked out, or the default branch is while a run file exists. It catches mistakes. It is not a security boundary; branch protection is.
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
PUSH_OPTIONS_WITH_VALUE = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}


def git(cwd: str, *args: str) -> str:
    run = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=False)
    return run.stdout.strip() if run.returncode == 0 else ""


def commands(line: str) -> List[List[str]]:
    lexer = shlex.shlex(line.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        parsed = list(lexer)
    except ValueError:  # an apostrophe in a comment or heredoc
        parsed = re.findall(r"[();<>|&\n]+|[^\s();<>|&]+", line)
    result: List[List[str]] = [[]]
    for word in parsed:
        if re.fullmatch(r"[();<>|&\n]+", word):
            result.append([])
        else:
            result[-1].append(word)
    return result


def after_program(words: List[str], name: str) -> Optional[List[str]]:
    """The arguments of the program, if this command runs it."""
    for i, word in enumerate(words):
        if word == name or word.endswith("/" + name):
            return words[i + 1 :]
        if "=" not in word and word not in ("env", "command", "exec", "time", "then", "do", "else", "{", "!"):
            return None
    return None


def merges(args: List[str]) -> bool:
    plain, skip = [], False
    for word in args:
        if skip:
            skip = False
        elif word in ("-R", "--repo", "--hostname"):
            skip = True
        elif not word.startswith("-"):
            plain.append(word)
    if plain[:2] == ["pr", "merge"]:
        return True
    if plain[:1] != ["api"]:
        return False
    if any("mergePullRequest" in word for word in args):
        return True
    writes = re.search(r"(^|\s)(-X|--method)[ =]?(PUT|POST)|(^|\s)(-f|-F|--field|--raw-field|--input)\b", " ".join(args), re.I)
    return bool(writes) and any(re.search(r"/pulls/\d+/merge$|/merges$", word) for word in args)


def merges_gitlab(args: List[str]) -> bool:
    plain, skip = [], False
    for word in args:
        if skip:
            skip = False
        elif word in ("-R", "--repo", "--hostname", "-X", "--method"):
            skip = True
        elif not word.startswith("-"):
            plain.append(word)
    if plain[:2] in (["mr", "merge"], ["mr", "accept"]):
        return True
    if plain[:1] == ["mr"] and any(word.split("=")[0] == "--auto-merge" for word in args):
        return True
    return plain[:1] == ["api"] and any(
        re.search(r"/merge_requests/\d+/merge(\?|$)", word) or "mergeRequestAccept" in word for word in args
    )


def merges_bitbucket(args: List[str]) -> bool:
    return any(re.search(r"api\.bitbucket\.org/.*/pullrequests/\d+/merge/?(\?|$)", word) for word in args)


def after_git_options(args: List[str]) -> List[str]:
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GIT_OPTIONS_WITH_VALUE else 1
    return args[i:]


def switched_to(args: List[str]) -> str:
    """The branch this git command checks out, if it does."""
    if args[:1] not in (["checkout"], ["switch"]) or "--" in args:
        return ""
    for flag in ("-b", "-B", "-c", "-C", "--create", "--force-create", "--orphan"):
        if flag in args[:-1]:
            return args[args.index(flag) + 1]
    plain = [word for word in args[1:] if not word.startswith("-")]
    return plain[0] if len(plain) == 1 else ""


def push_targets(args: List[str], branch: str) -> Optional[List[str]]:
    """Branches this git command pushes to, or None when it is not a push."""
    if args[:1] != ["push"]:
        return None
    plain, rest = [], args[1:]
    skip = False
    for word in rest:
        if skip:
            skip = False
        elif word in PUSH_OPTIONS_WITH_VALUE:
            skip = True
        elif word in ("--all", "--mirror", "--branches"):
            return ["*"]
        elif not word.startswith("-"):
            plain.append(word)
    targets = []
    for ref in plain[1:] or [branch]:
        target = ref.lstrip("+").split(":")[-1]
        targets.append(branch if target in ("HEAD", "@") else re.sub(r"^refs/heads/", "", target))
    return targets


def reason(line: str, cwd: str) -> str:
    branch = git(cwd, "symbolic-ref", "--short", "HEAD")
    top = git(cwd, "rev-parse", "--show-toplevel")
    default = git(cwd, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").split("/", 1)[-1]
    protected = {default} if default else {"main", "master", git(cwd, "config", "init.defaultBranch")}
    runs = Path(top) / "docs" / "superpowers" / "runs"
    if not branch or not top:
        return ""
    if not (runs / f"{branch}.md").is_file() and not (branch in protected and any(runs.rglob("*.md"))):
        return ""
    for words in commands(line):
        gh = after_program(words, "gh")
        glab = after_program(words, "glab")
        curl = after_program(words, "curl")
        if (
            (gh is not None and merges(gh))
            or (glab is not None and merges_gitlab(glab))
            or (curl is not None and merges_bitbucket(curl))
        ):
            return "vibe-flow never merges: the owner merges the pull request."
        args = after_program(words, "git")
        if args is None:
            continue
        args = after_git_options(args)
        branch = switched_to(args) or branch
        targets = push_targets(args, branch)
        if targets and ("*" in targets or protected & set(targets)):
            return "vibe-flow never pushes to the default branch. Push the ticket's branch and open a pull request."
    return ""


def main() -> int:
    try:
        event = json.load(sys.stdin)
        line, cwd = event["tool_input"]["command"], event["cwd"]
        why = reason(line, cwd)
    except (ValueError, KeyError, TypeError, OSError):
        return 0
    if why:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": why,
                    }
                }
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
