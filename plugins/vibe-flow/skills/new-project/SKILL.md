---
name: new-project
description: Take a new project through the planning steps in order, stopping for the owner's approval after each. Use only when the owner asks to start or continue planning a project.
argument-hint: "[idea]"
---

# Plan a new project

Idea, if given: $ARGUMENTS

Write every message to the owner in the project's chat language: `chat_language` in CLAUDE.md, or what CLAUDE.md says in other words. This holds from the first message, also when the owner typed only a command. Files are in English.

First follow `${CLAUDE_PLUGIN_ROOT}/references/planning-branch.md`: approved planning documents wait on the branch `docs/planning` until the owner merges them. Then follow `${CLAUDE_PLUGIN_ROOT}/references/documents.md`: the settings say where each document is, and paths below are only the defaults.

| Step | Skill to call | Done when |
|---|---|---|
| 0 | `vibe-flow:setup` | CLAUDE.md or CLAUDE.local.md has a `vibe-flow:begin` marker, and its settings have `brief`, `use_cases`, `ui_design` and `adrs` |
| 1 | `vibe-flow:project-brainstorming` | the brief is approved |
| 2 | `vibe-flow:use-cases` | the use cases are approved |
| 3 | `vibe-flow:ui-design` | the UI design is approved, or the brief says that there are no screens |
| 4 | `vibe-flow:system-design` | the ADRs are approved |
| 5 | `vibe-flow:add-skills` | `.claude/skills/SOURCES.md` exists |
| 6 | the owner merges | `docs/planning` is finished, by point 2 of `planning-branch.md` |
| 7 | `vibe-flow:create-ticket` | every use case has a ticket on the tracker |

Steps 1 to 4 are approved as `documents.md` defines it, which includes `none`.

1. Read those files to find the first step that is not done. Say in one line where the project stands, and name each step that counts as done because of a document that was there before, with its path, so the owner can object.
2. Call that step's skill with the Skill tool and follow it. It talks to the owner over several messages; that is expected.
3. When the step is approved and committed, summarise it in two or three lines and ask whether to go on to the next step, change something, or stop here. Suggest a new session for the next step when this one has grown long; nothing is lost, because the files show where to continue. End your message there. Never start the next step before the owner answers.
4. When the owner says to go on, do 1 again.

**Step 3.** If the brief and use cases have no screens, ask the owner to confirm, set `ui_design` to `none` as `documents.md` describes, commit it, and go on.

**Step 6.** Offer to push `docs/planning` and open one pull request for all planning documents, naming its assignee and labels by `${CLAUDE_PLUGIN_ROOT}/references/pull-request.md`. Do it only on a yes, as `planning-branch.md` describes. Without a remote, say what the owner needs to set up. Step 7 can already run before the merge, but `/vibe-flow:start-ticket` cannot.

If an earlier document changed after a later one was approved, name what may now be out of date and ask. Never rewrite it silently.

Only the owner approves a step. Never set `Approved` yourself without their yes to that document.
