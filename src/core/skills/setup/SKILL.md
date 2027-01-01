---
name: setup
description: Add the shared working rules and the flow settings to this project's {{rules_file}}, or update them. Use when the owner asks to set up or update vibe-flow in a project, or when {{command:new-project}} finds no vibe-flow block.
---

# Setup

Write every message to the owner in the project's chat language: `chat_language` in {{rules_file}}, or what {{rules_file}} says in other words, else the language the owner writes in.

Two scripts do the editing. Never write the block or the settings by hand, and never copy the owner's file yourself:

- `python3 "{{root}}/scripts/claude_md_diff.py"` shows the change and a plan ID. It writes nothing.
- `python3 "{{root}}/scripts/claude_md_apply.py"` takes the same options plus `--plan <ID>` and writes exactly that change.

<!-- only: claude -->
Options: `--root <folder>`, `--name <title of a new file>`, `--set key=value` (repeatable; fills in only a setting that has no value, or a document path that is still the default), `--change key=value` (repeatable; replaces the value a setting has, only for a change the owner asked for), `--target`, `--local`, `--replace-edited`, `--overrides <file>`, `--attribution-off`.
<!-- only: codex -->
Options: `--root <folder>`, `--name <title of a new file>`, `--set key=value` (repeatable; fills in only a setting that has no value, or a document path that is still the default), `--change key=value` (repeatable; replaces the value a setting has, only for a change the owner asked for), `--replace-edited`, `--overrides <file>`.
<!-- end only -->

If `python3` is missing, stop and say so. {{claude:Claude Code}}{{codex:Codex}} may ask the owner for permission to run a script; if that is refused, stop there too.

## 1. Look

From the repository's top folder, or the current folder when there is no repository, run the dry run without options. Read the project's {{rules_file}}, {{claude:AGENTS.md}}{{codex:the rules files of other tools}}, README, `git remote -v`, and the names in `{{skills_folder}}`.

Then look for the documents that `{{command:new-project}}` would prepare, under any name and in any folder: a product brief or PRD, use cases or requirements, a UI design, and ADRs or design decisions (`.adr-dir` names their folder). Open each candidate far enough to know what it is.

<!-- only: claude -->
- **refused:** tell the owner the reason and what to fix, and stop. When two {{rules_file}} files exist, ask which one to use. When the rules are kept in `CLAUDE.local.md`, run it again with `--local`.
<!-- only: codex -->
- **refused:** tell the owner the reason and what to fix, and stop there. When the reason is that this project uses vibe-flow in another tool, also explain that a project uses it in one tool only, because each has its own models and rules file, and that the planning documents, the tickets and the project's own rules stay as they are. When setup runs again after the change, it asks for every setting anew. Never copy them from the other tool's file: it may hold values the owner keeps out of Git.
<!-- end only -->
- **Nothing to change**, and all settings have a value: show the settings, say how to change one, and stop, unless the owner already asked for a change or the project's own text clashes with the flow, by "Rules that clash" in step 2.

## 2. Ask

Everything in one message: numbered questions, options a/b/c, one recommendation each. Ask only what the project does not answer:

<!-- only: claude -->
- `chat_language`, `code_model` and `review_model` (`opus`, `fable`, `sonnet` or `haiku`; recommend two different ones), when the file is new.
<!-- only: codex -->
- `chat_language`, `code_model` and `review_model` (full names of Codex models; recommend the defaults `gpt-6.2-sol` to write and `gpt-6.3-astra` to review, or two others that differ), when the file is new.
<!-- end only -->
- `tracker` (`github`, `gitlab` or `jira`; with the code on Bitbucket only `jira`), `tracker_project` (`<owner>/<number>` of the GitHub Project, `<group>/<project>` on GitLab, or `<site>/<KEY>` of the Jira project, such as `acme.atlassian.net/SHOP`) and `assignee` (a login on the code host, also with Jira; Bitbucket has no use for it). In a public repository, say that the Jira site's name becomes public with the settings. They may stay `unset` until tickets are made. The owner connects the tracker themselves; do not sign in or create a board here.
- **`code_graph`**, when it is `unset` or missing. [CodeGraph](https://github.com/colbymchenry/codegraph) is an index of the code on the owner's machine that finds callers and the right files without reading everything; the larger the project, the more it helps. See whether `codegraph --version` runs and whether `.codegraph/` is there. a) `codegraph`: every build uses it, and works as usual on a machine without it. Recommend this when it is installed or the project has more than a few hundred code files. b) `none`. The answer is saved, and no other command asks again. With a), give the owner the commands that are still missing, and install nothing yourself:
  - `npm install -g @colbymchenry/codegraph` installs it. It sends anonymous usage numbers; `codegraph telemetry off` stops that.
  - `codegraph init --local-only` builds the index and keeps it out of Git. That takes seconds for a thousand files and minutes for tens of thousands. Offer to run this one when CodeGraph is installed.
<!-- only: claude -->
  - `claude mcp add codegraph -- codegraph serve --mcp` lets the reviewer ask it too. The name has to be `codegraph`. Claude Code has to be restarted after it.
<!-- end only -->
  When `git status --porcelain .codegraph` names an index that is there already, a build would stop because of it: offer `codegraph init --local-only`, which also takes an existing index out of Git.
- **Documents that already exist**, unless the settings already name them or the project has no files of its own yet. Show one table with a row for each of the four: brief, use cases, UI design, ADRs; what you found, with its path; and your recommendation. For each row the owner chooses:
  a) use it where it is: the path you found, or one the owner types;
  b) there is none yet: keep the default path, and vibe-flow writes it later;
  c) the project does without it: `none`.
  Ask this also when you found nothing, since you may have missed it. Name a document that looks unfinished or outdated: with a) it counts as approved unless it says otherwise. One path per row; for documents in several places, ask which folder or index file leads. A document outside the repository has to be copied in first; offer it with the default path. Pass the answers as `--set brief=...`, `use_cases`, `ui_design` and `adrs`. Setup itself never moves, copies over or rewrites a document.
<!-- only: claude -->
- Where the rules go, only if other people work in this repository: a) `{{rules_file}}`, shared with everyone; b) `CLAUDE.local.md` (`--local`), which changes no tracked file.
- Whether to turn off Claude Code's own `Co-Authored-By` and "Generated with" lines for this project (`--attribution-off`). Recommend yes, because the shared rules leave them out.
<!-- only: codex -->
- **Rules in a file Codex does not read.** When the project keeps rules of its own in the file of another tool and {{rules_file}} does not name that file: a) add a line to {{rules_file}}, outside the block, that says to read that file first (recommend this); b) leave it out.
<!-- end only -->
- **Rules that clash.** Compare the project's own text with the shared rules in the diff, and with how a ticket is built: `{{root}}/skills/start-ticket/SKILL.md`, and `ticket-size.md`, `planning.md` and `review-loop.md` in `{{root}}/references/`. Look for a process the project describes a second time: what gets a review and how often, what a plan holds, extra files for a review, when an ADR may be edited. The project's text wins, so the ticket would go by the old way. Recommend b) for those, and keep what only this project knows, such as its sensitive areas. For each contradiction, quote both with file and line, and ask: a) keep the project's rule (the text outside the block wins); b) change the project's text, showing the new words. Name plain repetitions together in one question. Never edit the owner's text without a yes to that edit.
- **Hand edits in the block** (`state: edited`). For each one: a) move it to Project overrides, or b) drop it. Put the ones to move in a temporary file outside the project, one rule per bullet, and pass it with `--overrides`. Pass `--replace-edited` in both cases, once every edit is settled.

Mention project skills that do the same as one of this plugin's, and delete nothing.

## 3. Show and get a yes

Run the dry run again with the chosen options. Show the changes: the settings, any text that is removed or changed, and the other files touched. The shared rules can be named in one line with their version instead of printed. Say that a yes also commits these files, and on which branch. End the message there.

The branch is the current one, unless that is the default branch and the repository already has commits. Then it is `docs/planning`, by `{{root}}/references/planning-branch.md`.

{{claude:With `--local` there is no commit and no change of branch. }}Without a repository, or without a first commit, say that a yes also runs `git init` where needed and makes these files the first commit on the default branch.

## 4. Write

Only after a clear yes, and in this order:

1. Switch to the branch, if step 3 named another one. If that changed {{rules_file}}, the plan no longer fits: go back to step 3.
2. Run the apply script with the same options and the plan ID. If it refuses, go back to step 3.
3. Make the edits to the project's own text that the owner agreed to.
4. Commit only the files setup changed: `chore: set up vibe-flow`, or `chore: update vibe-flow rules`.{{claude: With `--local` there is nothing to commit.}}
5. If files under `docs/superpowers/` are tracked, leave them and say so.
6. In a new file, offer to fill in Commands and Architecture later, when they are known. Do not invent them.
<!-- only: codex -->
7. Tell the owner once: commits, pushes, `gh` and Docker will ask for approval, and they can allow for good the commands they trust; and `/hooks` in the CLI, or Settings > Hooks in the desktop app, is where they review and trust the two hooks of vibe-flow, now and after each update. Building a ticket does not start without them.
<!-- end only -->

If `{{command:new-project}}` started this step, continue with its instructions. Otherwise say what comes next: `{{command:new-project}}` for a new project, `{{command:start-ticket}}` for one that has tickets. If the commit is on `docs/planning`, that branch has to be merged first: offer to push it and open the pull request by `{{root}}/references/pull-request.md`; never merge.
