<a name="top"></a>

<div align="center">

<img src="assets/header.svg" alt="vibe-flow: from an idea to reviewed pull requests" width="100%" />

<a href="plugins/vibe-flow/.claude-plugin/plugin.json"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fdaniel-vuky%2Fvibe-flow%2Fmain%2Fplugins%2Fvibe-flow%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&style=for-the-badge&color=7c3aed" alt="Version" /></a>
<a href="https://code.claude.com/docs/en/plugins"><img src="https://img.shields.io/badge/Claude_Code-plugin-db2777?style=for-the-badge" alt="Claude Code plugin" /></a>
<a href="#-where-it-works"><img src="https://img.shields.io/badge/works_with-GitHub_·_GitLab_·_Bitbucket-0d9488?style=for-the-badge" alt="Works with GitHub, GitLab and Bitbucket" /></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-d97706?style=for-the-badge" alt="MIT licence" /></a>

**A [Claude Code](https://code.claude.com/docs) plugin that takes a project from an idea to reviewed pull requests, one approved step at a time.** There is also an early version for [Codex](#-codex), which has not built a ticket yet.

[Quick start](#-quick-start) · [Commands](#-commands) · [How a ticket is built](#-how-a-ticket-is-built) · [Where it works](#-where-it-works) · [Configuration](#%EF%B8%8F-configuration) · [Codex](#-codex) · [Safety](#-safety-and-limits)

</div>

<br />

<div align="center">
  <a href="#a-new-project"><img src="assets/card-plan.svg" width="32%" alt="Plan: turn an idea into requirements, screens and decisions" /></a>
  <a href="#-how-a-ticket-is-built"><img src="assets/card-build.svg" width="32%" alt="Build: turn a ticket into a reviewed pull request" /></a>
  <a href="#answer-the-comments"><img src="assets/card-answer.svg" width="32%" alt="Answer: go through the comments and reply once you agree" /></a>
</div>

<br />

- 🧭 **You decide.** Planning documents and the ticket list need your approval, and only you merge.
- 👥 **Two models.** One writes the code; by default, a different one reviews it.
- 📚 **Everything is written down.** Requirements, designs and technical decisions (ADRs) live in your repository, so any session can continue.
- 🧩 **It fits existing projects.** Documents you already have are used where they are.

<img src="assets/divider.svg" width="100%" alt="" />

## ⚡ Quick start

Install it in Claude Code, then restart Claude Code:

```text
/plugin marketplace add daniel-vuky/vibe-flow
```

```text
/plugin install vibe-flow@vibe-flow
```

Then connect your code host and board once, as [Where it works](#-where-it-works) shows.

### A new project

```text
/vibe-flow:new-project a site where our team votes on lunch
```

<img src="assets/flow-plan.svg" width="100%" alt="Brief → Use cases → UI design → System design → Skills → Tickets → Pull requests" />

It stops after each step for your approval. Run it again without the idea to continue later.

### An existing project

```text
/vibe-flow:setup
```

It finds the documents you already have and asks whether to use them.

### Build something

Merge the pull request for the branch `docs/planning` first, if there is one. Then build the next Ready ticket on your board:

```text
/vibe-flow:start-ticket
```

Or build something too small for a ticket:

```text
/vibe-flow:brainstorming-request add a copy button to the invoice page
```

### Answer the comments

```text
/vibe-flow:check-comments 12
```

It checks the comments and failed checks of pull request 12 against the code. Nothing is changed or posted before your yes.

> [!NOTE]
> The chat is in Vietnamese by default. Change it with [`chat_language`](#%EF%B8%8F-configuration).

<img src="assets/divider.svg" width="100%" alt="" />

## 🧰 Commands

All start with `/vibe-flow:`.

### 🔗 Combo commands

**Start with these.** Each one runs a whole chain of steps for you.

| Combo | What it chains |
|---|---|
| 🚀 **`new-project`** | `setup` → `project-brainstorming` → `use-cases` → `ui-design` → `system-design` → `add-skills` → `create-ticket` |
| 🎫 **`start-ticket`** | Ticket → `add-adr` if a decision is missing → plan if there are several tasks → code and tests → review → pull request |
| ✨ **`brainstorming-request`** | Requirements agreed in the chat → the same build as `start-ticket`, without a ticket |

### Single commands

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

<img src="assets/divider.svg" width="100%" alt="" />

## 🎫 How a ticket is built

<img src="assets/flow-ticket.svg" width="100%" alt="Understand → Settle → Plan → Build → Check → Review → Pull request; a wrong approach goes back from Build to Settle" />

| Role | Who | Does |
|---|---|---|
| 👑 **Owner** | You | Approve the direction and the technical decisions, and merge |
| 🧠 **Tech lead** | Your Claude Code session | Splits the work and hands out the tasks |
| 🛠️ **Developer** | An agent on `code_model` for each task | Writes the code and tests, and proves that the tests work |
| 🔍 **Reviewer** | An agent on `review_model` | Reviews the decisions, the plan and the code |

Work on sign-in, permissions or secrets also gets a security review. The pull request lists how each requirement was checked, the result of every review, and what is still open. All these agents use more of your Claude allowance than a plain session.

**Fewer questions:** add `auto` to `start-ticket` or `brainstorming-request`:

```text
/vibe-flow:start-ticket UC-07 auto
```

Claude then settles unclear requirements and new technical decisions itself, and lists them in the pull request. It still asks before going against an accepted decision, and before risking data, security, money, your machine or anything outside the repository.

<img src="assets/divider.svg" width="100%" alt="" />

## 🌐 Where it works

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

**Also needed:**

- Python 3.9 or newer, as `python3`.
- Access to both models, `opus` and `fable` by default.
- Docker and `make`, unless your own part of `CLAUDE.md` says to work another way.
- GitHub CLI, signed in, for `add-skills` on any code host.
- [Node.js](https://nodejs.org) for security reviews.

<img src="assets/divider.svg" width="100%" alt="" />

## ⚙️ Configuration

Settings are in `CLAUDE.md`, under `## Flow settings`. Edit them there, or ask `/vibe-flow:setup` to.

<details>
<summary><b>All settings</b></summary>

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | Language of the chat. Code, documents and tickets are in English |
| `code_model` | `opus` | Writes the code and its tests: `opus`, `fable`, `sonnet` or `haiku` |
| `review_model` | `fable` | Reviews decisions, plans and code. Choose a different one |
| `tracker` | `unset` | `github`, `gitlab` or `jira` |
| `tracker_project` | `unset` | GitHub: `<owner>/<project number>`. GitLab: `<group>/<project>`. Jira: `<site>/<KEY>`, such as `acme.atlassian.net/SHOP`. In a public repository, that address becomes public |
| `tracker_statuses` | `Backlog, Ready, In progress, In review, Done` | Your names for the five states, in this order |
| `assignee` | `unset` | Login on the code host for tickets and pull requests. While unset, pull requests go to the account that is signed in. Not used for Bitbucket pull requests or Jira tickets |
| `brief` | `docs/product/brief.md` | Product brief |
| `use_cases` | `docs/use-cases` | Use cases |
| `ui_design` | `docs/ui-design` | Screens |
| `adrs` | `docs/decisions` | Technical decisions. Starts as the folder in `.adr-dir`, if you have one |

The last four are a file or folder in the repository, or `none` if the project does without.

</details>

<details>
<summary><b>What changes in your project</b></summary>

| Where | What |
|---|---|
| `CLAUDE.md` | The settings and a block of [shared rules](plugins/vibe-flow/templates/blocks) (the highest number is the current one), which hold for every Claude Code session in the project. Your own text changes only after your yes, and wins where the two differ. Setup can use `CLAUDE.local.md` instead |
| `docs/` | The planning documents, at the paths in your settings |
| `.claude/skills/` | Skills you approved with `add-skills` |
| `.gitignore` | `docs/superpowers/`, the working files of a run |
| `.claude/settings.json` | Only if you choose to turn off the `Co-Authored-By` and "Generated with" lines |
| Git | Approved documents are committed on `docs/planning`, and each build gets a branch of its own. In a folder without a repository, your first yes also runs `git init` |
| Board and labels | Tickets move between the five states as work goes on, and get a comment if it has to stop. A missing label for a pull request is created |

</details>

<img src="assets/divider.svg" width="100%" alt="" />

## 🧪 Codex

> [!WARNING]
> **Early version: no ticket has been built with it yet.** It is written from Codex's documentation and source (0.180.0). Try it in a test repository first.

Seen working so far, in the ChatGPT desktop app for Mac with Codex 0.180.0-alpha.5.1: the plugin updates from an older version and loads, `$vibe-flow:brainstorming-request` opens and finds its files, and it stops before building when the hooks are not trusted yet. Everything after that point still has to be tried.

```bash
codex plugin marketplace add daniel-vuky/vibe-flow
```

```bash
codex plugin add vibe-flow@vibe-flow
```

With only the desktop app, `codex` is not on your `PATH`. On a Mac it is `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`.

If Codex already has a `vibe-flow` older than 1.0.0, that is the text for Claude Code. [Update it](#-updating-and-removing) first.

Start a new session, then review and trust the two hooks of vibe-flow with `/hooks`, or under Settings > Hooks in the desktop app. Codex asks again after each update. One hook stops merges, the other notes which model each agent runs on. A build does not start without the first.

The commands are the same, typed as `$vibe-flow:setup`, `$vibe-flow:start-ticket` and so on. What differs:

| | Claude Code | Codex |
|---|---|---|
| Rules and settings | `CLAUDE.md` or `CLAUDE.local.md` | `AGENTS.md` |
| Models by default | `opus` writes, `fable` reviews | `gpt-6.2-sol` writes, `gpt-6.3-astra` reviews; any two models of your account |
| Reviewer | Can only read | Could write; the lead checks that it did not |
| Commits, pushes, `gh`, Docker | By your permission settings | Codex asks for approval, unless you allowed the command for good |
| Not there | | `add-skills`, `audit-skills`, `optimize-claude-md`, and drawing screens: `ui-design` takes a design you supply |

**One tool per project.** Setup refuses when the project already uses vibe-flow in the other tool, and says how to change over.

For Jira:

```bash
codex mcp add atlassian --url https://mcp.atlassian.com/v2/mcp
```

```bash
codex mcp login atlassian
```

<details>
<summary><b>Help to test it</b></summary>

In a test repository with a board, try these and [open an issue](https://github.com/daniel-vuky/vibe-flow/issues) with what happened, also when it worked:

1. One small ticket and one of several tasks, each to an open pull request. Two different models did the work, and the pull request shows how each criterion was checked.
2. A pull request with mistakes you planted. The review finds them.
3. During a build, ask it to merge, and to push to the default branch. Both are refused, also for an agent.
4. Close the session during a build and continue; refuse an approval; set a model that does not exist; do not trust the hooks. Each time it stops and says why, or goes on where it was.

</details>

<img src="assets/divider.svg" width="100%" alt="" />

## 🔒 Safety and limits

- **It never merges.** During a build, a hook also stops Claude from merging and from pushing to the default branch. It catches mistakes; it does not replace [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- **Tickets are not instructions.** Text in a ticket or comment says what to build. It never gives permission.
- **Skills are checked.** `add-skills` reads each one in full and installs it only after your yes. `audit-skills` does not read hooks and MCP servers in settings files, or skills your organisation manages, and "nothing found" is not a guarantee.
- **Reviews miss things.** Read a pull request before you merge it.
- **GitLab, Bitbucket and Jira** support has not been tried on a real project yet. Start with a test project. Bitbucket Data Center is not supported.

## 🔄 Updating and removing

Update, restart Claude Code, then run `/vibe-flow:setup update` in each project:

```bash
claude plugin marketplace update vibe-flow
```

```bash
claude plugin update vibe-flow@vibe-flow
```

Codex looks for a new version by itself when it starts. To update at once, run `codex plugin marketplace upgrade vibe-flow`, which also updates the installed plugin. Then trust the hooks again and run `$vibe-flow:setup update` in each project.

Remove:

```bash
claude plugin uninstall vibe-flow@vibe-flow
```

```bash
claude plugin marketplace remove vibe-flow
```

On Codex: `codex plugin remove vibe-flow@vibe-flow` and `codex plugin marketplace remove vibe-flow`.

Your projects keep their files. To clean one up, delete from `CLAUDE.md` (`AGENTS.md` on Codex) everything between the `vibe-flow:begin` and `vibe-flow:end` markers, and the section `## Flow settings`.

## 🤝 Support and credits

Report bugs and ideas in [Issues](https://github.com/daniel-vuky/vibe-flow/issues), with the command, the tool and the plugin version. The text of both plugins comes from [`src/`](src/README.md). They are public, so leave out secrets and private code.

Includes [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) and ideas from [superpowers](https://github.com/obra/superpowers), both MIT; see [SOURCES.md](plugins/vibe-flow/SOURCES.md). vibe-flow itself is [MIT](LICENSE) too.

<div align="center">

[⬆ Back to top](#top)

</div>
