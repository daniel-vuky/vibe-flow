---
name: optimize-claude-md
description: Make the project's CLAUDE.md smaller without losing a rule, by moving detail to files that load only when needed. Use when the owner asks to optimise, shorten, slim or clean up CLAUDE.md, or says it is too long or costs too many tokens.
argument-hint: "[check]"
---

# Optimize CLAUDE.md

Mode, if given: $ARGUMENTS. With `check`, do step 1 only and say what could be gained.

Write every message to the owner in the project's chat language: `chat_language` in CLAUDE.md, or what CLAUDE.md says in other words, else the language the owner writes in. Files are in English, except where CLAUDE.md itself is in another language: keep that one.

Accuracy comes before size. The block between the vibe-flow markers and `## Flow settings` are never changed here.

One script does the editing. Never write CLAUDE.md or the new files by hand:

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/claude_md_slim.py" split | build | apply`

Options: `--root <project folder>`, `--work <work>`, `--ledger <work>/ledger.json`, `--plan <ID>`, and `--target` or `--local` as in `/vibe-flow:setup`. `<work>` is `docs/superpowers/claude-md` when `git check-ignore -q` says that Git ignores it, else a new folder in the session's scratch folder, or one from `mktemp -d`.

## 1. Measure

CLAUDE.md is already loaded in this session, so do not read it or `passages.md` again.

Run `split` where you are, before you touch a branch. It prints the size of each section and numbers the passages.

- **refused:** tell the owner the reason, and stop. While a ticket or quick request is in progress in this folder, its rules must not change.
- Under 200 lines and 15,000 bytes: say so, and that there is little to gain. Go on only if the owner wants it.

With `check`, stop here. Otherwise switch to a new branch `chore/optimize-claude-md` from the up-to-date default branch, and run `split` again: the file may be another one there. If uncommitted changes prevent a switch, stop and ask; never stash.

## 2. Decide

Start one new `vibe-flow:implementer` with `model` set to `code_model`. Give it these paths and nothing about how much you hope to save: `<work>/passages.md`, `${CLAUDE_PLUGIN_ROOT}/references/claude-md-passages.md`, the ADR folder, and `<work>/ledger.json`, which it writes. It writes nothing else and commits nothing. It checks a claim against the code or the ADR before it drops or shortens because of it, runs `build` until the script accepts the decisions, looks again at every passage of more than 1,000 bytes that it keeps, and reports: which passages it was unsure of, and which contradict each other, the code or an ADR.

Above 100,000 bytes, say in the brief that it works section by section and saves the ledger after each.

## 3. Review

Start a new `vibe-flow:reviewer` with `model` set to `review_model`, by steps 2 to 7 of `${CLAUDE_PLUGIN_ROOT}/references/review-loop.md`. The file under review is `<work>/review.md`; the requirements are `claude-md-passages.md` from step 2; also give it the current CLAUDE.md, `<work>/new/` and the ADR folder. If `review.md` is larger than 150,000 bytes, send it in parts, by its headings.

Fix by changing the ledger and running `build` again. When a finding is about a lost rule and the short text is in doubt, choose `keep` or `move` for the passage. For the second look, copy `review.md` before the fix and send a `diff -u` of the two.

## 4. Show and get a yes

In one message:

1. Before and after: lines, and tokens for every session.
2. The new files, with what each is for and when it loads.
3. What was dropped, grouped by reason, with the passages whose drop the owner may want to see. All of it is in `<work>/review.md`: link it.
4. The diff of CLAUDE.md, from `<work>/change.diff`: in the message up to about 150 lines, else as a link, with the changed and dropped lines in the message.
5. The verdict of the review, with its model, and findings that are still open.
6. Contradictions that were found, and other files that point to a section that moved, as numbered questions with options. Those passages and files stay as they are until the owner answers. An answer that changes a passage goes into the ledger, and back through steps 3 and 4.

Say that a yes writes these files and commits them on `chore/optimize-claude-md`. End the message there.

## 5. Write

Only after a clear yes:

1. Run `apply` with the same options, the ledger and the plan ID. If it refuses, build again and go back to step 4.
2. Check that `git status` shows only the files of the plan. If Git ignores one of them, such as a file in `.claude/rules/`, tell the owner: other people would lose those rules.
3. Commit: `chore: slim down CLAUDE.md`. Offer to push and open the pull request by `${CLAUDE_PLUGIN_ROOT}/references/pull-request.md`; never merge.
4. Say what to watch: after the merge, `/memory` in a new session shows what is loaded, and a rule that Claude misses in the next tickets should go back into CLAUDE.md.
