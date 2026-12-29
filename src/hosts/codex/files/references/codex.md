# Running on Codex

For every command of this plugin that starts an agent, or runs commands that need an approval. **No ticket has been run with this plugin on Codex yet.** So never guess: when something here is not as described, stop, and tell the owner what you expected and what you found.

## Is the merge guard on?

Run exactly `true vibe-flow-guard-check`.

- **Refused** with a message about the merge guard: it is on. Go on.
- **It runs:** the guard is off. Stop and tell the owner to review and trust the hooks of vibe-flow, with `/hooks` in the CLI or under Settings > Hooks in the desktop app, and to check that `python3` runs. Codex asks for this again after each update of the plugin. Only the owner may decide, in the chat, to go on without the guard. Then write it in the run file, and say in the pull request that the guard was off.

## Approvals

By default commands cannot write in `.git` and have no network. So `git commit`, `git switch`, `git fetch`, `git push`, `gh`, `glab`, `curl` and `docker` need the owner's approval: ask for it with the command itself, not in the chat. That approval is for the command only. What a step says to ask the owner still goes to the chat, and `auto` changes nothing here.

When an approval is refused, or this session cannot ask for one, stop as the command describes. Do not look for a way around it.

## Starting an agent

1. Count the lines of `docs/superpowers/agents.jsonl`; none if there is no such file.
2. Start it with `spawn_agent`:
   - `task_name`: lower-case letters, digits and underscores;
   - `model`: the full name from the settings, `code_model` for an implementer and `review_model` for a reviewer;
   - `reasoning_effort`: `high`. Without it the agent gets the default of its model;
   - `fork_turns`: `none`. Without it the agent gets this whole conversation;
   - `message`: the brief. No `agent_type`.
3. **Every brief begins with these lines**, also where a step gives the exact text of the brief, with the full path and the right role:

   > Read `<plugin>/agents/implementer.md` in full. It is your role and your method. Read `AGENTS.md` at the top of the repository too, if you do not have it yet.

   For a reviewer it is `<plugin>/agents/reviewer.md`. For an implementer, add that `git commit` needs an approval, which it asks for with the command, and that it reports `blocked` when that is refused.
4. Wait with `wait_agent` and a long timeout, such as ten minutes. A wait that runs out is no failure. After two in a row, look with `list_agents` whether the agent still runs: if so, wait on; if not, ask it for its report once with `followup_task`, and when none comes, stop and tell the owner.
5. Check which model ran, as below, before you use the report.
6. Send answers, findings and second looks to the same agent with `followup_task`. It keeps its model and its context.

Tool names can change with a version of Codex; use the tools you have that do the same. If none can start an agent with a model you choose, stop: tell the owner that vibe-flow needs agents, and that `enabled = false` under `[agents]` in their Codex settings would turn them off. Never do the work of an agent yourself, and never start one without its model.

If Codex refuses the model, stop and show the owner the names it lists.

## Which model ran

A hook writes one line to `docs/superpowers/agents.jsonl` when an agent starts, with the `model` it runs on. The lines that are new since you counted have to be one for each agent you started, and each `model` exactly the name in the settings. A follow-up writes no line.

- **Another model:** stop the run and tell the owner. The work of that agent does not count.
- **No new line:** go by the model the agent reports. If that is another one or `unknown`, stop and tell the owner that the hook did not run.

## A reviewer that can write

On Codex a reviewer has the same rights as you, so check that it changed nothing. Before it starts, and before each second look, save the output of these in the run file, or outside a run keep it at hand:

```bash
git rev-parse HEAD
git status --porcelain
git diff HEAD | git hash-object --stdin
git hash-object <each file under review>
```

Run them again when it has reported. If anything differs, its report does not count. Tell the owner what changed, and undo nothing yourself.
