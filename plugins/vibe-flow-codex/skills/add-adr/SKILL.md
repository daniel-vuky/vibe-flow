---
name: add-adr
description: Record one technical decision as an ADR, with options, review and the owner's approval (given in advance when a ticket or quick request runs in auto). Use when the owner wants a decision recorded, or when work needs a choice that later work will depend on and no ADR covers it.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# Add an ADR

Decision, if given: what the owner typed after the command

Write every message to the owner in the project's chat language: `chat_language` in AGENTS.md, or what AGENTS.md says in other words. This holds from the first message, also when the owner typed only a command. ADRs are in English.

Unless you are on the branch of a ticket or quick request, first follow `<plugin>/references/planning-branch.md`: the newest ADRs may be waiting on `docs/planning`.

ADRs live where `adrs` in the flow settings says, by `<plugin>/references/documents.md`. Follow the format the project's ADRs already have; the one below is for a project without any.

## In `auto`

Only when `$vibe-flow:start-ticket` or `$vibe-flow:brainstorming-request` runs in `auto`, which its run file says. By typing `auto` the owner approved such an ADR in advance, also where the vibe-flow block in AGENTS.md says to wait. A project rule outside that block still wins.

Do steps 1 to 5 without stopping: take your recommendation in step 2, and in step 5 accept and commit the ADR once the review loop has ended with nothing Critical or High and no ADR violation open. Never skip the review. Write under Decision that it was chosen in `auto` and not yet seen by the owner, and list the ADR in the run file for the pull request.

Ask the owner after all, as steps 2 and 5 describe, when:

- it changes or supersedes an accepted ADR, or goes against something the owner decided (a correction by "Correct one before the merge" is not such a change);
- the option you recommend falls under Risk in the table of `$vibe-flow:start-ticket`: losing data, weakening security, spending money, and the rest of that row;
- a review finding you cannot refute would change which option is chosen, or the review loop says to ask.

## 1. Look

Find the existing ADRs and read those for the same area. If one already decides this, say so and stop. If the new decision changes an accepted ADR, it becomes a new ADR that supersedes the old one. The one exception is an ADR of this branch that the build shows to be wrong: "Correct one before the merge" below. Read the code and documents the decision touches, and check facts about products, limits and prices at their official source. When the choice between options hangs on a fact that nobody has written down, find it out with a command that looks at what exists. Write no code for it, and do not build the solution, or part of it, to prove an ADR.

Is it worth an ADR? Yes, when later work depends on it and changing it would cost real effort. Otherwise say so and suggest where it belongs instead.

## 2. Let the owner decide

Unless the owner has already decided, show two or three real options in one message: what each means here, what it costs, what it rules out, and your recommendation with its reason. End the message there and wait.

## 3. Write

Write it yourself. An ADR holds what stays true however the code is written:

- what was chosen among the options, by whom, and what is given up;
- what must hold afterwards, each as a "must" that a test can fail, with one example.

It has no procedure, algorithm, list of outputs, or limit that was found by running. Those belong to the code and its tests, where they can be corrected.

`NNNN-<slug>.md`, with the next free number:

```markdown
# NNNN. <Decision, as a short statement>

- **Status:** Proposed
- **Date:** <YYYY-MM-DD>
- **Supersedes:** <only if it does>

## Context
<The need, the facts, and each option with its pros and cons.>

## Decision
<What was chosen, by whom, and why.>

## Consequences
<What gets easier, what gets harder, what must now be true, and when to look at it again.>
```

If the folder has a README, add the ADR to its list.

## 4. Review

Follow `<plugin>/references/review-loop.md`, unless `$vibe-flow:system-design` started this: it reviews all its ADRs together. For a decision on a security boundary, `<plugin>/references/security-guide.md` says which guidance the reviewer also reads.

A finding that would change what the owner decided goes back to the owner.

## 5. Get approval

Summarise the ADR and what the review changed. Ask the owner to approve it, and say that a yes also commits it and on which branch: the current branch during `$vibe-flow:start-ticket` or `$vibe-flow:brainstorming-request`, `docs/planning` while that branch is open, else `docs/adr-NNNN` from the default branch. End the message there.

Only a clear yes is approval. Then set `Status` to `Accepted`, set the old ADR's status to `Superseded by NNNN` if there is one, and commit only these files: `docs(adr): NNNN <decision>`. It is settled now, and code may be built on it. Once it is on the default branch it is never edited again, except its Status line.

Go back to the command that needed the decision, if there is one. On a branch of its own, offer to push it and open a pull request by `<plugin>/references/pull-request.md`; never merge.

## Correct one before the merge

Only for an ADR that is not on the default branch yet: `git cat-file -e origin/<default branch>:<path>` fails after a `git fetch`. When the build shows that a sentence in it is wrong:

1. Stop the code that depends on that sentence, and set the status back to `Proposed`.
2. Correct the ADR in place. If what the owner chose, or a loss or cost they accepted, changes with it, ask the owner first, also in `auto`. The same goes when an ADR accepted in `auto` would now choose another option.
3. Have the reviewer check the changed lines, as a second look by `<plugin>/references/review-loop.md`.
4. Set it to `Accepted` again, commit it as `docs(adr): correct NNNN <what>`, and go on with the code. The pull request lists the correction.

This part replaces the line "An accepted ADR is never edited" in an older vibe-flow block of AGENTS.md. A project rule outside the block that says accepted ADRs are never edited still wins: then it takes a new ADR.
