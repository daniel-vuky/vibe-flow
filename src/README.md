# The source of the plugins

`plugins/` is generated. Change the text here, then run:

```bash
python3 tools/build.py
```

`python3 tools/build.py --check` writes nothing and fails when `plugins/` is not what the build writes.

| Folder | Holds |
|---|---|
| `core/` | What every tool gets |
| `core/skills/security-audit/` | An unchanged copy of another project; the build replaces nothing in it |
| `core/templates/block.md` | The current shared rules. They have to match the newest released block of each tool |
| `hosts/<tool>/files/` | What only this tool gets, copied as it is |
| `hosts/<tool>/host.json` | The words and settings of this tool |
| `version` | One version for all plugins |

## Words that differ

In the Markdown files of `core/`:

| Written | Becomes |
|---|---|
| `{{command:setup}}` | How the owner types that command. The build stops when the plugin does not have it |
| `{{skill:setup}}`, `{{agent:reviewer}}` | The name of a skill or agent |
| `{{rules_file}}`, `{{root}}` and other names under `values` in `host.json` | That value |
| `{{claude:text}}` | `text` for Claude, nothing for the others |

Whole lines that differ stand side by side:

```markdown
<!-- only: claude -->
...
<!-- only: codex -->
...
<!-- end only -->
```

Use as few of these as possible. When a skill is more than about a quarter `only` lines, move the difference to a reference file of that tool.

Frontmatter has only `name` and `description` here; the rest is in `host.json`.

A released block in `templates/blocks/` is never changed, because setup compares an owner's edits with it. To change the rules, change `core/templates/block.md` and add the result to each tool as the next number.
