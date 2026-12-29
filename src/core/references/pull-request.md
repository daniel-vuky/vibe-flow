# Opening a pull request

For every pull request a `{{prefix}}` command opens: a ticket, a quick request, planning documents, an ADR or settings. **It has an assignee and at least one label**, both given when it is created, where the code host has them. When you ask the owner whether to open one, name both, and say if a label has to be created first. In `{{command:start-ticket}}` and `{{command:brainstorming-request}}`, which open their pull request without asking again, creating the kind label is part of that.

**The code host** is where `git remote get-url origin` points. Its file in this folder has the commands:

| `origin` | File |
|---|---|
| `github.com`, or a host `gh auth status` knows | `host-github.md` |
| `gitlab.com`, or a host `glab auth status --all` knows | `host-gitlab.md` |
| `bitbucket.org` | `host-bitbucket.md` |
| Another | Not supported yet: say so and stop |

When its check fails, stop and tell the owner what they have to do. On GitLab a pull request is called a merge request; use that word with the owner there.

**Assignee.** `assignee` from the flow settings. If it is `unset`, use the account that is signed in.

**Labels.** List those that exist and take all of these:

1. The kind of work, by the type at the start of the title (`docs: ...` for planning documents and ADRs, `chore: ...` for settings). Use the first name in the row that exists, or one that clearly means the same here, such as `type: bug`. If none does, create the first.

   | Type | Label |
   |---|---|
   | `feat` | `feature`, `enhancement` |
   | `fix` | `bug` |
   | `docs` | `documentation`, `docs` |
   | any other | `chore` |

2. The labels of each ticket it finishes, as far as this repository has them, but never one that is a state of `tracker_statuses`.
3. The area it touches, if there is a label for it.

**Create it** with "Open" in the host file, the text always from a file. Leave out a label whose name has a quote, a backtick or a `$`. If the host refuses the assignee, use the signed-in account instead; if it refuses a label, leave out that one only. Tell the owner about either.

**Check it** with "Look after opening". If one of the two stays empty, tell the owner.

Never merge it.
