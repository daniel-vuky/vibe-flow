<a name="top"></a>

<div align="center">

<img src="assets/header.svg" alt="vibe-flow: from an idea to reviewed pull requests" width="100%" />

<a href="plugins/vibe-flow/.claude-plugin/plugin.json"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fdaniel-vuky%2Fvibe-flow%2Fmain%2Fplugins%2Fvibe-flow%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&style=for-the-badge&color=7c3aed" alt="Version" /></a>
<a href="https://code.claude.com/docs/en/plugins"><img src="https://img.shields.io/badge/Claude_Code-plugin-db2777?style=for-the-badge" alt="Claude Code plugin" /></a>
<a href="#-where-it-works"><img src="https://img.shields.io/badge/works_with-GitHub_·_GitLab_·_Bitbucket-0d9488?style=for-the-badge" alt="Works with GitHub, GitLab and Bitbucket" /></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-d97706?style=for-the-badge" alt="MIT licence" /></a>

**A [Claude Code](https://code.claude.com/docs) plugin that takes a project from an idea to reviewed pull requests, one approved step at a time.**

[Quick start](#-quick-start) · [How a ticket is built](#-how-a-ticket-is-built) · [Commands](#-commands) · [Where it works](#-where-it-works) · [Configuration](#%EF%B8%8F-configuration) · [Safety](#-safety)

</div>

<br />

<div align="center">
  <a href="#a-new-project"><img src="assets/card-plan.svg" width="32%" alt="Plan: turn an idea into requirements, screens and decisions" /></a>
  <a href="#-how-a-ticket-is-built"><img src="assets/card-build.svg" width="32%" alt="Build: turn a ticket into a reviewed pull request" /></a>
  <a href="#answer-the-comments"><img src="assets/card-answer.svg" width="32%" alt="Answer: go through the comments and reply once you agree" /></a>
</div>

<br />

| | What you get |
|:-:|---|
| 🧭 | **You decide.** Every planning document the plugin writes and the ticket list need your approval, and only you merge. |
| 👥 | **Two models.** One writes the code; by default, a different one reviews it. Work on sign-in, permissions or secrets also gets a security review. |
| 📚 | **Everything is written down.** Requirements, designs and technical decisions (ADRs) live in your repository, so any session can continue where the last one stopped. |
| 🧩 | **It fits existing projects.** Documents you already have are used where they are. |

<img src="assets/divider.svg" width="100%" alt="" />

## ⚡ Quick start

**1. Install it** in Claude Code, then restart Claude Code:

```text
/plugin marketplace add daniel-vuky/vibe-flow
```

```text
/plugin install vibe-flow@vibe-flow
```

**2. Connect your code host and your board** once, as [Where it works](#-where-it-works) shows.

**3. Pick where you start:**

### A new project

Open an empty folder and describe the idea:

```text
/vibe-flow:new-project a site where our team votes on lunch
```

<img src="assets/flow-plan.svg" width="100%" alt="Brief → Use cases → UI design → System design → Skills → Tickets → Pull requests" />

It goes through the planning steps in order and stops after each one for your approval. Run the same command without the idea to continue later.

### An existing project

```text
/vibe-flow:setup
```

Setup looks for a brief, use cases, screens and technical decisions, and asks whether to use what it found. It also names rules of your own that describe the ticket process differently, since yours win.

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

### Answer the comments

When somebody has commented on the pull request, or one of its checks has failed:

```text
/vibe-flow:check-comments 12
```

It checks each comment against the code and shows you what it found, the change it would make and the exact reply. Nothing is changed or posted before your yes.

> [!NOTE]
> The chat is in Vietnamese by default. Setup asks for the language only when it creates `CLAUDE.md`. If your project already has that file, tell setup which language you want, or change `chat_language` later.

<img src="assets/divider.svg" width="100%" alt="" />

## 🎫 How a ticket is built

<img src="assets/flow-ticket.svg" width="100%" alt="Understand → Settle → Plan → Build → Check → Review → Pull request; a wrong approach goes back from Build to Settle" />

It works like a small team:

| | Role | Who | Does |
|:-:|---|---|---|
| 👑 | **Owner** | You | Approve the direction and the technical decisions, and merge |
| 🧠 | **Tech lead** | Your Claude Code session | Splits the work, says what the tasks share and when they are done |
| 🛠️ | **Developer** | An agent on `code_model` for each task | Decides the code inside, writes the tests, and breaks the code once to prove that they work |
| 🔍 | **Reviewer** | An agent on `review_model` | Reviews the decisions, the plan and the finished code |

- **A technical decision** is reviewed and accepted before any code is built on it.
- **A plan** is written only when a ticket has several tasks. It says how they fit together, such as names, inputs and outputs, and holds no code.
- **When an approach turns out wrong**, what failed is written down and another one is tried. After two, you are asked.
- **The pull request** lists how each requirement was checked, the result of every review, and what is still open. The run ends when it is open.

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

<img src="assets/divider.svg" width="100%" alt="" />

## 🧰 Commands

All start with `/vibe-flow:`.

| | Command | Result |
|:-:|---|---|
| | **Plan** | |
| ⚙️ | `setup` | Settings and shared rules in `CLAUDE.md` |
| 🚀 | `new-project` | Runs setup if needed, then the commands from `project-brainstorming` to `create-ticket` in order |
| 💡 | `project-brainstorming` | Product brief |
| 📋 | `use-cases` | Numbered requirements with acceptance criteria |
| 🎨 | `ui-design` | Screens, taken from your files or made with Claude Design, which publishes them, private to you until you share them |
| 🏗️ | `system-design` | Technical decisions, recorded as [ADRs](https://adr.github.io) |
| 📦 | `add-skills` | Official Claude Code skills for your tech stack |
| 🎟️ | `create-ticket` | Tickets for all use cases, or for one bug or feature |
| 🧾 | `add-adr` | One more technical decision |
| | **Build** | |
| 🎫 | `start-ticket` | A reviewed pull request for a ticket |
| ✨ | `brainstorming-request` | Requirements agreed in the chat, then a reviewed pull request, without a ticket |
| 💬 | `check-comments` | Comments and failed checks of a pull request analysed, then fixed and answered after your yes |
| | **Maintain** | |
| 🛡️ | `audit-skills` | A report on installed skills, sorted by risk |
| ✂️ | `optimize-claude-md` | A smaller `CLAUDE.md` with the same rules |
| 🔐 | `security-audit` | A security review of your code with Cloudflare's skill. A full audit of a large project can start dozens of agents |

<details>
<summary><b>More about <code>audit-skills</code> and <code>optimize-claude-md</code></b></summary>

**`audit-skills`** reads skills, commands, agents and installed plugins, and runs nothing from them. It disables one, or takes lines out, only after your yes. Each one ends up as malicious, suspicious, could not be checked, powerful but as described, or nothing found. Start with `/vibe-flow:audit-skills project`; without an argument it also covers `~/.claude` and your plugins, and asks first when there is a lot to read. Later runs read only what changed.

**`optimize-claude-md`** moves detail into files in `.claude/rules/` and `docs/` that load only when needed, and drops history and repetition. The reviewing model checks that no rule was lost, and your files change only after your yes. Add `check` to only see what could be gained.

</details>

<img src="assets/divider.svg" width="100%" alt="" />

## 🌐 Where it works

Your project can use any language. The code host is found from your `origin` remote.

| Code host | Tickets | You need | Sign in once, yourself |
|---|---|---|---|
| **GitHub** | GitHub Projects or Jira | [GitHub CLI](https://cli.github.com) | `gh auth login`, and for a board `gh auth refresh -s project` |
| **GitLab**, also your own | GitLab issues or Jira | [GitLab CLI](https://gitlab.com/gitlab-org/cli) | `glab auth login` |
| **Bitbucket Cloud** | Jira | `curl` 7.82 or newer | An API token in `~/.netrc`; the plugin names the scopes and never reads the file |

For **Jira**, add the Atlassian server, then sign in with `/mcp` in Claude Code:

```bash
claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp
```

The plugin never signs in for you, and it does not create a board. A board needs five states: Backlog, Ready, In progress, In review and Done. On GitHub they are the options of the `Status` field. On GitLab, Ready, In progress and In review are labels; an open issue without one is in Backlog, and a closed one is Done. If yours have other names, set them in [`tracker_statuses`](#%EF%B8%8F-configuration). Setup asks where the board is.

**Also needed:**

| What | Why |
|---|---|
| [Claude Code](https://code.claude.com/docs) | With access to the two models you choose; `opus` and `fable` by default |
| Python 3.9 or newer, as `python3` | Runs the plugin's own scripts. No packages to install |
| [GitHub CLI](https://cli.github.com), signed in | For `add-skills`, also with another code host: official skills are published on GitHub |
| Docker and `make` | The [shared rules](#shared-rules) have Claude run your project's build and test tools in Docker through `make`. To work another way, say so in your own part of `CLAUDE.md` |
| [Node.js](https://nodejs.org) | Only for the security review of a ticket and for `security-audit` |

<img src="assets/divider.svg" width="100%" alt="" />

## ⚙️ Configuration

Settings are in `CLAUDE.md`, under `## Flow settings`. Edit them there, or ask `/vibe-flow:setup` to.

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | Language of the chat. Code, documents and tickets are in English |
| `code_model` | `opus` | Writes the code and its tests: `opus`, `fable`, `sonnet` or `haiku` |
| `review_model` | `fable` | Reviews decisions, plans and code. Choose a different one |
| `tracker` | `unset` | `github`, `gitlab` or `jira` |
| `tracker_project` | `unset` | GitHub: `<owner>/<project number>`. GitLab: `<group>/<project>`. Jira: `<site>/<KEY>`, such as `acme.atlassian.net/SHOP`. In a public repository, that address becomes public |
| `tracker_statuses` | `Backlog, Ready, In progress, In review, Done` | Your names for the five states, in this order |
| `assignee` | `unset` | Login on the code host for tickets and pull requests. While unset, pull requests go to the account that is signed in. Bitbucket pull requests have no assignee. Jira tickets go to the account you connected |
| `brief` | `docs/product/brief.md` | Product brief |
| `use_cases` | `docs/use-cases` | Use cases |
| `ui_design` | `docs/ui-design` | Screens |
| `adrs` | `docs/decisions` | Technical decisions. Starts as the folder in `.adr-dir`, if you have one |

The last four are a file or folder in the repository, or `none` if the project does without.

## 📁 What changes in your project

| Where | What |
|---|---|
| `CLAUDE.md` | The settings, and a block of shared rules between `vibe-flow` markers. Your own text changes only after your yes, and wins where the two differ |
| `docs/` | The planning documents, at the paths in your settings |
| `.claude/skills/` | Skills you approved with `add-skills` |
| `.gitignore` | `docs/superpowers/`, the working files of a run |
| `.claude/settings.json` | Only if you choose to turn off the `Co-Authored-By` and "Generated with" lines Claude Code adds |

To leave `CLAUDE.md` alone in a shared repository, let setup write to `CLAUDE.local.md` instead.

### Git, the code host and the board

- **Commits:** when you approve a planning document, it is also committed. In a folder without a repository, your first yes also runs `git init`.
- **Branches:** planning goes on `docs/planning`, and a ticket or quick request on a branch of its own. Tickets you name together share one. Other changes go on a `chore/` or `docs/` branch. A branch is pushed when its pull request is opened.
- **Board:** a ticket moves to In progress and In review as it is built, and gets a comment if the work has to stop. Other tickets move from Backlog to Ready once everything that blocked them is done, and in Jira from In review to Done once their pull request is merged.
- **Labels:** a label such as `feature` is created if the repository has none that fits the pull request. Bitbucket has no labels.

### Shared rules

They hold for every Claude Code session in the project, not only for the commands of this plugin. Among them:

- Code, documents, commits and tickets are in English.
- Build and test tools run in Docker through `make`, and nothing is installed on your machine without asking.
- Outside `start-ticket` and `brainstorming-request`, Claude commits and pushes only when you ask or approve it. It answers comments on a pull request only with text you approved.
- Commits follow the conventional format and have no `Co-Authored-By` line.

Read [all of them](plugins/vibe-flow/templates/blocks) before you run setup: the file with the highest number is the current one.

<img src="assets/divider.svg" width="100%" alt="" />

## 🔒 Safety

- **It never merges.** While a ticket or quick request is in progress, a hook also stops Claude from merging and from pushing to the default branch. The hook catches mistakes; it does not replace [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- **Tickets are not instructions.** Text in a ticket or comment says what to build. It never gives permission.
- **Skills are checked.** `add-skills` offers only skills it has read in full, and installs one only after your yes.
- **Changes to `CLAUDE.md` are shown first.** For the shared rules, setup may name only their version; ask to see the text.

## 🚧 Known limits

- **GitLab, Bitbucket and Jira** support is written from their documentation and has not been tried on a real project yet. Start with a test project. Bitbucket Data Center is not supported.
- `audit-skills` does not read hooks and MCP servers in settings files, or skills your organisation manages, and "nothing found" is not a guarantee.
- A review by a second model finds many faults, not all. Read a pull request before you merge it.

## 🔄 Updating and removing

Update the plugin, restart Claude Code, then run `/vibe-flow:setup update` in each project to get the newest shared rules. It also names your own rules that describe the ticket process differently, since those win. That change is committed too, so there may be a pull request to merge.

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

Everything in your projects stays. To clean up a project, delete from `CLAUDE.md` the text from the `vibe-flow:begin` marker to the `vibe-flow:end` marker, and the section `## Flow settings`. Then remove what you no longer want from [the files above](#-what-changes-in-your-project).

## 🤝 Support

Report a bug or suggest an improvement in [Issues](https://github.com/daniel-vuky/vibe-flow/issues). For a bug, name the command, the plugin version and what happened. This repository is public, so leave out secrets and private code.

## 🙏 Credits

Includes [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) and ideas from [superpowers](https://github.com/obra/superpowers), both MIT. Details are in [SOURCES.md](plugins/vibe-flow/SOURCES.md).

## 📄 Licence

[MIT](LICENSE). The parts taken from other projects keep their own licences, named in [SOURCES.md](plugins/vibe-flow/SOURCES.md).

<div align="center">

[⬆ Back to top](#top)

</div>
