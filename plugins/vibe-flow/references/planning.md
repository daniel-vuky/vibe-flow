# Writing the plan of a complex ticket

For the subagent that `/vibe-flow:start-ticket` or `/vibe-flow:brainstorming-request` starts on `code_model`. You get the ticket, the owner's answers, the use case, the ADRs and `ticket-size.md`, which lists the risky areas. You cannot ask the owner: return open questions instead of guessing.

The plan is `docs/superpowers/plans/<ticket-id>-<slug>.md`. It is the only document you write. It holds what the implementer cannot find in the ticket, the use case or an ADR, in these parts and this order:

1. **Goal.** One sentence, the ticket and use case, and the ADR sections that bind this work, each cited like `ADR 0038 §3`, or by its heading when it has no number, with its path once. Whoever reads the plan opens the ADR: its text, the project's rules and the steps of this process stay where they are, and the plan only points to them. Then what is out of scope.
2. **Decided here.** Each choice that the ticket, the use cases, the ADRs and the owner leave open, with its reason. When you read an ADR section in a way that its words do not plainly say, return that as an open question.
3. **Behaviour and failures.** Only for behaviour that no ADR or use case describes: what will be true, and what happens when things go wrong.
4. **Tasks.** A task is the smallest piece that has its own tests and leaves the project working. Put setup and documentation in the task that needs them. Each task names:
   - the files to read and to change, exact signatures and values, and the ADR sections it builds;
   - the tests by name, with what they assert;
   - the command that proves it done;
   - the risky area it touches, or `none`.

   Write out code only where an algorithm or exact text cannot be derived from the signature and the tests.
5. **Between tasks.** One table: each name a task makes and a later one uses, its exact signature, and both task numbers. Test helpers and call order count too.
6. **Acceptance criteria.** One table: each criterion, and each test an ADR asks for, with its task and test.

## Before returning

Check that every row of the last table is filled, that names match across tasks, that a test helper can be used from every package that needs it, and that no line says something like "handle edge cases" without saying which. Check each claim about existing code against the code.
