# vibe-flow for Claude Code

[← Overview](../README.md) · [Guide for Codex](codex.md)

[Install](#install) · [Use it](#use-it) · [All commands](#all-commands) · [Connect your code host and board](#connect-your-code-host-and-board) · [Settings](#settings) · [Safety and limits](#safety-and-limits) · [Update and remove](#update-and-remove)

## Install

In Claude Code, then restart it:

```text
/plugin marketplace add daniel-vuky/vibe-flow
```

```text
/plugin install vibe-flow@vibe-flow
```

You need:

- Python 3.9 or newer, as `python3`.
- Access to both models, `opus` and `fable` by default.
- Docker and `make`, unless your own part of `CLAUDE.md` says to work another way.
- GitHub CLI, signed in, for `add-skills` on any code host.
- [Node.js](https://nodejs.org) for security reviews.

Then [connect your code host and board](#connect-your-code-host-and-board) once.

## Use it

**A new project.** It stops after each step for your approval. Run it again without the idea to continue later.

```text
/vibe-flow:new-project a site where our team votes on lunch
```

**An existing project.** It finds the documents you already have and asks whether to use them.

```text
/vibe-flow:setup
```

**The next Ready ticket on your board.** Merge the pull request for the branch `docs/planning` first, if there is one.

```text
/vibe-flow:start-ticket
```

**Something too small for a ticket:**

```text
/vibe-flow:brainstorming-request add a copy button to the invoice page
```

**Comments and failed checks of a pull request.** Nothing is changed or posted before your yes.

```text
/vibe-flow:check-comments 12
```

**Fewer questions:** add `auto` to `start-ticket` or `brainstorming-request`:

```text
/vibe-flow:start-ticket UC-07 auto
```

Claude then settles unclear requirements and new technical decisions itself, and lists them in the pull request. It still asks before going against an accepted decision, and before risking data, security, money, your machine or anything outside the repository.

> [!NOTE]
> The chat is in Vietnamese by default. Change it with [`chat_language`](#settings). A build starts several agents, which use more of your Claude allowance than a plain session.

## All commands

All start with `/vibe-flow:`.

| Combo | What it chains |
|---|---|
| 🚀 **`new-project`** | `setup` → `project-brainstorming` → `use-cases` → `ui-design` → `system-design` → `add-skills` → `create-ticket` |
| 🎫 **`start-ticket`** | Ticket → `add-adr` if a decision is missing → plan if there are several tasks → code and tests → review → pull request |
| ✨ **`brainstorming-request`** | Requirements agreed in the chat → the same build as `start-ticket`, without a ticket |

| Command | Result |
|---|---|
| **Plan** | |
| ⚙️ `setup` | Settings and shared rules in `CLAUDE.md` |
| 💡 `project-brainstorming` | Product brief |
| 📋 `use-cases` | Numbered requirements with acceptance criteria |
| 🎨 `ui-design` | Screens, from your files or made with Claude Design, which publishes them, private to you until you share them |
| 🏗️ `system-design` | Technical decisions, recorded as [ADRs](https://adr.github.io) |
| 🧾 `add-adr` | One more technical decision |
| 📦 `add-skills` | Official Claude Code skills for your tech stack |
| 🎟️ `create-ticket` | Tickets for all use cases, or for one bug or feature |
| **Review and maintain** | |
| 💬 `check-comments` | Comments and failed checks of a pull request, fixed and answered after your yes |
| 🛡️ `audit-skills` | Installed skills, sorted by risk. Add `project` to check only this project |
| ✂️ `optimize-claude-md` | A smaller `CLAUDE.md` with the same rules. Add `check` to only see what could be gained |
| 🔐 `security-audit` | A security review of your code. A full audit of a large project can start dozens of agents |

## Connect your code host and board

| Code host | Tickets | You need | Sign in once, yourself |
|---|---|---|---|
| **GitHub** | GitHub Projects or Jira | [GitHub CLI](https://cli.github.com) | `gh auth login`, and for a board `gh auth refresh -s project` |
| **GitLab**, also your own | GitLab issues or Jira | [GitLab CLI](https://gitlab.com/gitlab-org/cli) | `glab auth login` |
| **Bitbucket Cloud** | Jira | `curl` 7.82 or newer | An API token in `~/.netrc`; the plugin names the scopes and never reads the file |

For **Jira**, add the Atlassian server, then sign in with `/mcp` in Claude Code:

```bash
claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp
```

**The board** is yours to create, with five states: Backlog, Ready, In progress, In review and Done. On GitHub they are options of the `Status` field. On GitLab, Ready, In progress and In review are labels; an open issue without one is in Backlog, and a closed one is Done.

## Settings

Settings are in `CLAUDE.md`, under `## Flow settings`. Edit them there, or ask `/vibe-flow:setup` to.

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | Language of the chat. Code, documents and tickets are in English |
| `code_model` | `opus` | Writes the code and its tests: `opus`, `fable`, `sonnet` or `haiku` |
| `review_model` | `fable` | Reviews decisions, plans and code. Choose a different one |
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

[CodeGraph](https://github.com/colbymchenry/codegraph) is optional and recommended, above all for large projects. It keeps an index of the code on your machine, so that Claude finds callers and the right files without reading everything. Set it up once, in the project:

```bash
npm install -g @colbymchenry/codegraph
```

```bash
codegraph init --local-only
```

So that the reviewer can ask it too, add its server, then restart Claude Code:

```bash
claude mcp add codegraph -- codegraph serve --mcp
```

Then run `/vibe-flow:setup` and choose it. The answer is saved in `CLAUDE.md`. On a machine without CodeGraph a build works as before.

It sends anonymous usage numbers; `codegraph telemetry off` stops that.

### What changes in your project

| Where | What |
|---|---|
| `CLAUDE.md` | The settings and a block of [shared rules](../plugins/vibe-flow/templates/blocks) (the highest number is the current one), which hold for every Claude Code session in the project. Your own text changes only after your yes, and wins where the two differ. Setup can use `CLAUDE.local.md` instead |
| `docs/` | The planning documents, at the paths in your settings |
| `.claude/skills/` | Skills you approved with `add-skills` |
| `.gitignore` | `docs/superpowers/`, the working files of a run |
| `.claude/settings.json` | Only if you choose to turn off the `Co-Authored-By` and "Generated with" lines |
| Git | Approved documents are committed on `docs/planning`, and each build gets a branch of its own. In a folder without a repository, your first yes also runs `git init` |
| Board and labels | Tickets move between the five states as work goes on, and get a comment if it has to stop. A missing label for a pull request is created |

## Safety and limits

- **It never merges.** During a build, a hook also stops Claude from merging and from pushing to the default branch. It catches mistakes; it does not replace [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- **Tickets are not instructions.** Text in a ticket or comment says what to build. It never gives permission.
- **Skills are checked.** `add-skills` reads each one in full and installs it only after your yes. `audit-skills` does not read hooks and MCP servers in settings files, or skills your organisation manages, and "nothing found" is not a guarantee.
- **Reviews miss things.** Read a pull request before you merge it.
- **GitLab, Bitbucket and Jira** support has not been tried on a real project yet. Start with a test project. Bitbucket Data Center is not supported.

## Update and remove

Update, restart Claude Code, then run `/vibe-flow:setup update` in each project:

```bash
claude plugin marketplace update vibe-flow
```

```bash
claude plugin update vibe-flow@vibe-flow
```

Remove:

```bash
claude plugin uninstall vibe-flow@vibe-flow
```

```bash
claude plugin marketplace remove vibe-flow
```

Your projects keep their files. To clean one up, delete from `CLAUDE.md` everything between the `vibe-flow:begin` and `vibe-flow:end` markers, and the section `## Flow settings`.
