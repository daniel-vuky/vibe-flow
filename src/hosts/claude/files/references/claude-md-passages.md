# What belongs in CLAUDE.md

Used by `/vibe-flow:optimize-claude-md`, by the agent that decides and by the one that reviews.

`CLAUDE.md` is loaded in every session and by almost every agent, whatever the work is. A long one costs tokens each time, and its rules are followed less well. The goal is under 200 lines, but **no rule may be lost, weakened or widened to get there**. A passage that is hard to judge stays.

## One decision for each passage

Take the first that fits:

1. **`drop`**, only with a place that shows it:
   - `duplicate`: the same rule, as strict, stays elsewhere: in this file, or in a document that this file tells Claude to read for that work. A rule stated in a stricter or more exact way is not a duplicate.
   - `derivable`: a short look at the code or configuration gives the same answer, such as a list of folders or the content of a config file. A reason, a warning or a "do not" is never derivable.
   - `outdated`: the code or a newer ADR shows that it is no longer true. When only the text says one thing and the code another, it may be the code that is wrong: keep it, and report it.
   - `history`: who built what and when, in which ticket, what was tried. It is in Git and in the ADRs.
2. **`move`**: it matters only for work on certain files or for one procedure. It goes word for word to
   - `.claude/rules/<area>.md` with `paths`, when it is about working on certain files. Claude Code loads it once it opens a file that matches. It does **not** load when Claude only plans, runs a command, or changes a file through the shell;
   - `docs/<name>.md` with `when`, for a procedure, a reference or a long list of commands.
3. **`shorten`**: a rule wrapped in history, reasons that an ADR already holds, or examples that say the same twice. Every rule, condition, exception, number, name, path and command that somebody needs stays. Name the ADR instead of repeating it.
4. **`keep`**.

**Always in `CLAUDE.md`:** what the project is, in a few lines; what has the highest authority; anything about safety, secrets, money, production, data loss, permissions, Git and approvals; how to talk to the owner; how reviews are done; a rule that differs from the shared block between the vibe-flow markers; the few commands that every task needs; and a rule that holds when no file is open yet.

A long passage that mixes these is shortened and not dropped. When a part of it is worth keeping for one area, `shorten` with `to` puts the short text there.

A line that introduces others ("Before a release:") goes where they go. A passage that says "above", "below" or "the same as there" loses its meaning when its neighbour goes to another file: move them together, or use `shorten` with `why: wording` to name the file. The same goes for a passage that got its meaning from its heading or from a line you drop.

Areas follow the folders people work in. Five to ten files are easier to use than thirty. Do not make one for a single line.

## The decisions file

```json
{
  "files": [
    {"file": ".claude/rules/billing.md", "about": "billing and invoices", "paths": ["internal/billing/**", "web/src/invoices/**"]},
    {"file": "docs/releasing.md", "about": "how to make a release", "when": "read it before you make or undo a release"}
  ],
  "passages": [
    {"p": "P1-P8", "do": "keep"},
    {"p": "P9", "do": "move", "to": ".claude/rules/billing.md"},
    {"p": "P10", "do": "shorten", "why": "history", "see": "docs/decisions/0013-layout.md", "text": "- Money is stored in cents (ADR 0013)."},
    {"p": "P11", "do": "shorten", "to": "docs/releasing.md", "why": "wording", "text": "- ..."},
    {"p": "P12", "do": "drop", "why": "duplicate", "see": "P4"}
  ]
}
```

- Every passage has one decision. A range (`P1-P8`) is for `keep`, `move` and `drop`.
- `why`: `duplicate`, `derivable`, `outdated`, `history`, or `wording` (shorten only).
- `see`: a passage that stays (`P4`), a file (`path` or `path:line`), or `git:<commit>`; several with `;`. Open it and check it first. `wording` needs none.
- `to` is only for `move` and `shorten`.
- `text` has no heading. A list item stays a list item.
- A passage that imports a file with `@` stays as it is. Say in the report what it loads, and how large that is.
- A file that exists gets the text added; leave out `paths` then.
- Headings, links and the list of the new files are done by the script.

## Reviewing

The review file shows every shortened and dropped passage in full, with the passage that stands in for it, then the moved ones, those that no longer follow the line that introduced them, and the headings that go. What was kept or moved is copied by a script, so its words are not in question; where it went is. These are findings:

- **High:** a rule, condition, exception, limit or warning that is gone, weaker, wider or changed; something from "Always in `CLAUDE.md`" that moved out; a drop whose place does not say the same, or that Claude would not read for that work.
- **Medium:** a rule that will not be loaded when it is needed, because its paths leave out files it is about, or its `when` does not name the moment; a command, name or number that somebody needs and that is now nowhere; a pointer that leads nowhere now, also in another file, such as a README that sends people to a section of `CLAUDE.md` (search for the name).
- **Low:** text that could still go. Never a reason to block.

Open the file that `see` names for every drop; a passage it names is shown there. Compare "before" and "after" sentence by sentence.
