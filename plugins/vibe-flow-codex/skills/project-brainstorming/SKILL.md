---
name: project-brainstorming
description: Clarify a project idea with the owner and record it as a product brief in docs/product/brief.md. Use only when the owner asks to brainstorm or define a new project.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# Project brainstorming

Idea, if given: what the owner typed after the command

Write every message to the owner in the project's chat language: `chat_language` in AGENTS.md, or what AGENTS.md says in other words. This holds from the first message, also when the owner typed only a command.

Find out what the owner wants and why, before anything is designed or built. This skill holds the whole conversation; do not bring in another brainstorming or planning skill.

**This step ends with the brief.** No architecture, no technology, no design document, no implementation plan. If the owner raises one of those, note it under Open questions for the later step.

## 1. Look before asking

First follow `<plugin>/references/planning-branch.md`: approved planning documents wait on the branch `docs/planning` until the owner merges them. Then follow `<plugin>/references/documents.md`: the settings say where each document is, and paths below are only the defaults.

Read what the owner pointed at and what the repository already holds. Never ask what is already answered there. If `docs/product/brief.md` exists, say what it covers and ask whether to change it or start over.

## 2. Ask

Start with two or three lines that say back what you understood: what it is, for whom, and why. Then ask everything that is still open in one message:

- Number the questions. Give each two or three options (a, b, c), one marked as recommended with its reason. When only the owner can know the answer, such as why they want this, ask it openly.
- Ask only when the answer would change the brief. Everything else, decide yourself and list under "I will assume", so the owner can object.
- Make each question specific to this project, and give an example when it is hard to picture.
- Look for what they may not have thought about: who else is affected, what happens in the awkward case, what would make it a failure even if it works.

End the message there and wait. If an answer opens something new that matters, ask once more, repeating in full every question still open. Two rounds are normally enough.

If the owner says to follow your recommendations, take them all, and mark each in the brief as decided by you.

## 3. Write the brief

`docs/product/brief.md`, one page, in English:

```markdown
# <Name>: product brief

- **Status:** Draft
- **Date:** <YYYY-MM-DD>

## Purpose
## Users
## Goals
## Non-goals
## What would make it a failure
## Decisions
## Open questions
```

Under Decisions, list each choice and who made it: the owner, or you by default. Never present your default as something the owner said.

## 4. Get approval

Summarise the brief in a few lines and point out the defaults you chose. Ask the owner to approve it or say what to change, and tell them that approving also commits it on the branch `docs/planning`. End the message there.

If the folder is not a Git repository, or has no commit yet, say so in the same message, and that approving also creates them, as `planning-branch.md` describes.

Only a clear yes to this brief is approval. Then:

1. Set `Status` to `Approved`. If the message above announced it, create the repository and its first commit.
2. Switch to `docs/planning`, creating it from the default branch if needed. Leave unrelated changes alone.
3. Commit only the brief: `docs: add product brief`.
4. If `$vibe-flow:new-project` started this step, continue with its instructions. Otherwise say that `$vibe-flow:use-cases` comes next, and stop.
