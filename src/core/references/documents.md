# Where the planning documents are

`## Flow settings` in {{rules_file}}{{claude: (or CLAUDE.local.md)}} says where each planning document is. A path is from the repository's top folder and names a file or a folder. **Wherever a command names a default path below, use the path from the settings.**

| Setting | Holds | Default |
|---|---|---|
| `brief` | what the product is, for whom, and why | `docs/product/brief.md` |
| `use_cases` | the requirements | `docs/use-cases` |
| `ui_design` | the screens | `docs/ui-design` |
| `adrs` | the technical decisions | the folder `.adr-dir` names, else `docs/decisions` |

- **Setting missing:** use the default.
- **`none`:** the owner decided that the project does without it. It counts as approved: do not ask for it, do not create it, and go on without it, also where a command says to stop without that document. A command whose whole job is that document asks the owner first whether to change the setting.
- **Path does not exist** and is not the default: stop and ask where the document went. Never start a new one in its place.
- **The owner wants another path:** show the change with `python3 "{{root}}/scripts/claude_md_diff.py" --change <setting>=<path>`, and on a yes run `claude_md_apply.py` with the same options and `--plan <ID>`, and commit it.

## Is it approved?

Look for a status in the file, or for a folder in its README. It can be a `Status:` line, a line in the front matter, or a `## Status` heading with the value below it.

1. **There is one:** `Approved` or `Accepted` is approved; `Draft` or `Proposed` is not. Ask about any other value, once. In a folder of ADRs without a README, each ADR counts for itself: only accepted ones bind, a proposed one is an open decision, and rejected or superseded ones are history.
2. **There is none, and the document is committed and unchanged:** it was there before vibe-flow, and counts as approved.
3. **There is none, and it is not committed or has uncommitted changes:** it may be work that was cut off. Ask the owner, and offer to commit it on a yes, so the question does not come back.
4. **It does not exist, or the folder is empty:** not done yet.

What vibe-flow writes always has a status, and it is written first: in a new folder, the README with `Status: Draft` comes before any other file.

## Documents that were there before

- Keep their place, names, format, language and IDs. Do not copy, move, renumber or rewrite them to fit the templates here. Additions follow the format they already have.
- Say what is missing or contradicts something else, and ask. Change existing text only after a yes to that change.
- **One file instead of a folder:** additions go into that file, under its own headings. Do not make a README, a folder or a second file next to it. Only a new design file needs a place; ask where.
- **No status:** do not add one. Get approval for a change as usual, and leave the change uncommitted until the yes; the commit marks the approval.
- **Requirements without IDs:** propose `UC-NN` numbers, and recommend writing them into the file. If the owner says no, link each ticket to the file and heading, find existing tickets by that link instead of by number, and give a new requirement the next free number on the tracker.
