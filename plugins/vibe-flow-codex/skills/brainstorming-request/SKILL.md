---
name: brainstorming-request
description: Agree the requirements of a small request with the owner in the chat, then build it through to an open pull request, without a ticket. Use only when the owner asks for a quick request.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# Brainstorming request

Request and mode: what the owner typed after the command

For a quick request: work that is too small for a ticket. The requirements are agreed here in the chat, and the pull request keeps them. **Read and write nothing on the tracker.**

Read `<plugin>/skills/start-ticket/SKILL.md` first. Its rules, its table "When to ask" and its steps hold here too, with the changes below. Where it or a file it names says "ticket", read "this request".

Without a request: if the current branch has the run file of a quick request, go on from its step. Otherwise ask what the owner wants.

## 1. Check

Step 1 of `start-ticket`, without the tracker but with the code host: `tracker`, `tracker_project` and `tracker_statuses` may be `unset`; do not ask for them.

## 2. Look

Read the code the request touches, and the use cases, screens and ADRs of the area, where `<plugin>/references/documents.md` says. When `code_graph` in the flow settings is `codegraph`, find the code by `<plugin>/references/code-graph.md`. Never ask what is already answered there. For a bug, find out how to see it.

Say so and recommend another way, and let the owner choose, when the request:

- needs more than one pull request: `$vibe-flow:create-ticket`, after `$vibe-flow:use-cases` if it is a new use case;
- goes against an approved use case: `$vibe-flow:use-cases` changes that first.

## 3. Brainstorm

Start with two or three lines that say back what you understood: what should change, for whom, and why. Then ask everything that is still open in one message, as `start-ticket` says:

- Ask only when the answer would change what gets built. List everything else under "I will assume", so the owner can object.
- Look for what the owner may not have thought about: the awkward case, who else is affected, and what must stay as it is.
- When there is more than one sensible way to do it, show two or three with what each costs, and recommend one.

End the message there and wait. One round is normally enough. When nothing is open, go straight to step 4 in the same message.

In `auto`, take your recommendations instead, and ask only what the table still sends to the owner.

## 4. Agree

Show the requirements in the chat, in half a page or less:

- **Goal:** one or two sentences.
- **Acceptance criteria:** numbered, each one something that can be checked.
- **Out of scope.**
- **Assumed:** what you decided yourself.
- **Size:** how many tasks, and the risky area it touches or none, by `<plugin>/references/ticket-size.md`; and whether it gets the security review.

Ask for a yes, and say what it starts: a branch, the work, a push and an open pull request. The owner can also change something, or stop here with only the requirements; then nothing is written anywhere. End the message there.

In `auto`, show the same and go on without waiting, unless a question is open.

## 5. Build

Create `<type>/<slug>` from the up-to-date default branch, then the run file. It says that this is a quick request, and holds the agreed requirements in full, in English: no ticket has them, so every brief and review gets them from here.

Then steps 5 to 11 of `start-ticket` and the parts after them, with these differences:

- Commits are `<type>(<area>): <what>`, without an ID. The plan, if there are several tasks, is named `<slug>`.
- If the work turns out larger than agreed, stop and ask: a smaller part now, or tickets for all of it.
- The pull request's title is like a commit's, and there is no closing line. Its body starts with the goal, the acceptance criteria and what is out of scope, since they are written down nowhere else. Say there when the use cases do not cover the new behaviour.
- There is no ticket to move or comment on. When you have to stop, the run file and a message to the owner are enough; `$vibe-flow:brainstorming-request` on the same branch goes on.
