---
name: system-design
description: Decide the tech stack, where the project runs, its data and its security boundaries with the owner, and record each decision as an ADR. Use only when the owner asks for the project's system design.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# System design

Write every message to the owner in the project's chat language: `chat_language` in AGENTS.md, or what AGENTS.md says in other words. This holds from the first message, also when the owner typed only a command. Files are in English.

First follow `<plugin>/references/planning-branch.md`: approved planning documents wait on the branch `docs/planning` until the owner merges them. Then follow `<plugin>/references/documents.md`: the settings say where each document is, and paths below are only the defaults.

## 1. Look

Read the approved brief and use cases, the screens if there are any, and existing ADRs and code. If the use cases are not approved, say which command comes first and stop.

## 2. Decide with the owner

Work out what the use cases really demand: how many people, how much data, what must never be lost, what has to be fast, who may see what, what it may cost. Then offer the smallest design that meets it. A boring, well-known choice wins unless a use case rules it out.

Cover, where they apply: language and framework; where it runs; data and backup; sign-in and permissions; services outside; how it is tested, deployed and rolled back; how a failure is noticed; the monthly cost. Check prices, limits and versions at the official source and say when you checked.

Start the message with the proposed whole in five lines or a small diagram, so the owner sees how the parts fit. Ask everything in one message: numbered questions, options a/b/c, one recommendation with its reason. Then end the message and wait. Repeat in full any question that stays open. Ask only about choices that are costly to change or depend on the owner's taste, money or accounts; decide the rest and list it.

## 3. Trust boundaries

`<plugin>/references/security-guide.md` says which security guidance fits; read those files. Write down who and what is trusted, where data crosses from one side to the other, what stops someone at each crossing, and where secrets live.

## 4. Write the ADRs

One for each decision that later work depends on, usually four to eight, following `<plugin>/skills/add-adr/SKILL.md` for the folder and format, with status `Proposed`. The trust boundaries are one of them.

The README of the ADR folder comes before the ADRs (in a folder that had documents before, follow `documents.md` instead and add no README). It starts with `- **Status:** Draft` and holds the list and a short overview of the parts and how they talk to each other.

Fill in the project part of AGENTS.md, outside the vibe-flow block: what the project is and what it never does, the commands as they will be, and links to the ADRs. Keep it short.

## 5. Review

One review for the whole set, by `<plugin>/references/review-loop.md`. The reviewer gets the ADRs, the use cases, the screens and the security guidance that applies. A finding that would change what the owner decided goes back to the owner.

## 6. Get approval

Summarise the design, what each ADR decides, what the review changed, the monthly cost, and what you decided yourself. Ask the owner to approve or say what to change, and say that a yes also commits the ADRs and AGENTS.md on `docs/planning`. End the message there.

Only a clear yes is approval. Then set every ADR to `Accepted` and the README to `Approved`, and commit only those files: `docs(adr): add system design`.

Create no cloud resource, account or project here; the first tickets do that, with the owner's yes to each command.

If `$vibe-flow:new-project` started this step, continue with its instructions. Otherwise say that the owner merges `docs/planning` next, and `$vibe-flow:create-ticket` comes after that, and stop.
