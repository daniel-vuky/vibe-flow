---
name: new-project
description: Take a new project through the planning steps in order, stopping for the owner's approval after each. Use only when the owner asks to start or continue planning a project.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# Plan a new project

Idea, if given: what the owner typed after the command

Write every message to the owner in the project's chat language: `chat_language` in AGENTS.md, or what AGENTS.md says in other words. This holds from the first message, also when the owner typed only a command. Files are in English.

First follow `<plugin>/references/planning-branch.md`: approved planning documents wait on the branch `docs/planning` until the owner merges them. Then follow `<plugin>/references/documents.md`: the settings say where each document is, and paths below are only the defaults.

| Step | Skill to call | Done when |
|---|---|---|
| 0 | `$vibe-flow:setup` | AGENTS.md has a `vibe-flow:begin` marker, and its settings have `brief`, `use_cases`, `ui_design` and `adrs` |
| 1 | `$vibe-flow:project-brainstorming` | the brief is approved |
| 2 | `$vibe-flow:use-cases` | the use cases are approved |
| 3 | `$vibe-flow:ui-design` | the UI design is approved, or the brief says that there are no screens |
| 4 | `$vibe-flow:system-design` | the ADRs are approved |
| 5 | nothing to do on Codex | always |
| 6 | the owner merges | `docs/planning` is finished, by point 2 of `planning-branch.md` |
| 7 | `$vibe-flow:create-ticket` | every use case has a ticket on the tracker |

Steps 1 to 4 are approved as `documents.md` defines it, which includes `none`.

1. Read those files to find the first step that is not done. Say in one line where the project stands, and name each step that counts as done because of a document that was there before, with its path, so the owner can object.
2. Read the `SKILL.md` of that step's skill in full and follow it. It talks to the owner over several messages; that is expected.
3. When the step is approved and committed, summarise it in two or three lines and ask whether to go on to the next step, change something, or stop here. Suggest a new session for the next step when this one has grown long; nothing is lost, because the files show where to continue. End your message there. Never start the next step before the owner answers.
4. When the owner says to go on, do 1 again.

**Step 3.** If the brief and use cases have no screens, ask the owner to confirm, set `ui_design` to `none` as `documents.md` describes, commit it, and go on.

**Step 6.** Offer to push `docs/planning` and open one pull request for all planning documents, naming its assignee and labels by `<plugin>/references/pull-request.md`. Do it only on a yes, as `planning-branch.md` describes. Without a remote, say what the owner needs to set up. Step 7 can already run before the merge, but `$vibe-flow:start-ticket` cannot.

If an earlier document changed after a later one was approved, name what may now be out of date and ask. Never rewrite it silently.

Only the owner approves a step. Never set `Approved` yourself without their yes to that document.
