# GitHub as the code host

Everything goes through the GitHub CLI, `gh`. **The owner signs in, never you:** `gh auth login`.

| What | How |
|---|---|
| Check | `gh auth status`, `gh repo view --json nameWithOwner,defaultBranchRef` |
| Labels here | `gh label list --limit 200 --json name,description`; a new one: `gh label create '<name>'` |
| Open | `gh pr create --base <default branch> --title <title> --body-file <file> --assignee <login, or @me> --label '<label>' --label '<label>'`. A label that does not exist makes the whole command fail |
| Look after opening | `gh pr view <url> --json assignees,labels`; add what is missing once with `gh pr edit <url> --add-assignee @me` or `--add-label '<label>'` |
| Change the text | `gh pr edit <url> --body-file <file>` |
| One pull request | `gh pr view <number> --json number,title,body,state,headRefName,headRefOid,url` |
| All open ones | `gh pr list --limit 100 --json number,title,headRefName,url` |
| Find by branch | `gh pr list --head <branch> --state all --json number,url,state,headRefOid,baseRefName` |
| Find by ticket | `gh pr list --state all --search '<ID>' --json title,body,state,baseRefName,url` |
| Failed checks | `gh pr checks <url> --json name,bucket,link`, and the log: `gh run view <run> --log-failed` |

## Comments

- **Read.** `gh pr view <url> --json comments,reviews` has those on the pull request itself. Those on a line are in threads:

  ```bash
  gh api graphql --paginate -F owner='{owner}' -F repo='{repo}' -F number=<number> -f query='query($owner:String!,$repo:String!,$number:Int!,$endCursor:String){repository(owner:$owner,name:$repo){pullRequest(number:$number){reviewThreads(first:50,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{isResolved isOutdated path line comments(first:50){nodes{databaseId author{login} createdAt url body}}}}}}}'
  ```

- **Who may change the repository:** `gh api repos/{owner}/{repo}/collaborators/<login>/permission --jq .permission` gives `admin` or `write`.
- **Reply in a thread:** `gh api --method POST repos/{owner}/{repo}/pulls/<number>/comments/<databaseId of its first comment>/replies -F body=@<file>`.
- **Reply on the pull request:** `gh pr comment <url> --body-file <file>`.
