# Review loop

Used by every `{{prefix}}` command that needs a review. `ticket-size.md` in this folder says which reviews a ticket gets.

1. **Prepare.** For code, note the last commit before the implementer starts. Afterwards write `git log --oneline <base>..<head>` and `git diff -U10 <base>..<head>` to one file in the run folder that `start-ticket` names, or in `docs/superpowers/reviews/` outside a run; Git ignores both. Never use `HEAD~1` as the base; it misses earlier commits. A document is reviewed where it is.
2. **Start a new `{{agent:reviewer}}`** for each review{{claude:, always by that full name, because a project may have a `reviewer` of its own,}}{{codex:, by `codex.md` in this folder,}} with `model` set to `review_model`. Give it the file, the requirements (the ticket or use case, and what the owner answered and was decided about behaviour, from the run file), for an ADR what the owner chose, the paths of the ADRs that apply (for a plan, the whole ADR folder too) and, for a security boundary, the file that `security-guide.md` in this folder names. For a branch, also give it the saved output of the full check, the saved reports of the implementers with their proof tables, and the list of what you decided alone, as claims to check. While the run uses the code graph, sync it first and also give the path of `code-graph.md` in this folder. Do not tell it what you think of the work.
<!-- only: claude -->
3. **Check the model** it reports. It is a full ID such as `claude-fable-5-2` and the setting is a family name such as `fable`, so compare the family. If it is another family or `unknown`, stop the run and tell the owner. The same goes when it is unavailable or out of quota.
<!-- only: codex -->
3. **Check the model** and that the reviewer changed nothing, both by `codex.md` in this folder. The model has to be exactly `review_model`. If it is another one or unknown, stop the run and tell the owner. The same goes when it is unavailable or out of quota.
<!-- end only -->
4. **Check each finding** against the code before acting. An unclear one goes back to the reviewer first, because findings may depend on each other.
   - Right, and Critical, High, Medium or an ADR violation: fix it before the next step, Critical and High first. A Medium finding on code may instead be listed in the pull request with a reason. You fix a plan or an ADR yourself. The implementer of a task fixes that task; after the review of the whole branch, one new `{{agent:implementer}}` gets all the findings together, those of the security review too.
   - Right, and Low: fix it together with the others. When there is nothing but Low findings, start no fix round: correct one on a plan or an ADR in its text; list one on code in the pull request.
   - About how the code should work, in the review of a plan: put it in the brief of its task, whatever its severity, and leave the plan as it is. It then counts as closed, and when nothing else blocks the plan, there is no second look.
   - Wrong: answer the reviewer with evidence. Only the reviewer closes a Critical or High finding or an ADR violation. For a lower one, when no second look follows, write the evidence in the run file instead.
   - Asks for something nobody needs: say so instead of building it.
   - Its fix would go against something the owner decided: ask the owner. Against an ADR: `{{command:add-adr}}` says when it may be corrected, and otherwise the owner is asked.
5. **Second look.** Send the same reviewer the fix as a new diff file, with the answers. It checks only that. Copy a document that Git does not track to the run folder before it is fixed, and make the diff with `diff -u`. If that reviewer is gone, a new one gets the work, the earlier report and the diff.

   | The review | Second look |
   |---|---|
   | Any, with the verdict `blocked` | Always, as soon as it is fixed |
   | An ADR, or a set of ADRs, that passed | When a fix changed what it decides or demands, not only its wording |
   | A plan or a task that passed | None |
   | The whole branch, once it passed | One last look, just before the push, when a line outside the tests changed since this reviewer last saw the branch: all those changes in one diff. Of a merge of the default branch, only the solved conflicts count: put the diff up to the merge, `git show --cc <merge>` and the diff after it in one file |

6. **Settle "Could not check".** Check each item yourself. A requirement that turns out not to be met is a High finding, and the review then counts as `blocked`.
7. **Stop** when nothing Critical or High and no ADR violation is open. There is one fix round and one second look. When that still leaves one, ask the owner, also in `auto`, with the finding, what was tried and your recommendation. A last look is about new code: when it is blocked, there is one more fix, the full check, and the same reviewer once more, and then the owner.

After each report, write in the run file, if there is one: what was reviewed, the model, the verdict, how many findings of each severity, and each finding that is still open.

## In parts

With more than 4 tasks, the review of the branch goes in parts of at most 4 tasks, so that a run that is cut off loses one part and not the whole review. A plan is always reviewed whole, because the question is whether its tasks fit together.

There is one diff file for each part. The first starts at the base of the branch, each next one where the last ended, and the last one ends at the head.

Say at the start how many parts there are, and send them one at a time to the same reviewer. Save each report in full, and name the file in the run file, before you send the next part. Fix nothing until the last part is reported. With the last part, say that it is the last, and ask for contradictions between the parts and a verdict for the whole.

If that reviewer is gone, a new one gets everything, with the findings so far, and reports only on the parts that are left and on contradictions.
