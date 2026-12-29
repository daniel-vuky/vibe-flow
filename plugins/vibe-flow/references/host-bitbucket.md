# Bitbucket as the code host

Bitbucket Cloud, with `origin` on `bitbucket.org`. Bitbucket Data Center is not supported: say so and stop. Its pull requests have no labels and no assignee, and it has no tickets that this plugin can use: the tracker is Jira.

Everything goes through its API with `curl`, which takes the sign-in from the owner's `~/.netrc`:

```bash
curl -sS --netrc --fail-with-body "https://api.bitbucket.org/2.0/repositories/<workspace>/<repository>/pullrequests/12"
```

**The owner connects it, never you.** Never read or print `~/.netrc`, never ask for a token, and never put one in a command. When a call answers 401 or 403, tell the owner to:

1. make an API token for Bitbucket in their Atlassian account, with the scopes `read:user:bitbucket`, `read:repository:bitbucket`, `read:pullrequest:bitbucket`, `write:pullrequest:bitbucket` and `read:pipeline:bitbucket`;
2. add one line to `~/.netrc` in their own editor, `machine api.bitbucket.org login <Atlassian email> password <token>`, and run `chmod 600 ~/.netrc`.

`<api>` below is `https://api.bitbucket.org/2.0/repositories/<workspace>/<repository>`. Write what you send as JSON to a file with a JSON library, never by pasting text into the command, and send it with `--json @<file>`. Lists come in pages: follow `next` to the end.

| What | How |
|---|---|
| Check | `GET https://api.bitbucket.org/2.0/user`, `GET <api>` (has `mainbranch.name`) |
| Labels here | None. The type at the start of the title says what kind of work it is |
| Open | `POST <api>/pullrequests` with `title`, `description`, `source.branch.name` and `destination.branch.name`. The address is `links.html.href` in the answer |
| Look after opening | Nothing to add. Leave `assignee` out and say so once in the report |
| Change the text | `PUT <api>/pullrequests/<number>` with `title`, `description` and the `reviewers` it has now |
| One pull request | `GET <api>/pullrequests/<number>` |
| All open ones | `GET <api>/pullrequests?state=OPEN&pagelen=50` |
| Find by branch | `curl -sS --netrc --fail-with-body -G <api>/pullrequests --data-urlencode 'q=source.branch.name="<branch>"' -d state=OPEN -d state=MERGED -d state=DECLINED`: `id`, `state`, `source.commit.hash` (short), `destination.branch.name` |
| Find by ticket | The same, with `q=title ~ "<ID>"` |
| Failed checks | `GET <api>/pullrequests/<number>/statuses`: `state` `FAILED`. For Bitbucket's own pipelines, take the newest of `GET <api>/pipelines?target.branch=<branch>&sort=-created_on`, then `GET <api>/pipelines/<uuid>/steps` and `GET <api>/pipelines/<uuid>/steps/<uuid>/log` (`-L`, the braces of a uuid as `%7B` and `%7D`). For another system, ask the owner for the log |

## Comments

- **Read.** `GET <api>/pullrequests/<number>/comments?pagelen=100`. Leave out `deleted` and `pending` ones. `parent` ties a reply to its thread, `inline` gives file and line, and a thread with `resolution` is done.
- **Who may change the repository:** `GET https://api.bitbucket.org/2.0/workspaces/<workspace>/permissions/repositories/<repository>` gives `admin` or `write` for each user. Only an administrator may read it. If it is refused, say that this could not be checked.
- **Reply in a thread:** `POST <api>/pullrequests/<number>/comments` with `content.raw` and `parent.id`.
- **Reply on the pull request:** the same without `parent`.
