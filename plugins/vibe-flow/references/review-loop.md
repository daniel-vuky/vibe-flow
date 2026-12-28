# Review loop

Used by every `/vibe-flow` command that needs a review. `ticket-size.md` in this folder says which reviews a ticket gets.

1. **Prepare.** For code, note the last commit before the implementer starts. Afterwards write `git log --oneline <base>..<head>` and `git diff -U10 <base>..<head>` to one file in `docs/superpowers/runs/`, which Git ignores. Never use `HEAD~1` as the base; it misses earlier commits. A document is reviewed where it is.
2. **Start a new `vibe-flow:reviewer`** for each review, always by that full name, because a project may have a `reviewer` of its own, with `model` set to `review_model`. Give it the file, the requirements, the paths of the ADRs that apply (for a plan, the whole ADR folder too) and, for a security boundary, the file that `security-guide.md` in this folder names. Do not tell it what you think of the work.
3. **Check the model** it reports. It is a full ID such as `claude-fable-5-2` and the setting is a family name such as `fable`, so compare the family. If it is another family or `unknown`, stop the run and tell the owner. The same goes when it is unavailable or out of quota.
4. **Check each finding** against the code before acting. An unclear one goes back to the reviewer first, because findings may depend on each other.
   - Right, and Critical, High, Medium or an ADR violation: fix it before the next step, Critical and High first. A Medium finding on code may instead be listed in the pull request with a reason. The implementer of the task or plan fixes it; after the review of the whole branch, one new `vibe-flow:implementer` gets all the findings together.
   - Right, and Low: fix it together with the others. When there is nothing but Low findings, start no fix round: put one on a plan in the brief of its task, or of every task when it belongs to none; list one on code in the pull request; correct one on an ADR in its text.
   - Wrong: answer the reviewer with evidence. Only the reviewer closes a Critical or High finding or an ADR violation. For a lower one, when no second look follows, write the evidence in the run file instead.
   - Asks for something nobody needs: say so instead of building it.
   - Its fix would go against an ADR or something the owner decided: ask the owner.
5. **Second look.** Send the same reviewer the fix as a new diff file, with the answers. It checks only that. Copy a document that Git does not track to `docs/superpowers/runs/` before it is fixed, and make the diff with `diff -u`. If that reviewer is gone, a new one gets the work, the earlier report and the diff.

   | The review | Second look |
   |---|---|
   | Any, with the verdict `blocked` | Always, as soon as it is fixed |
   | An ADR, or a set of ADRs, that passed | When its text changed after the review |
   | A plan or a task that passed | None |
   | The whole branch, once it passed | One last look, just before the pull request, when a line outside the tests changed since this reviewer last saw the branch: all those changes in one diff. Of a merge of the default branch, only the solved conflicts count: put the diff up to the merge, `git show --cc <merge>` and the diff after it in one file |

6. **Settle "Could not check".** Check each item yourself. A requirement that turns out not to be met is a High finding, and the review then counts as `blocked`.
7. **Stop** when nothing Critical or High and no ADR violation is open. When three second looks still leave one, ask the owner.

After each report, write in the run file, if there is one: what was reviewed, the model, the verdict, how many findings of each severity, and each finding that is still open.

## In parts

With more than 4 tasks, the review of the plan and the review of the branch go in parts of at most 4 tasks, so that a run that is cut off loses one part and not the whole review.

- **Plan:** the first part also has everything that is not a task.
- **Branch:** one diff file for each part. The first starts at the base of the branch, each next one where the last ended, and the last one ends at the head.

Say at the start how many parts there are, and send them one at a time to the same reviewer. Write each report in the run file, with its findings in full, before you send the next part. Fix nothing until the last part is reported. With the last part, say that it is the last, and ask for contradictions between the parts and a verdict for the whole.

If that reviewer is gone, a new one gets everything, with the findings so far, and reports only on the parts that are left and on contradictions.
