---
name: add-adr
description: Record one technical decision as an ADR, with options, review and the owner's approval (given in advance when a ticket or quick request runs in auto). Use when the owner wants a decision recorded, or when work needs a choice that later work will depend on and no ADR covers it.
argument-hint: "[decision]"
---

# Add an ADR

Decision, if given: $ARGUMENTS

Write every message to the owner in the project's chat language: `chat_language` in CLAUDE.md, or what CLAUDE.md says in other words. This holds from the first message, also when the owner typed only a command. ADRs are in English.

Unless you are on the branch of a ticket or quick request, first follow `${CLAUDE_PLUGIN_ROOT}/references/planning-branch.md`: the newest ADRs may be waiting on `docs/planning`.

ADRs live where `adrs` in the flow settings says, by `${CLAUDE_PLUGIN_ROOT}/references/documents.md`. Follow the format the project's ADRs already have; the one below is for a project without any.

## In `auto`

Only when `/vibe-flow:start-ticket` or `/vibe-flow:brainstorming-request` runs in `auto`, which its run file says. By typing `auto` the owner approved such an ADR in advance, also where the vibe-flow block in CLAUDE.md says to wait. A project rule outside that block still wins.

Do steps 1 to 5 without stopping: take your recommendation in step 2, and in step 5 accept and commit the ADR once the review loop has ended with nothing Critical or High and no ADR violation open. Never skip the review. Write under Decision that it was chosen in `auto` and not yet seen by the owner, and list the ADR in the run file for the pull request.

Ask the owner after all, as steps 2 and 5 describe, when:

- it changes or supersedes an accepted ADR, or goes against something the owner decided;
- the option you recommend falls under Risk in the table of `/vibe-flow:start-ticket`: losing data, weakening security, spending money, and the rest of that row;
- a review finding you cannot refute would change which option is chosen, or the review loop says to ask.

## 1. Look

Find the existing ADRs and read those for the same area. If one already decides this, say so and stop. If the new decision changes an accepted ADR, it becomes a new ADR that supersedes the old one. Read the code and documents the decision touches, and check facts about products, limits and prices at their official source.

Is it worth an ADR? Yes, when later work depends on it and changing it would cost real effort. Otherwise say so and suggest where it belongs instead.

## 2. Let the owner decide

Unless the owner has already decided, show two or three real options in one message: what each means here, what it costs, what it rules out, and your recommendation with its reason. End the message there and wait.

## 3. Write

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

Follow `${CLAUDE_PLUGIN_ROOT}/references/review-loop.md`, unless `/vibe-flow:system-design` started this: it reviews all its ADRs together. For a decision on a security boundary, `${CLAUDE_PLUGIN_ROOT}/references/security-guide.md` says which guidance the reviewer also reads.

A finding that would change what the owner decided goes back to the owner.

## 5. Get approval

Summarise the ADR and what the review changed. Ask the owner to approve it, and say that a yes also commits it and on which branch: the current branch during `/vibe-flow:start-ticket` or `/vibe-flow:brainstorming-request`, `docs/planning` while that branch is open, else `docs/adr-NNNN` from the default branch. End the message there.

Only a clear yes is approval. Then set `Status` to `Accepted`, set the old ADR's status to `Superseded by NNNN` if there is one, and commit only these files: `docs(adr): NNNN <decision>`. An accepted ADR is never edited again, except its Status line.

Go back to the command that needed the decision, if there is one. On a branch of its own, offer to push it and open a pull request by `${CLAUDE_PLUGIN_ROOT}/references/pull-request.md`; never merge.
