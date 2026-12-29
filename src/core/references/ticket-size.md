# Size of a ticket

Two questions, answered apart. The number of tasks decides whether there is a plan. The risk decides how much is reviewed.

**How many tasks?** A task is a piece that one implementer can build with its own tests, and that leaves the project working. Most tickets are one task. Split when parts can be built apart, or when the whole is more than one agent can hold. A rule that changes the same functions everywhere is one task, however hard it is.

**Does it touch a risky area?** In doubt, it does.

- sign-in, permissions, secrets or another security boundary;
- a data migration or deletion;
- concurrency or background jobs;
- a public API, or a contract with another system;
- deployment or infrastructure;
- an area the project's own {{rules_file}} names as sensitive.

| | When |
|---|---|
| Plan | Several tasks: written by you, by `planning.md`. One task: none |
| Plan review | Several tasks: once, before any code |
| Task review | A task whose finished diff touches a risky area and that makes something a later task uses. It ends before that later task starts |
| Branch review | Always, once |
| Security review | The first risky area applies: `security-review.md`, at the same time as the branch review |

A ticket that turns out to be larger or riskier than it looked gets what the table says from then on. Write that in the run file and the final report.

Code that migrates or deletes data is reviewed before it runs on anything but test data.
