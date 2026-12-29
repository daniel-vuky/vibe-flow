# The planning branch

Every planning step reads and commits on `docs/planning`, so that one pull request brings all of it to the default branch. Do this before reading any planning document.

1. **Is there one?** Look for `docs/planning` locally and on `origin`. If there is none, read from where you are; the branch is created from the up-to-date default branch when the first document is approved.
2. **Is it finished?** It is merged when it has no commits that the default branch lacks, or when its newest pull request is merged at the branch's last commit. A squash merge shows only the second way: "Find by branch" in the file of the code host, which `pull-request.md` in this folder names.
   - Finished: go to the up-to-date default branch, tell the owner, and offer to delete the old branch, locally and on `origin`: after a squash merge a new one of the same name could not be pushed over it. New planning work starts a new one.
   - Not finished: switch to it. The documents on the default branch may be older.
3. If uncommitted changes prevent a switch, stop and ask. Never stash.

**No repository, or no commit yet.** Say so when you ask for the first approval: a yes also runs `git init` where needed and makes a first commit on the default branch. That commit holds what `{{command:setup}}` wrote ({{rules_file}}, `.gitignore`{{claude:, `.claude/settings.json`}}) if it is not committed yet, with the message `chore: set up vibe-flow`; without such files it is empty, `chore: start repository`.

**Pull request.** Only when the owner says yes: push and open one pull request for all planning documents, by `pull-request.md` in this folder. If the remote is still empty, push the default branch first, or `docs/planning` would become the default. The owner merges; never you.
