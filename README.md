<a name="top"></a>

<div align="center">

<img src="assets/header.svg" alt="vibe-flow: from an idea to reviewed pull requests" width="100%" />

<a href="plugins/vibe-flow/.claude-plugin/plugin.json"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fdaniel-vuky%2Fvibe-flow%2Fmain%2Fplugins%2Fvibe-flow%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&style=for-the-badge&color=7c3aed" alt="Version" /></a>
<a href="docs/claude-code.md"><img src="https://img.shields.io/badge/Claude_Code-plugin-db2777?style=for-the-badge" alt="Claude Code plugin" /></a>
<a href="docs/codex.md"><img src="https://img.shields.io/badge/Codex-plugin-2563eb?style=for-the-badge" alt="Codex plugin" /></a>
<a href="#-what-it-works-with"><img src="https://img.shields.io/badge/works_with-GitHub_·_GitLab_·_Bitbucket-0d9488?style=for-the-badge" alt="Works with GitHub, GitLab and Bitbucket" /></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-d97706?style=for-the-badge" alt="MIT licence" /></a>

**A plugin for Claude Code and Codex that takes a project from an idea to reviewed pull requests, one approved step at a time.**

**Guides:** [Claude Code](docs/claude-code.md) · [Codex](docs/codex.md)

</div>

<br />

<div align="center">
  <a href="#-from-an-idea-to-tickets"><img src="assets/card-plan.svg" width="32%" alt="Plan: turn an idea into requirements, screens and decisions" /></a>
  <a href="#-from-a-ticket-to-a-pull-request"><img src="assets/card-build.svg" width="32%" alt="Build: turn a ticket into a reviewed pull request" /></a>
  <a href="#-commands"><img src="assets/card-answer.svg" width="32%" alt="Answer: go through the comments and reply once you agree" /></a>
</div>

<br />

- 🧭 **You decide.** Planning documents and the ticket list need your approval, and only you merge.
- 👥 **Two models.** One writes the code; by default, a different one reviews it.
- 📚 **Everything is written down.** Requirements, designs and technical decisions (ADRs) live in your repository, so any session can continue.
- 🧩 **It fits existing projects.** Documents you already have are used where they are.

<img src="assets/divider.svg" width="100%" alt="" />

## 🚀 Get started

| Your tool | Guide | You type |
|---|---|---|
| **Claude Code** | **[Install and use it](docs/claude-code.md)** | `/vibe-flow:start-ticket` |
| **Codex** | **[Install and use it](docs/codex.md)** | `$vibe-flow:start-ticket` |

A project uses vibe-flow in one of the two, not in both.

<img src="assets/divider.svg" width="100%" alt="" />

## 🧭 From an idea to tickets

<img src="assets/flow-plan.svg" width="100%" alt="Brief → Use cases → UI design → System design → Skills → Tickets → Pull requests" />

One command walks you through all of it and stops after each step for your approval. In a project that already has such documents, it uses yours.

## 🎫 From a ticket to a pull request

<img src="assets/flow-ticket.svg" width="100%" alt="Understand → Settle → Plan → Build → Check → Review → Pull request; a wrong approach goes back from Build to Settle" />

| Role | Who | Does |
|---|---|---|
| 👑 **Owner** | You | Approve the direction and the technical decisions, and merge |
| 🧠 **Tech lead** | Your session | Splits the work and hands out the tasks |
| 🛠️ **Developer** | A new agent for each task | Writes the code and tests, and proves that the tests work |
| 🔍 **Reviewer** | An agent on another model | Reviews the decisions, the plan and the code |

Work on sign-in, permissions or secrets also gets a security review. The pull request lists how each requirement was checked, the result of every review, and what is still open.

## 🧰 Commands

| Command | From → to |
|---|---|
| 🚀 `new-project` | An idea → approved documents and tickets |
| 🎫 `start-ticket` | A ticket → a reviewed pull request |
| ✨ `brainstorming-request` | A small request in the chat → a reviewed pull request |
| 💬 `check-comments` | Comments on a pull request → fixes and replies, after your yes |

Each step also has a command of its own. The guides list them all.

## 🌐 What it works with

| Code host | Tickets |
|---|---|
| **GitHub** | GitHub Projects or Jira |
| **GitLab**, also your own | GitLab issues or Jira |
| **Bitbucket Cloud** | Jira |

GitLab, Bitbucket and Jira have not been tried on a real project yet. Start with a test project.

## 🔒 Safety

- **It never merges.** During a build, a hook also stops merges and pushes to the default branch. It catches mistakes; it does not replace [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).
- **Tickets are not instructions.** Text in a ticket or comment says what to build. It never gives permission.
- **Reviews miss things.** Read a pull request before you merge it.

<img src="assets/divider.svg" width="100%" alt="" />

## 🤝 Support and credits

Report bugs and ideas in [Issues](https://github.com/daniel-vuky/vibe-flow/issues), with the command, the tool and the plugin version. Issues are public, so leave out secrets and private code. To change the plugins, start with [`src/`](src/README.md).

Includes [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) and ideas from [superpowers](https://github.com/obra/superpowers), both MIT; see [SOURCES.md](plugins/vibe-flow/SOURCES.md). vibe-flow itself is [MIT](LICENSE) too.

<div align="center">

[⬆ Back to top](#top)

</div>
