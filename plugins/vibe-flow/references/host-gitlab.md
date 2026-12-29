# GitLab as the code host

GitLab.com or a GitLab of one's own. A merge request is what this plugin calls a pull request. Everything goes through the GitLab CLI, `glab`, which finds the project from `origin`. **The owner signs in, never you:** `glab auth login`, with `--hostname <host>` for a GitLab of their own. When a flag below does not exist, `glab` is too old: ask the owner to update it.

| What | How |
|---|---|
| Check | `glab auth status`, `glab api projects/:id` (has `default_branch` and `path_with_namespace`) |
| Labels here | `glab label list --per-page 100 --output json`, with `--page 2` and so on; a new one: `glab label create --name '<name>'` |
| Open | `glab mr create --source-branch <branch> --target-branch <default branch> --title <title> --description-file <file> --assignee <username> --label '<label>' --yes`. Use only labels from the list: GitLab makes a label it does not know. Without `assignee`, take `username` from `glab api user` |
| Look after opening | `glab mr view <number> --output json`: `assignees`, `labels`; add what is missing once with `glab mr update <number> --assignee <username> --label '<label>' --yes` |
| Change the text | `glab mr update <number> --description-file <file> --yes` |
| One merge request | `glab mr view <number> --output json`: `title`, `description`, `state`, `source_branch`, `sha`, `web_url` |
| All open ones | `glab mr list --per-page 100 --output json` |
| Find by branch | `glab mr list --all --source-branch <branch> --output json`: `iid`, `web_url`, `state`, `sha`, `target_branch` |
| Find by ticket | `glab mr list --all --search '<ID>' --output json` |
| Failed checks | `glab api projects/:id/merge_requests/<number>/pipelines`, the newest; then `glab api --paginate projects/:id/pipelines/<id>/jobs`, and `glab api projects/:id/jobs/<id>/trace` for the log |

Never use `--auto-merge`.

## Comments

- **Read.** `glab api --paginate projects/:id/merge_requests/<number>/discussions`. Leave out notes with `system: true`. A thread is done when its notes are `resolved`. `position` says which file and line.
- **Who may change the repository:** `glab api projects/:id/members/all/<user id of the author>`: `access_level` of 30 or more.
- **Reply in a thread:** `glab api --method POST projects/:id/merge_requests/<number>/discussions/<discussion id>/notes -F body=@<file>`.
- **Reply on the merge request:** `glab api --method POST projects/:id/merge_requests/<number>/notes -F body=@<file>`.
