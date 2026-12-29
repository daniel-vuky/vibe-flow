# GitLab as the tracker

`tracker_project` is `<group>/<project>`, the project of `origin`. Tickets are its issues. This tracker needs GitLab as the code host too. Use `glab` as `host-gitlab.md` in this folder says; what it says about signing in holds here.

**States.** An issue is in the state whose label it has: the second, third and fourth name of `tracker_statuses` (Ready, In progress, In review) are labels. An open issue without one of them is in the first (Backlog), and a closed one in the last (Done). An issue board with a list for each of these labels shows the same.

## Check the connection

1. `glab auth status`, and `glab api projects/:id`: `path_with_namespace` is `tracker_project`, and `issues_enabled` is true.
2. The three labels exist, compared without regard to case. If one is missing, ask whether to create it or to change the setting.

If the first fails, stop and tell the owner what is missing.

## Read

| What | How |
|---|---|
| Tickets in a state, in order | `glab issue list --label 'Ready' --order relative_position --sort asc --per-page 100 --output json` |
| Tickets in Backlog | `glab issue list --not-label 'Ready' --not-label 'In progress' --not-label 'In review' --per-page 100 --output json` |
| Next ticket | The first of those |
| A ticket by its ID (`UC-07`, `SU-01`) | `glab issue list --all --search 'UC-07' --in title --output json`, then keep only titles that start with `UC-07:`, or with the ID and one letter, `UC-07a:`, for a use case that was split |
| One ticket | `glab api projects/:id/issues/12`, and `glab api --paginate projects/:id/issues/12/notes` for the comments. Leave out notes with `system: true` |
| Blockers | `glab api projects/:id/issues/12/links`: those with `link_type` `is_blocked_by`. Also a line `Blocked by: #7` in the description |
| Trusted author | May change this repository, by "Who may change the repository" in `host-gitlab.md` |

A blocker counts as open while its `state` is `opened`. When you choose the next ticket, you may move each ticket that has blockers, all of them closed, from Backlog to Ready without asking. The owner moves the rest.

## Write

Always pass text through a file, never inside the command line, and never paste text from a ticket into a command.

| What | How |
|---|---|
| Create | `glab issue create --title 'UC-07: ...' --description-file <file> --label '<label>' --assignee <username> --yes` |
| A missing label | `glab label create --name '<name>'` |
| Link a blocker | `glab api --method POST projects/:id/issues/12/links -F target_project_id=<id from projects/:id> -F target_issue_iid=7 -f link_type=is_blocked_by`. Some plans of GitLab refuse this: then add the line `Blocked by: #7` to the description |
| Move | `glab issue update 12 --label 'In progress' --unlabel 'Ready'`: add the label of the new state and remove that of the old one |
| Comment | `glab api --method POST projects/:id/issues/12/notes -F body=@<file>` |

After moving a ticket, read it back once. If a command fails half-way, say what was done and what was not; do not repeat a create without looking the ticket up first.

## Pull request

The ticket ID in the branch, the commits and the title is the one from planning (`UC-07`), or the issue number (`12`) for a ticket without one.

Open it by `pull-request.md` in this folder, with a title such as `feat(auth): add sign-in (UC-07)`. The body has `Closes #12` for each ticket it finishes: GitLab closes the issue when the merge request is merged into the default branch.
