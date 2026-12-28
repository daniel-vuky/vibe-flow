# vibe-flow

A [Claude Code](https://code.claude.com/docs) plugin that takes a project from an idea to pull requests, one approved step at a time.

- **You approve** every planning document and the ticket list. With `auto`, a new ADR that a ticket needs reaches you in its pull request instead.
- **One model builds** each ticket and **a different one reviews** it. Tickets that touch sign-in, permissions or secrets get a security review as well.
- **Only you merge.** Every pull request comes assigned and labelled.

```mermaid
flowchart LR
    A[Brief] --> B[Use cases] --> C[UI design] --> D[System design] --> E[Skills] --> F[Tickets] --> G[Pull requests]
```

## Install

You need:

- **Git and a GitHub repository.** Pull requests are opened there.
- **[GitHub CLI](https://cli.github.com)**, signed in with `gh auth login`.
- **Python 3.9 or newer**, as `python3`. A few small parts of the plugin are Python scripts: they edit `CLAUDE.md` only as you approved, block merging while a ticket is in progress, and look through skills for `audit-skills`. There are no packages to install, and your project can use any language.
- **[Node.js](https://nodejs.org)**, only for the security review of tickets and for full security audits.

Then, in Claude Code:

```text
/plugin marketplace add daniel-vuky/vibe-flow
```

```text
/plugin install vibe-flow@vibe-flow
```

### Connect your ticket board

You do this once, yourself. The plugin never signs in for you.

**GitHub Projects:**

```bash
gh auth refresh -s project
```

**Jira:** run this, then sign in with `/mcp` in Claude Code.

```bash
claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp
```

Jira support has not been tried on a real site yet, so start with a test project.

The board needs five states: Backlog, Ready, In progress, In review and Done. If yours have other names, set them in `tracker_statuses`.

## Use

**New project:** open an empty folder and describe the idea. Run the same command again to continue later.

```text
/vibe-flow:new-project a site where our team votes on lunch
```

**Existing project:** setup finds the documents you already have and asks where they are, so they are used instead of written again.

```text
/vibe-flow:setup
```

**Build the next ticket**, once the setup or planning pull request is merged:

```text
/vibe-flow:start-ticket
```

Name a ticket to choose it, and add `auto` to be asked less: `/vibe-flow:start-ticket UC-07 auto`. It then also decides new ADRs itself, after a review by `review_model`, and lists them in the pull request. It still asks before anything risky, and before going against or replacing an accepted ADR.

**Something small, without a ticket:** agree the requirements in the chat, then say yes to have it built, or stop there. Nothing is written on the tracker. `auto` works here too.

```text
/vibe-flow:brainstorming-request add a copy button to the invoice page
```

**Are my skills safe?** This reads the skills, commands and agents of the project, runs none of them, and sorts them: malicious, suspicious, could not be checked, powerful, nothing found. Without an argument it also reads your own in `~/.claude` and everything in your installed plugins. It does not read hooks and MCP servers in settings files. Later runs read only what changed.

```text
/vibe-flow:audit-skills project
```

**CLAUDE.md too long?** This moves detail to files that load only when needed and drops history. A second model checks that no rule was lost, and nothing is written before your yes.

```text
/vibe-flow:optimize-claude-md
```

## Commands

All start with `/vibe-flow:`.

| Command | Result |
|---|---|
| `setup` | Settings and shared rules in `CLAUDE.md` |
| `new-project` | Runs the next six in order |
| `project-brainstorming` | Product brief |
| `use-cases` | Numbered requirements with acceptance criteria |
| `ui-design` | Screens, made with Claude Design or taken from your files |
| `system-design` | Technical decisions (ADRs) |
| `add-skills` | Official Claude Code skills for your tech stack |
| `create-ticket` | Tickets for all use cases, or for one bug or feature |
| `start-ticket` | A reviewed pull request for a ticket |
| `brainstorming-request` | Requirements agreed in the chat, then a reviewed pull request, without a ticket |
| `add-adr` | One more technical decision |
| `audit-skills` | A report on installed skills, sorted by risk |
| `optimize-claude-md` | A smaller `CLAUDE.md` with the same rules |
| `security-audit` | A security review with Cloudflare's skill, whenever you ask for one |

## Settings

They are in `CLAUDE.md`, under `## Flow settings`. Edit them there or ask `setup`.

| Setting | Default | Meaning |
|---|---|---|
| `chat_language` | `Vietnamese` | Language of the chat. Code, documents and tickets are in English |
| `code_model` | `opus` | Writes plans and code: `opus`, `fable`, `sonnet` or `haiku` |
| `review_model` | `fable` | Reviews it. Choose a different one |
| `tracker` | `unset` | `github` or `jira` |
| `tracker_project` | `unset` | GitHub: `<owner>/<project number>`. Jira: `<site>/<KEY>`, such as `acme.atlassian.net/SHOP` |
| `tracker_statuses` | `Backlog, Ready, In progress, In review, Done` | Your names for the five states, in this order |
| `assignee` | `unset` | GitHub login for tickets and pull requests. While unset, pull requests go to the account `gh` is signed in with. Jira tickets go to the account you connected |
| `brief` | `docs/product/brief.md` | File or folder, or `none` if the project does without. The same goes for the next three |
| `use_cases` | `docs/use-cases` | |
| `ui_design` | `docs/ui-design` | |
| `adrs` | `docs/decisions` | Starts as the folder in `.adr-dir`, if you have one |

## Safety

The plugin never merges a pull request, and installs a skill only after your yes. Text in a ticket is never treated as permission. While a ticket or quick request is in progress, a hook also blocks merging and pushing to the default branch. This catches mistakes, but does not replace branch protection on GitHub.

## Update

```bash
claude plugin marketplace update vibe-flow
```

```bash
claude plugin update vibe-flow@vibe-flow
```

Restart Claude Code, then run `/vibe-flow:setup update` in each project.

## Credits

Includes [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) and ideas from [superpowers](https://github.com/obra/superpowers), both MIT. Details are in [SOURCES.md](plugins/vibe-flow/SOURCES.md).
