# Opening a pull request

For every pull request a `/vibe-flow` command opens: a ticket, a quick request, planning documents, an ADR or settings. **It has an assignee and at least one label**, both given when it is created. When you ask the owner whether to open one, name both, and say if a label has to be created first. In `/vibe-flow:start-ticket` and `/vibe-flow:brainstorming-request`, which open their pull request without asking again, creating the kind label is part of that.

**Assignee.** `assignee` from the flow settings. If it is `unset`, use `@me`, the account `gh` is signed in with.

**Labels.** Run `gh label list --limit 200 --json name,description` and take all of these:

1. The kind of work, by the type at the start of the title (`docs: ...` for planning documents and ADRs, `chore: ...` for settings). Use the first name in the row that exists, or one that clearly means the same here, such as `type: bug`. If none does, create the first: `gh label create '<name>'`.

   | Type | Label |
   |---|---|
   | `feat` | `feature`, `enhancement` |
   | `fix` | `bug` |
   | `docs` | `documentation`, `docs` |
   | any other | `chore` |

2. The labels of each ticket it finishes, as far as this repository has them.
3. The area it touches, if there is a label for it.

**Create it.** `gh pr create --base <default branch> --title <title> --body-file <file> --assignee <login> --label '<label>' --label '<label>'`. Leave out a label whose name has a quote, a backtick or a `$`. A label that does not exist makes the whole command fail. If GitHub refuses the assignee, use `@me` instead; if it refuses a label, leave out that one only. Tell the owner about either.

**Check it.** `gh pr view <url> --json assignees,labels`. If one of the two is empty, add it once with `gh pr edit <url> --add-assignee @me` or `--add-label '<label>'`. If it stays empty, tell the owner.

Never merge it.
