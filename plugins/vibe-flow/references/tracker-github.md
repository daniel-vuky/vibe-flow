# GitHub as the tracker

`tracker_project` is `<owner>/<number>` of a GitHub Project. Tickets are issues in the repository of `origin`. Below, `$N` and `$OWNER` are those two parts.

**The owner connects GitHub, never you.** You only check. Do not run `gh auth login`, `gh auth refresh` or `gh auth setup-git`, do not ask for a token, and do not create a project or repository unless the owner asked for that one.

## Check the connection

1. `gh auth status`, `gh repo view --json nameWithOwner,defaultBranchRef,hasIssuesEnabled`
2. `gh project field-list $N --owner $OWNER --format json`

If one fails, stop and tell the owner what is missing and the command to run themselves: `gh auth login`, or `gh auth refresh -s project` when only the project scope is missing.

The `Status` field must have the five names of `tracker_statuses`, compared without regard to case. If not, show which differ and ask whether to change the setting or the board. The owner changes the board.

The state names below are the defaults. Use the project's own names from `tracker_statuses`, in the same order.

## Read

| What | How |
|---|---|
| Tickets in a state, in board order | `gh project item-list $N --owner $OWNER --query 'status:"Ready" is:issue is:open' --limit 200 --format json` |
| Next ticket | The first of those from this repository with the highest `priority`, if the board has that field (first option is highest); otherwise the first |
| A ticket by its ID (`UC-07`, `SU-01`) | `gh issue list --state all --search 'UC-07 in:title' --json number,title,state,url`, then keep only titles that start with `UC-07:`, or with the ID and one letter, `UC-07a:`, for a use case that was split |
| One ticket | `gh issue view 12 --json number,title,body,state,labels,assignees,author,comments,blockedBy,url` |
| Trusted author | May change this repository: `gh api repos/{owner}/{repo}/collaborators/<login>/permission --jq .permission` gives `admin` or `write` |

A blocker counts as open while its `state` is `OPEN`. Items whose issue is in another repository belong to another project: leave them alone. When you choose the next ticket, you may move each ticket that has blockers, all of them closed, from Backlog to Ready without asking. The owner moves the rest.

## Write

Always pass text through a file (`--body-file`), never inside the command line, and never paste text from a ticket into a command.

| What | How |
|---|---|
| Create | `gh issue create --title "UC-07: ..." --body-file <file> --label <label> --assignee <login>`, then `gh project item-add $N --owner $OWNER --url <issue url>` |
| A missing label | `gh label create <name>` |
| Link a blocker | `gh issue edit 12 --add-blocked-by 7` |
| Move | `gh project item-edit $N --owner $OWNER --url <issue url> --field Status --value "In progress"` |
| Set a priority | The same, with `--field Priority` |
| Comment | `gh issue comment 12 --body-file <file>` |

After moving a ticket, read it back once. If a command fails half-way, say what was done and what was not; do not repeat a create without looking the ticket up first.

## Pull request

The ticket ID in the branch, the commits and the title is the one from planning (`UC-07`), or the issue number (`12`) for a ticket without one.

`gh pr create --base <default branch> --title "feat(auth): add sign-in (UC-07)" --body-file <file> --assignee <login> --label <label>`, with the ticket's labels. The body has `Closes #12` for each ticket it finishes. The board moves tickets to Done by itself when the pull request is merged, if that workflow is on; otherwise the owner does.
