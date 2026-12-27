# Writing the spec and plan of a complex ticket

For the subagent that `/vibe-flow:start-ticket` starts on `code_model`. You get the ticket, the owner's answers, the use case, the ADRs and `ticket-size.md`, which lists what makes a ticket complex. You cannot ask the owner: return open questions instead of guessing.

## Spec: `docs/superpowers/specs/<ticket-id>-<slug>.md`

What will be true when the ticket is done, in a page or two:

- the behaviour, including what happens when things go wrong;
- for each decision, where it comes from: a use case, an ADR, the owner, or you because the others are silent;
- the ADR clauses that bind this work, quoted with their number;
- what is out of scope.

## Plan: `docs/superpowers/plans/<ticket-id>-<slug>.md`

The decisions the implementer cannot make alone, and nothing more.

- **Tasks.** A task is the smallest piece that has its own tests and is worth its own review. Put setup and documentation in the task that needs them. Order tasks so each leaves the project working.
- **Each task** names the files to read and to change, exact signatures and values, the tests by name with what they assert, and the command that proves it done.
- **No code bodies**, unless an algorithm or exact text cannot be derived from the signature and the tests. A plan longer than its code has written the code.
- **Between tasks.** One table: each name a task produces and a later one uses, its exact signature, and both task numbers.
- **Review groups.** Up to four consecutive mechanical tasks (copy, documents, renames, plain data types) may share one review. A task that touches anything listed in `ticket-size.md` never shares.

## Before returning

Check that every acceptance criterion has a task and a test, that names match across tasks, and that no line says something like "handle edge cases" without saying which.
