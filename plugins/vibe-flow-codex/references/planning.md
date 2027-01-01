# Writing the plan of a ticket with several tasks

You, the lead, write it. It is what a tech lead hands to senior developers: what each one builds, and what they have agreed between them. How the code works inside, and its tests, are theirs to decide.

**Its purpose is that the tasks do not get in each other's way.** Something belongs in it when two tasks, or the person who splits the work, have to know it. It is information, as long as the work needs, and never trial code.

The plan is `docs/superpowers/plans/<ticket-id>-<slug>.md`, with these parts:

1. **Goal.** One sentence, the ticket and use case, and the ADR sections that bind this work, each by path and section, not copied. Then the approach, what must not change and what is out of scope.
2. **Decided here.** Each choice about the split or the contract that the ticket, the use cases, the ADRs and the owner leave open, with its reason. A choice about behaviour is settled in step 5 of `start-ticket`, by its table "When to ask", and stands in the run file. How to read an ADR whose words do not plainly say it is always a question for the owner.
3. **Tasks.** In order. Each one: its goal, the acceptance criteria it covers, the files it owns, where to start reading, the tasks it needs first, and the risky area it touches, or `none`.
4. **Between tasks.** One table of everything one task makes and another uses, with who makes it and who uses it:
   - an API, function, type, event or setting: its name, what goes in, what comes out, its errors, and whether it is sync or async;
   - what is stored, such as a table, a file or a key: its name and shape, and who writes, checks and clears it;
   - test helpers, and the packages that have to reach them;
   - tests that exist already and tie shared things together, such as one that compares two lists.
5. **Acceptance criteria.** One table: each criterion, and each check an ADR asks for, with its task.

Such a row in part 4: `reserveStock(items) -> reservationId`, error `OutOfStock`, sync, made by task 1, used by tasks 2 and 3.

**Not in a plan:** the body of a function, an algorithm, a list of expected outputs, the text of a test, or the result of a trial run. Do not write or run any part of the solution while you plan. What only running can show is shown by the real code and its tests. Reading the code, to see that a name or a caller exists, is part of planning. With a code graph, ask it who uses each thing in part 4 that exists already.

It is done when each row of both tables has one task that makes it, and every task can be built without asking what another one does.

**Keep it true.** When a task reports a name or a contract that differs, change the table before the next brief, by step 7 of `start-ticket`. Correct the lines that are wrong; never write the plan anew because of a finding about code.
