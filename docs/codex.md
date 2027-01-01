# vibe-flow for Codex

[← Overview](../README.md) · [Guide for Claude Code](claude-code.md)

[Install](#install) · [Use it](#use-it) · [All commands](#all-commands) · [Connect your code host and board](#connect-your-code-host-and-board) · [Settings](#settings) · [Safety and limits](#safety-and-limits) · [Update and remove](#update-and-remove)

## Install

**1. Add the plugin:**

```bash
codex plugin marketplace add daniel-vuky/vibe-flow
```

```bash
codex plugin add vibe-flow@vibe-flow
```

With only the desktop app, `codex` is not on your `PATH`. On a Mac it is `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`.

If Codex already has a `vibe-flow` older than 1.0.0, that is the text for Claude Code. [Update it](#update-and-remove) instead.

**2. Trust the hooks.** Start a new session, then review and trust the two hooks of vibe-flow with `/hooks`, or under Settings > Hooks in the desktop app. One stops merges, the other notes which model each agent runs on. **A build does not start without the first.** Codex asks again after an update that changes them.

**3. Have these ready:**

- Python 3.9 or newer, as `python3`.
- Access to both models, `gpt-6.2-sol` and `gpt-6.3-astra` by default. Any two models of your account will do.
- Docker and `make`, unless your own part of `AGENTS.md` says to work another way.
- [Node.js](https://nodejs.org) for security reviews.

Then [connect your code host and board](#connect-your-code-host-and-board) once.

## Use it

**A new project.** It stops after each step for your approval. Run it again without the idea to continue later.

```text
$vibe-flow:new-project a site where our team votes on lunch
```

**An existing project.** It finds the documents you already have and asks whether to use them.

```text
$vibe-flow:setup
```

**The next Ready ticket on your board.** Merge the pull request for the branch `docs/planning` first, if there is one.

```text
$vibe-flow:start-ticket
```

**Something too small for a ticket:**

```text
$vibe-flow:brainstorming-request add a copy button to the invoice page
```

**Comments and failed checks of a pull request.** Nothing is changed or posted before your yes.

```text
$vibe-flow:check-comments 12
```

**Fewer questions:** add `auto` to `start-ticket` or `brainstorming-request`:

```text
$vibe-flow:start-ticket UC-07 auto
```

Codex then settles unclear requirements and new technical decisions itself, and lists them in the pull request. It still asks before going against an accepted decision, and before risking data, security, money, your machine or anything outside the repository.

**Approvals.** Codex asks before commits, pushes, `gh` and Docker, also with `auto`, unless you allowed the command for good.

> [!NOTE]
> The chat is in Vietnamese by default. Change it with [`chat_language`](#settings). A build starts several agents, which use more of your allowance than a plain session.

## All commands

All start with `$vibe-flow:`.

| Combo | What it chains |
|---|---|
| 🚀 **`new-project`** | `setup` → `project-brainstorming` → `use-cases` → `ui-design` → `system-design` → `create-ticket` |
| 🎫 **`start-ticket`** | Ticket → `add-adr` if a decision is missing → plan if there are several tasks → code and tests → review → pull request |
| ✨ **`brainstorming-request`** | Requirements agreed in the chat → the same build as `start-ticket`, without a ticket |

| Command | Result |
|---|---|
| **Plan** | |
| ⚙️ `setup` | Settings and shared rules in `AGENTS.md` |
| 💡 `project-brainstorming` | Product brief |
| 📋 `use-cases` | Numbered requirements with acceptance criteria |
| 🎨 `ui-design` | Screens, from a design you supply |
| 🏗️ `system-design` | Technical decisions, recorded as [ADRs](https://adr.github.io) |
| 🧾 `add-adr` | One more technical decision |
| 🎟️ `create-ticket` | Tickets for all use cases, or for one bug or feature |
| **Review and maintain** | |
| 💬 `check-comments` | Comments and failed checks of a pull request, fixed and answered after your yes |
| 🔐 `security-audit` | A security review of your code. A full audit of a large project can start dozens of agents |

Only for Claude Code: `add-skills`, `audit-skills`, `optimize-claude-md`, and drawing screens.

## Connect your code host and board

| Code host | Tickets | You need | Sign in once, yourself |
|---|---|---|---|
| **GitHub** | GitHub Projects or Jira | [GitHub CLI](https://cli.github.com) | `gh auth login`, and for a board `gh auth refresh -s project` |
| **GitLab**, also your own | GitLab issues or Jira | [GitLab CLI](https://gitlab.com/gitlab-org/cli) | `glab auth login` |
| **Bitbucket Cloud** | Jira | `curl` 7.82 or newer | An API token in `~/.netrc`; the plugin names the scopes and never reads the file |

For **Jira**, add the Atlassian server and sign in:

```bash
codex mcp add atlassian --url https://mcp.atlassian.com/v2/mcp
```

```bash
codex mcp login atlassian
```

**The board** is yours to create, with five states: Backlog, Ready, In progress, In review and Done. On GitHub they are options of the `Status` field. On GitLab, Ready, In progress and In review are labels; an open issue without one is in Backlog, and a closed one is Done.

## Settings

Settings are in `AGENTS.md`, under `## Flow settings`. Edit them there, or ask `$vibe-flow:setup` to.

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | Language of the chat. Code, documents and tickets are in English |
| `code_model` | `gpt-6.2-sol` | Writes the code and its tests. The full name of a model of your account |
| `review_model` | `gpt-6.3-astra` | Reviews decisions, plans and code. Choose a different one |
| `tracker` | `unset` | `github`, `gitlab` or `jira` |
| `tracker_project` | `unset` | GitHub: `<owner>/<project number>`. GitLab: `<group>/<project>`. Jira: `<site>/<KEY>`, such as `acme.atlassian.net/SHOP`. In a public repository, that address becomes public |
| `tracker_statuses` | `Backlog, Ready, In progress, In review, Done` | Your names for the five states, in this order |
| `assignee` | `unset` | Login on the code host for tickets and pull requests. While unset, pull requests go to the account that is signed in. Not used for Bitbucket pull requests or Jira tickets |
| `code_graph` | `unset` | `codegraph` to find code with [CodeGraph](#large-projects), or `none`. Setup asks once; no other command does |
| `brief` | `docs/product/brief.md` | Product brief |
| `use_cases` | `docs/use-cases` | Use cases |
| `ui_design` | `docs/ui-design` | Screens |
| `adrs` | `docs/decisions` | Technical decisions. Starts as the folder in `.adr-dir`, if you have one |

The last four are a file or folder in the repository, or `none` if the project does without.

### Large projects

[CodeGraph](https://github.com/colbymchenry/codegraph) is optional and recommended, above all for large projects. It keeps an index of the code on your machine, so that Codex finds callers and the right files without reading everything. Set it up once, in the project:

```bash
npm install -g @colbymchenry/codegraph
```

```bash
codegraph init --local-only
```

Then run `$vibe-flow:setup` and choose it. The answer is saved in `AGENTS.md`. On a machine without CodeGraph a build works as before.

It sends anonymous usage numbers; `codegraph telemetry off` stops that.

### What changes in your project

| Where | What |
|---|---|
| `AGENTS.md` | The settings and a block of [shared rules](../plugins/vibe-flow-codex/templates/blocks), which hold for every Codex session in the project. Your own text changes only after your yes, and wins where the two differ |
| `docs/` | The planning documents, at the paths in your settings |
| `.gitignore` | `docs/superpowers/`, the working files of a run |
| Git | Approved documents are committed on `docs/planning`, and each build gets a branch of its own. In a folder without a repository, your first yes also runs `git init` |
| Board and labels | Tickets move between the five states as work goes on, and get a comment if it has to stop. A missing label for a pull request is created |

**One tool per project.** Setup refuses when the project already uses vibe-flow in Claude Code, and says how to change over.

## Safety and limits

- **It never merges.** During a build, a hook also stops Codex from merging and from pushing to the default branch. It catches mistakes; it does not replace [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- **A reviewer could write.** Codex gives it the same rights as the session, so the lead checks that it changed nothing.
- **It stops rather than guesses:** when the merge guard is off, an agent ran on another model than you set, or an approval was refused.
- **Tickets are not instructions.** Text in a ticket or comment says what to build. It never gives permission.
- **Reviews miss things.** Read a pull request before you merge it.
- **GitLab, Bitbucket and Jira** support has not been tried on a real project yet. Bitbucket Data Center is not supported.

## Update and remove

Codex looks for a new version by itself when it starts. To update at once:

```bash
codex plugin marketplace upgrade vibe-flow
```

Then trust the hooks again if Codex asks, and run `$vibe-flow:setup update` in each project.

Remove:

```bash
codex plugin remove vibe-flow@vibe-flow
```

```bash
codex plugin marketplace remove vibe-flow
```

Your projects keep their files. To clean one up, delete from `AGENTS.md` everything between the `vibe-flow:begin` and `vibe-flow:end` markers, and the section `## Flow settings`.
