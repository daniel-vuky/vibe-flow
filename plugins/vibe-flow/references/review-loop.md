# Review loop

Used by every `/vibe-flow` command that needs a review.

1. **Prepare.** For code, note the last commit before the implementer starts. Afterwards write `git log --oneline <base>..<head>` and `git diff -U10 <base>..<head>` to one file in `docs/superpowers/runs/`, which Git ignores. Never use `HEAD~1` as the base; it misses earlier commits. A document is reviewed where it is.
2. **Start a new `vibe-flow:reviewer`**, always by that full name, because a project may have a `reviewer` of its own, with `model` set to `review_model`. Give it the file, the requirements, the ADRs that apply and, for a security boundary, the file that `security-guide.md` in this folder names. Do not tell it what you think of the work.
3. **Check the model** it reports. It is a full ID such as `claude-fable-5-2` and the setting is a family name such as `fable`, so compare the family. If it is another family or `unknown`, stop the run and tell the owner. The same goes when it is unavailable or out of quota.
4. **Check each finding** against the code before acting. An unclear one goes back to the reviewer first, because findings may depend on each other.
   - Right: the implementer of that task fixes it, Critical and High first. After the review of the whole branch, one new `vibe-flow:implementer` gets all the findings together.
   - Wrong: answer the reviewer with evidence. Only the reviewer closes a Critical or High finding.
   - Asks for something nobody needs: say so instead of building it.
   - Goes against an ADR or something the owner decided: ask the owner.
5. **Second look.** Send the same reviewer the fix as a new diff file, with the answers. It checks only that.
6. **Settle "Could not check".** Check each item yourself. A requirement that turns out not to be met is a High finding.
7. **Stop** when nothing Critical or High and no ADR violation is open. After three rounds that still leave one, ask the owner. Medium and Low findings are fixed, or listed in the pull request with a reason.

Start a new reviewer for each task that touches anything in `ticket-size.md`, and always for the final review of the branch.
