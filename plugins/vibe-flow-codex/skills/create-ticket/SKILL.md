---
name: create-ticket
description: Create tickets on the project's tracker from the approved use cases and ADRs, or one ticket for a bug or small feature. Use only when the owner asks for tickets.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# Create tickets

What, if given: what the owner typed after the command. Without it, create the tickets for all use cases that have none.

Write every message to the owner in the project's chat language: `chat_language` in AGENTS.md, or what AGENTS.md says in other words. This holds from the first message, also when the owner typed only a command. Files are in English. Tickets are in English too.

## 1. Check

Read `## Flow settings` in AGENTS.md. If `tracker`, `tracker_project` or `assignee` (not with the code on Bitbucket) is unset, ask for it and offer to save it and commit that, with `python3 "<plugin>/scripts/claude_md_diff.py" --set <key>=<value>` and then `claude_md_apply.py` with the same options and `--plan <ID>`. The commit goes on `docs/planning` while that branch is open, else on `chore/flow-settings` from the default branch, with an offer to open its pull request by `<plugin>/references/pull-request.md`. If the settings are missing altogether, `$vibe-flow:setup` comes first.

Follow `<plugin>/references/tracker-<tracker>.md` for everything on the tracker. If that file does not exist, this plugin does not support that tracker yet: say so and stop. **The owner connects the tracker; you only check it.** When the check fails, stop and say exactly what they need to do.

For all use cases, also read them, the screens and the ADRs, where `<plugin>/references/documents.md` says, on the branch that `<plugin>/references/planning-branch.md` says. If the use cases or the ADRs are not approved, say which command comes first, and stop.

## 2. Draft

- **Setup work**, `SU-NN: ...`: what has to exist before the first use case works, such as the repository's checks, the skeleton of the app, and where it runs. As few as possible.
- **Use cases**, `UC-NN: ...`: one ticket each. Suggest a split (`UC-07a`, `UC-07b`) only when one is too large for one pull request.
- **A bug or small feature**: a plain title. Look for an existing ticket about it first. For a bug: what happens, what should happen, and how to see it. Ask only for what you cannot find out.

Each ticket has this body:

```markdown
## Goal
## Requirements
<Link to the use case, screens and ADRs, by path. Do not repeat them.>

## Acceptance criteria
- [ ] ...

## Out of scope
```

Labels: the kind of work (`feature`, `bug`, `chore`) and the area, using labels that exist where possible. A ticket is blocked by another only when it really cannot start before it. No secrets, real customer data or private names in a ticket.

Look up every ID on the tracker, and in a project that had tickets before, also look for a ticket about the same thing under another title. What exists is left alone and shown as existing.

## 3. Get one yes for all

Show one table: ID, title, issue type if the tracker has them, labels, blocked by, first state, new or existing. Below it, the full text of one ticket as an example, the project they go to, and choices you made. For a single ticket, show it in full. Ask any open question in the same message, with options a/b/c and a recommendation.

Say how many tickets a yes creates and where. End the message there. Creating nothing before a clear yes also holds for labels.

## 4. Create

In the order of the table, so blockers exist first. Look each ID up again right before creating it. For each: create it in the project, link its blockers, then set the state: the second of `tracker_statuses` (Ready) when nothing open blocks it, else the first (Backlog).

If something fails, stop, say which tickets exist and which do not. Running the command again creates only what is missing.

Finish with the list of links and say that `$vibe-flow:start-ticket` takes the first one. If planning documents are not merged yet, say that this has to happen first. If `$vibe-flow:new-project` started this step, continue with its instructions.
