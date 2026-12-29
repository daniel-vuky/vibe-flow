---
name: use-cases
description: Turn an approved product brief into numbered use cases in docs/use-cases, agreed with the owner. Use only when the owner asks to write or change the project's use cases.
---

**First, on Codex:**

- `<plugin>` below is the folder of this plugin, the one that holds `skills/`. Codex gives you the full path of this file, which is `<plugin>/skills/<name>/SKILL.md`. Check that `<plugin>/scripts/host.json` exists, and stop if it does not. Write the full path in every command and brief, never `<plugin>` itself. Work it out again when you continue a run: an update moves the plugin.
- When a step names another command, such as `$vibe-flow:setup`, or a skill of this plugin, read `<plugin>/skills/<its name>/SKILL.md` in full and follow it.
- Before you start an agent or need the owner's approval for a command, read `<plugin>/references/codex.md`.

# Use cases

Request, if given: what the owner typed after the command

Write every message to the owner in the project's chat language: `chat_language` in AGENTS.md, or what AGENTS.md says in other words. This holds from the first message, also when the owner typed only a command. Files are in English.

First follow `<plugin>/references/planning-branch.md`: approved planning documents wait on the branch `docs/planning` until the owner merges them. Then follow `<plugin>/references/documents.md`: the settings say where each document is, and paths below are only the defaults.

Use cases are the requirements: everything later is checked against them. Describe what people do and what the system answers, not how it is built. No technology.

## 1. Look

Read `docs/product/brief.md`. If it is missing or still a draft, say that `$vibe-flow:project-brainstorming` comes first, and stop. If use cases exist, keep their numbers; a number is never given to another use case.

## 2. Agree the list

Show one table: ID (`UC-01`, `UC-02`...), name, actor, depends on, and what in the brief it comes from. One use case is one thing an actor wants to get done, small enough for one pull request if possible. Say which goal of the brief no use case covers, and leave out anything the non-goals exclude.

In the same message, ask what the brief leaves open and would change a use case. Ask everything in one message: numbered questions, options a/b/c, one recommendation with its reason. Then end the message and wait. Repeat in full any question that stays open.

## 3. Write

The README comes first (in a folder that had documents before, follow `documents.md` instead and add no README), then one file per use case, `docs/use-cases/UC-NN-<slug>.md`:

```markdown
# UC-NN: <Name>

- **Actor:**
- **Screens:** <names, or none>
- **Depends on:** <IDs, or none>

## Goal
## Preconditions
## Main flow
## Other flows
## Scope
<In, and what is deliberately out.>

## Acceptance criteria
- [ ] <One thing that can be seen or measured, with real values.>
```

Other flows cover what goes wrong and the edges: nothing there yet, too much, twice, too late, not allowed, no connection. Every acceptance criterion can fail: "fast" is not one, "within 2 seconds on a phone" is.

`docs/use-cases/README.md` starts with `- **Status:** Draft` and holds the actors, the list, shared words with one meaning each, rules that hold for every use case, and limits.

Then read them all once more, looking for contradictions, a word used in two ways, a dependency that goes round, and a decision you made that the owner has not heard. Fix the first three and list the last.

## 4. Get approval

Give the list, the rules you added, and every choice you made yourself. Ask the owner to approve or say what to change, and say that a yes also commits the files on `docs/planning`. End the message there.

Only a clear yes is approval. Then set the README to `Approved`, and commit only `docs/use-cases/` on `docs/planning` (created from the default branch if needed): `docs: add use cases`.

When approved use cases change later, set the README back to `Draft` first, and name the designs, ADRs and tickets that may no longer fit.

If `$vibe-flow:new-project` started this step, continue with its instructions. Otherwise say what comes next (`$vibe-flow:ui-design`, or `$vibe-flow:system-design` without screens) and stop.
