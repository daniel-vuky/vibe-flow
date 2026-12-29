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
WRAPPERS = {"env", "command", "exec", "time", "if", "elif", "while", "until", "then", "do", "else", "{", "!", "sudo", "nohup", "nice", "timeout", "xargs"}
SHELLS = {"bash", "sh", "zsh"}
HEREDOC = re.compile(r"^(?P<before>[^\n]*?)<<-?[ \t]*(['\"]?)(?P<end>\w+)\2(?P<after>[^\n]*)\n.*?^[ \t]*(?P=end)[ \t]*$", re.M | re.S)
# Pull requests on GitHub, merge requests on GitLab, pull requests on Bitbucket, branches on GitHub.
MERGE_PATH = re.compile(r"/(?:pulls|merge_requests|pullrequests)/[^/\s]+/merge/?(?:\?|$)|/merges/?$")
MERGE_MUTATION = re.compile(r"mergePullRequest|enablePullRequestAutoMerge|enqueuePullRequest|mergeBranch|mergeRequestAccept|mergeRequestSetAutoMerge")
MERGE_PUSH_OPTION = re.compile(r"merge_request\.(?:merge_when_pipeline_succeeds|auto_merge)")
WRITES = re.compile(r"(?:^|\s)(?:-X|--method)[ =]?(?i:PUT|POST)|(?:^|\s)(?:-f|-F|--(?:raw-)?field|--input)")
CURL_WRITES = re.compile(r"(?:^|\s)(?:-[a-zA-Z]*X|--request)[ =]?(?i:PUT|POST)|(?:^|\s)(?:-[a-zA-Z]*[dF]\b|--json|--form|--data)")
# Always refused, in every folder: a command that runs it in vain knows that this hook is off.
CHECK = re.compile(r"\btrue vibe-flow-guard-check\b")
PROGRAMS = re.compile(r"git|gh|glab|curl")
QUOTING = re.compile(r"[\\'\"\n]")  # what a shell drops from inside a word
LONGEST_WITH_HEREDOCS = 50_000  # The search for heredocs gets slow on longer input.


def git(cwd: str, *args: str) -> str:
    run = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=False)
    return run.stdout.strip() if run.returncode == 0 else ""


def without_heredocs(line: str) -> str:
    """The text of a heredoc is no command, unless a shell reads it."""
    if len(line) > LONGEST_WITH_HEREDOCS:
        return line
    return HEREDOC.sub(lambda m: m[0] if SHELLS & set(re.split(r"[\s/;|&]+", m["before"] + m["after"])) else m["before"] + m["after"], line)


def commands(line: str) -> List[List[str]]:
    line = line.replace("\\\n", "")  # a command that goes on in the next line
    lexer = shlex.shlex(line.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        parsed = list(lexer)
    except ValueError:  # an apostrophe in a comment or heredoc
        parsed = [word.strip("'\"") or word for word in re.findall(r"[();<>|&\n]+|[^\s();<>|&]+", line)]
    result: List[List[str]] = [[]]
    for word in parsed:
        if re.fullmatch(r"[();<>|&\n]+", word):
            result.append([])
        else:
            result[-1].append(word)
    result = [words[: next((i for i, word in enumerate(words) if re.fullmatch(r"#\S*", word)), None)] for words in result]
    for words in list(result):
        for i, word in enumerate(words[1:-1], 1):
            if re.fullmatch(r"-[a-z]*c", word) and words[i - 1].split("/")[-1] in SHELLS:
                result += commands(words[i + 1])
    return result


def after_program(words: List[str], name: str) -> Optional[List[str]]:
    """The arguments of the program, if this command runs it."""
    wrapped = False
    for i, word in enumerate(words):
        if word == name or word.endswith("/" + name):
            return words[i + 1 :]
        if word in WRAPPERS:
            wrapped = True
        elif "=" not in word and not (wrapped and re.fullmatch(r"-.*|[\d.]+[smhd]?", word)):
            return None
    return None


def calls_merge(args: List[str], writes: "re.Pattern[str]" = WRITES) -> bool:
    """A call to the API of a code host that merges."""
    if any(MERGE_MUTATION.search(word) for word in args):
        return True
    return bool(writes.search(" ".join(args))) and any(MERGE_PATH.search(word) for word in args)


def merges(args: List[str]) -> bool:
    """Whether these arguments of `gh` or `glab` merge."""
    plain, skip = [], False
    for word in args:
        if skip:
            skip = False
        elif word in ("-R", "--repo", "--hostname", "-X", "--method"):
            skip = True
        elif not word.startswith("-"):
            plain.append(word)
    if plain[:2] in (["pr", "merge"], ["mr", "merge"], ["mr", "accept"]):
        return True
    if plain[:1] == ["mr"] and any(word in ("--auto-merge", "--auto-merge=true") for word in args):
        return True
    return plain[:1] == ["api"] and calls_merge(args)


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
    if CHECK.search(line):
        return "The merge guard of vibe-flow is on. This command is always refused; go on with the next step."
    if not PROGRAMS.search(QUOTING.sub("", line)):
        return ""
    branch = git(cwd, "symbolic-ref", "--short", "HEAD")
    top = git(cwd, "rev-parse", "--show-toplevel")
    default = git(cwd, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").split("/", 1)[-1]
    protected = {default} if default else {"main", "master", git(cwd, "config", "init.defaultBranch")}
    runs = Path(top) / "docs" / "superpowers" / "runs"
    if not branch or not top:
        return ""
    if not (runs / f"{branch}.md").is_file() and not (branch in protected and any(runs.rglob("*.md"))):
        return ""
    for words in commands(without_heredocs(line)):
        clients = [after_program(words, name) for name in ("gh", "glab")]
        curl = after_program(words, "curl")
        if any(args is not None and merges(args) for args in clients) or (curl is not None and calls_merge(curl, CURL_WRITES)):
            return "vibe-flow never merges: the owner merges the pull request."
        args = after_program(words, "git")
        if args is None:
            continue
        args = after_git_options(args)
        branch = switched_to(args) or branch
        targets = push_targets(args, branch)
        if targets and any(MERGE_PUSH_OPTION.search(word) for word in args):
            return "vibe-flow never merges: the owner merges the merge request."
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
