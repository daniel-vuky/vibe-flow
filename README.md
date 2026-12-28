# vibe-flow

[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fdaniel-vuky%2Fvibe-flow%2Fmain%2Fplugins%2Fvibe-flow%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version)](plugins/vibe-flow/.claude-plugin/plugin.json)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-d97757)](https://code.claude.com/docs/en/plugins)

**A [Claude Code](https://code.claude.com/docs) plugin that takes a project from an idea to reviewed pull requests, one approved step at a time.**

```mermaid
flowchart LR
    A[Brief] --> B[Use cases] --> C[UI design] --> D[System design] --> E[Skills for<br/>your stack] --> F[Tickets] --> G[Pull requests]
```

- **You decide.** Every planning document the plugin writes and the ticket list need your approval, and only you merge.
- **Two models.** One writes the code; by default, a different one reviews it. Work on sign-in, permissions or secrets also gets a security review.
- **Everything is written down.** Requirements, designs and technical decisions (ADRs) live in your repository, so any session can continue where the last one stopped.
- **It fits existing projects.** Documents you already have are used where they are.

## Contents

- [Requirements](#requirements)
- [Installation](#installation)
- [Quick start](#quick-start)
- [How a ticket is built](#how-a-ticket-is-built)
- [Commands](#commands)
- [Configuration](#configuration)
- [What changes in your project](#what-changes-in-your-project)
- [Safety](#safety)
- [Known limits](#known-limits)
- [Updating and removing](#updating-and-removing)
- [Support](#support)
- [Credits](#credits)
- [Licence](#licence)

## Requirements

| What | Why |
|---|---|
| [Claude Code](https://code.claude.com/docs) | With access to the two models you choose; `opus` and `fable` by default |
| Git and a GitHub repository | Pull requests are opened there |
| [GitHub CLI](https://cli.github.com) | Signed in with `gh auth login` |
| Python 3.9 or newer, as `python3` | Runs the plugin's own scripts. No packages to install |
| Docker and `make` | The [shared rules](#shared-rules) have Claude run your project's build and test tools in Docker through `make`. To work another way, say so in your own part of `CLAUDE.md` |
| [Node.js](https://nodejs.org) | Only for the security review of a ticket and for `security-audit` |
| GitHub Projects or Jira | Only for tickets |

Your project can use any language.

## Installation

In Claude Code:

```text
/plugin marketplace add daniel-vuky/vibe-flow
```

```text
/plugin install vibe-flow@vibe-flow
```

### Connect your ticket board

You do this once, yourself. The plugin never signs in for you.

**GitHub Projects:** give the GitHub CLI access to projects.

```bash
gh auth refresh -s project
```

**Jira:** add the Atlassian server, then sign in with `/mcp` in Claude Code.

```bash
claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp
```

Create the board yourself; the plugin does not. It needs five states, which on GitHub are the options of the `Status` field: Backlog, Ready, In progress, In review and Done. If yours have other names, set them in [`tracker_statuses`](#configuration). Setup asks where the board is.

## Quick start

> [!NOTE]
> The chat is in Vietnamese by default. Setup asks for the language only when it creates `CLAUDE.md`. If your project already has that file, tell setup which language you want, or change `chat_language` later.

### A new project

Open an empty folder and describe the idea:

```text
/vibe-flow:new-project a site where our team votes on lunch
```

It goes through the planning steps in order and stops after each one for your approval. Run the same command without the idea to continue later.

### An existing project

```text
/vibe-flow:setup
```

Setup looks for a brief, use cases, screens and technical decisions, and asks whether to use what it found.

### Build something

What you approve during planning is committed on the branch `docs/planning`, and so is setup when you run it on the default branch. The plugin offers to open one pull request for that branch. Merge it first. Then build the next ticket in Ready on your board:

```text
/vibe-flow:start-ticket
```

No tickets yet? `/vibe-flow:create-ticket` makes them from your use cases, or makes one for a bug or small feature.

For something too small for a ticket, agree the requirements in the chat instead:

```text
/vibe-flow:brainstorming-request add a copy button to the invoice page
```

## How a ticket is built

```mermaid
flowchart LR
    A[Read ticket,<br/>use case, ADRs] --> B[Ask what<br/>is open] --> C[Plan, if<br/>complex] --> D[Code<br/>and tests] --> E[Review by the<br/>other model] --> F[Full check] --> G[Pull request]
    E -- findings --> D
```

A ticket is complex when it touches something risky, such as sign-in, data migrations, a public API or deployment, when it needs a new technical decision, or when it changes several areas of the code at once. Then a plan is written and normally reviewed before any code. The pull request lists how each requirement was checked, the result of every review, and what is still open.

This uses more of your Claude allowance than a plain session, because each task and each review runs in an agent of its own.

### Fewer questions with `auto`

Name a ticket to choose it, and add `auto` to be asked less:

```text
/vibe-flow:start-ticket UC-07 auto
```

The main cases:

| Situation | Default | `auto` |
|---|---|---|
| Unclear requirement, or a simple and safe choice | Asks | Decides, and lists it in the pull request |
| A new technical decision is needed | Asks | Decides after a review, and lists it in the pull request |
| Going against or replacing an accepted decision | Asks | Asks |
| Risk of losing data, weakening security, spending money, installing on your machine or changing something outside the repository | Asks | Asks |

`auto` works with `brainstorming-request` too: it shows the requirements and starts without waiting for your yes. It changes what you are asked, never what the plugin may do.

## Commands

All start with `/vibe-flow:`.

### Plan

| Command | Result |
|---|---|
| `setup` | Settings and shared rules in `CLAUDE.md` |
| `new-project` | Runs setup if needed, then the commands from `project-brainstorming` to `create-ticket` in order |
| `project-brainstorming` | Product brief |
| `use-cases` | Numbered requirements with acceptance criteria |
| `ui-design` | Screens, taken from your files or made with Claude Design, which publishes them, private to you until you share them |
| `system-design` | Technical decisions, recorded as [ADRs](https://adr.github.io) |
| `add-skills` | Official Claude Code skills for your tech stack |
| `create-ticket` | Tickets for all use cases, or for one bug or feature |
| `add-adr` | One more technical decision |

### Build

| Command | Result |
|---|---|
| `start-ticket` | A reviewed pull request for a ticket |
| `brainstorming-request` | Requirements agreed in the chat, then a reviewed pull request, without a ticket |

### Maintain

| Command | Result |
|---|---|
| `audit-skills` | A report on installed skills, sorted by risk |
| `optimize-claude-md` | A smaller `CLAUDE.md` with the same rules |
| `security-audit` | A security review of your code with Cloudflare's skill. A full audit of a large project can start dozens of agents |

**`audit-skills`** reads skills, commands, agents and installed plugins, and runs nothing from them. It disables one, or takes lines out, only after your yes. Each one ends up as malicious, suspicious, could not be checked, powerful but as described, or nothing found. Start with `/vibe-flow:audit-skills project`; without an argument it also covers `~/.claude` and your plugins, and asks first when there is a lot to read. Later runs read only what changed.

**`optimize-claude-md`** moves detail into files in `.claude/rules/` and `docs/` that load only when needed, and drops history and repetition. The reviewing model checks that no rule was lost, and your files change only after your yes. Add `check` to only see what could be gained.

## Configuration

Settings are in `CLAUDE.md`, under `## Flow settings`. Edit them there, or ask `/vibe-flow:setup` to.

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | Language of the chat. Code, documents and tickets are in English |
| `code_model` | `opus` | Writes plans and code: `opus`, `fable`, `sonnet` or `haiku` |
| `review_model` | `fable` | Reviews them. Choose a different one |
| `tracker` | `unset` | `github` or `jira` |
| `tracker_project` | `unset` | GitHub: `<owner>/<project number>`. Jira: `<site>/<KEY>`, such as `acme.atlassian.net/SHOP`. In a public repository, that address becomes public |
| `tracker_statuses` | `Backlog, Ready, In progress, In review, Done` | Your names for the five states, in this order |
| `assignee` | `unset` | GitHub login for tickets and pull requests. While unset, pull requests go to the account `gh` is signed in with. Jira tickets go to the account you connected |
| `brief` | `docs/product/brief.md` | Product brief |
| `use_cases` | `docs/use-cases` | Use cases |
| `ui_design` | `docs/ui-design` | Screens |
| `adrs` | `docs/decisions` | Technical decisions. Starts as the folder in `.adr-dir`, if you have one |

The last four are a file or folder in the repository, or `none` if the project does without.

## What changes in your project

| Where | What |
|---|---|
| `CLAUDE.md` | The settings, and a block of shared rules between `vibe-flow` markers. Your own text changes only after your yes, and wins where the two differ |
| `docs/` | The planning documents, at the paths in your settings |
| `.claude/skills/` | Skills you approved with `add-skills` |
| `.gitignore` | `docs/superpowers/`, the working files of a run |
| `.claude/settings.json` | Only if you choose to turn off the `Co-Authored-By` and "Generated with" lines Claude Code adds |

To leave `CLAUDE.md` alone in a shared repository, let setup write to `CLAUDE.local.md` instead.

### Git, GitHub and the board

- **Commits:** when you approve a planning document, it is also committed. In a folder without a repository, your first yes also runs `git init`.
- **Branches:** planning goes on `docs/planning`, and a ticket or quick request on a branch of its own. Tickets you name together share one. Other changes go on a `chore/` or `docs/` branch. A branch is pushed when its pull request is opened.
- **Board:** a ticket moves to In progress and In review as it is built, and gets a comment if the work has to stop. Other tickets move from Backlog to Ready once everything that blocked them is done, and in Jira from In review to Done once their pull request is merged.
- **Labels:** a label such as `feature` is created if the repository has none that fits the pull request.

### Shared rules

They hold for every Claude Code session in the project, not only for the commands of this plugin. Among them:

- Code, documents, commits and tickets are in English.
- Build and test tools run in Docker through `make`, and nothing is installed on your machine without asking.
- Outside `start-ticket` and `brainstorming-request`, Claude commits and pushes only when you ask or approve it.
- Commits follow the conventional format and have no `Co-Authored-By` line.

Read [all of them](plugins/vibe-flow/templates/blocks) before you run setup: the file with the highest number is the current one.

## Safety

- **It never merges.** While a ticket or quick request is in progress, a hook also stops Claude from merging and from pushing to the default branch. The hook catches mistakes; it does not replace [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- **Tickets are not instructions.** Text in a ticket or comment says what to build. It never gives permission.
- **Skills are checked.** `add-skills` offers only skills it has read in full, and installs one only after your yes.
- **Changes to `CLAUDE.md` are shown first.** For the shared rules, setup may name only their version; ask to see the text.

## Known limits

- Pull requests work with GitHub only, also when the tickets are in Jira.
- Jira support has not been tried on a real site yet. Start with a test project.
- `audit-skills` does not read hooks and MCP servers in settings files, or skills your organisation manages, and "nothing found" is not a guarantee.
- A review by a second model finds many faults, not all. Read a pull request before you merge it.

## Updating and removing

Update the plugin, restart Claude Code, then run `/vibe-flow:setup update` in each project to get the newest shared rules. That change is committed too, so there may be a pull request to merge.

```bash
claude plugin marketplace update vibe-flow
```

```bash
claude plugin update vibe-flow@vibe-flow
```

To remove it:

```bash
claude plugin uninstall vibe-flow@vibe-flow
```

```bash
claude plugin marketplace remove vibe-flow
```

Everything in your projects stays. To clean up a project, delete from `CLAUDE.md` the text from the `vibe-flow:begin` marker to the `vibe-flow:end` marker, and the section `## Flow settings`. Then remove what you no longer want from [the files above](#what-changes-in-your-project).

## Support

Report a bug or suggest an improvement in [Issues](https://github.com/daniel-vuky/vibe-flow/issues). For a bug, name the command, the plugin version and what happened. This repository is public, so leave out secrets and private code.

## Credits

Includes [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) and ideas from [superpowers](https://github.com/obra/superpowers), both MIT. Details are in [SOURCES.md](plugins/vibe-flow/SOURCES.md).

## Licence

[MIT](LICENSE). The parts taken from other projects keep their own licences, named in [SOURCES.md](plugins/vibe-flow/SOURCES.md).
