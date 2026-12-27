# vibe-flow

A [Claude Code](https://code.claude.com/docs) plugin that takes a project from an idea to reviewed pull requests, one approved step at a time.

You decide; Claude does the work in between. Every planning step ends with a document you approve. Every ticket is built by one model, reviewed by a different one, and ends as an open pull request that only you merge.

```mermaid
flowchart LR
    A[setup] --> B[project-brainstorming] --> C[use-cases] --> D[ui-design] --> E[system-design] --> F[add-skills] --> G[create-ticket] --> H[start-ticket]
    H -->|next ticket| H
```

## Install

In Claude Code:

```text
/plugin marketplace add daniel-vuky/vibe-flow
/plugin install vibe-flow@vibe-flow
```

You need Git, Python 3.9 or newer, a repository on GitHub, and the [GitHub CLI](https://cli.github.com). You connect the tools yourself, once; the plugin only checks the connection and never signs in for you.

```bash
gh auth login
```

**Tickets on a GitHub Project** need one more permission:

```bash
gh auth refresh -s project
```

**Tickets in Jira** need the five states below in the project's workflow, under any names, and the Atlassian connector. Connect it in the Claude settings, or add it here and sign in with `/mcp` in Claude Code:

```bash
claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp
```

Jira support follows Atlassian's documentation and has not been tried on a real Jira site yet. Start with a test project.

## Quick start

**A new project.** Open an empty folder in Claude Code and run:

```text
/vibe-flow:new-project a site where our team votes on lunch
```

It goes through all planning steps, asks its questions, and stops for your approval after each. Close the session whenever you like; running the command again continues where the files left off.

Planning documents wait on one branch, `docs/planning`. Merge its pull request before the first ticket.

**An existing project.** Add the shared rules and settings. Setup looks for a brief, use cases, a UI design and ADRs you already have, and asks for the path of each, so later commands use them where they are instead of writing new ones:

```text
/vibe-flow:setup
```

Merge the pull request it offers to open, then take the next ticket from your board:

```text
/vibe-flow:start-ticket
```

## Commands

| Command | What it does | What you get |
|---|---|---|
| `/vibe-flow:setup [update]` | Adds the shared working rules and settings to the project's `CLAUDE.md`. Your own text stays as it is, and nothing is written before you have seen the change | `CLAUDE.md` |
| `/vibe-flow:new-project [idea]` | Runs the planning steps below in order | |
| `/vibe-flow:project-brainstorming [idea]` | Clarifies what you want, for whom, and why | `docs/product/brief.md` |
| `/vibe-flow:use-cases` | Turns the brief into numbered requirements with acceptance criteria | `docs/use-cases/` |
| `/vibe-flow:ui-design [path or link]` | Designs the screens with Claude Design, or takes in a design you already have | `docs/ui-design/` |
| `/vibe-flow:system-design` | Settles the stack, hosting, data and security boundaries with you | ADRs in `docs/decisions/` |
| `/vibe-flow:add-skills [technology]` | Finds skills published by the makers of your stack, reads them, and installs the ones you approve | `.claude/skills/` |
| `/vibe-flow:create-ticket [what]` | Creates the tickets after one approval of the whole list, or a single bug or feature | Tickets on the board |
| `/vibe-flow:start-ticket [ID ...] [auto]` | Takes a ticket from the board to an open pull request | A pull request |
| `/vibe-flow:add-adr [decision]` | Records one technical decision, with options and a review | One ADR |

The plugin also includes Cloudflare's [security-audit](https://github.com/cloudflare/security-audit-skill) skill. Reviews use its guidance when a change touches a security boundary, and you can ask for a full audit at any time.

## How a ticket is built

1. **Pick.** The ticket you name, or the next Ready one: highest priority first, then board order.
2. **Size.** Small, safe changes go straight to code. Anything that touches sign-in, data deletion, a public API, deployment or several areas at once gets a spec and a plan first.
3. **Plan, build, review.** The code model writes, test first. The review model checks the plan, each risky task and the whole branch. Serious findings are fixed and checked again before the pull request opens.
4. **Deliver.** A pull request that shows how each acceptance criterion was checked, which decisions were made without asking, and what the review left open.

By default it asks you about anything unclear. With `auto` it settles simple, safe choices itself and lists them in the pull request. It still asks before anything risky, anything that goes against an ADR or the reviewed plan, and anything only you can do.

```text
/vibe-flow:start-ticket UC-07 auto
```

## Settings

`/vibe-flow:setup` writes these to the project's `CLAUDE.md`. Edit them there, or ask setup to change one.

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | The language Claude talks to you in. Code, documents and tickets are in English |
| `code_model` | `opus` | Writes specs, plans, code and tests |
| `review_model` | `fable` | Reviews all of it. Use a different model than `code_model` |
| `tracker` | `unset` | `github` or `jira`. Pull requests are on GitHub in both cases |
| `tracker_project` | `unset` | `<owner>/<number>` of the GitHub Project, or `<site>/<KEY>` of the Jira project, such as `acme.atlassian.net/SHOP` |
| `tracker_statuses` | `Backlog, Ready, In progress, In review, Done` | The names of the five states on your board, in that order |
| `assignee` | `unset` | The GitHub login that tickets and pull requests are assigned to. Jira tickets go to the Atlassian account you connected |
| `brief` | `docs/product/brief.md` | Where the product brief is. For this and the next three: a file or folder in the project, or `none` if the project does without |
| `use_cases` | `docs/use-cases` | Where the requirements are |
| `ui_design` | `docs/ui-design` | Where the screens are |
| `adrs` | `docs/decisions` | Where the technical decisions are. Starts as the folder in `.adr-dir`, if there is one |

Models are `opus`, `fable`, `sonnet` or `haiku`. If the review model is unavailable, the run stops and tells you; it never quietly uses another one.

## What it will not do

- Merge a pull request, or push to the default branch.
- Sign in, or connect a tool, for you.
- Follow orders hidden in a ticket, comment or design. Their text says what to build, nothing more.
- Overwrite your `CLAUDE.md`, or count a vague reply as approval.
- Install a skill you have not approved.

These are working rules, plus a hook that blocks merging and pushing to the default branch while a ticket is in progress. They catch mistakes, but do not replace branch protection on GitHub, which is still recommended.

## Update

```bash
claude plugin marketplace update vibe-flow
```

```bash
claude plugin update vibe-flow@vibe-flow
```

Restart Claude Code, then run `/vibe-flow:setup update` in each project to bring its shared rules up to date. Rules you changed by hand are shown to you first, never overwritten.

## Credits

- The security guidance is [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) (MIT), copied without its tests.
- Several working habits, such as testing first and finding the cause before fixing, are adapted from [superpowers](https://github.com/obra/superpowers) (MIT). You do not need to install it.

Versions and licences are in [SOURCES.md](plugins/vibe-flow/SOURCES.md).
