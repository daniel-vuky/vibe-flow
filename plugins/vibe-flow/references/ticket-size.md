# Simple or complex

A ticket is **complex** when it touches a **risky area**:

- sign-in, permissions, secrets or another security boundary;
- a data migration or deletion;
- concurrency or background jobs;
- a public API, or a contract with another system;
- deployment or infrastructure.

It is also complex when it needs a new ADR, or changes several areas of the code at once.

Otherwise it is **simple**. In doubt, it is complex. A simple ticket that turns out to be complex is complex from then on: write that in the run file and the final report, and have a plan written for what is left.

| | Simple | Complex |
|---|---|---|
| Plan | None | Written by `code_model`, by `planning.md` |
| Plan review | None | Once, before any code. Left out only when all of this holds: at most 3 tasks, none touches a risky area, and "Decided here" has only names, texts and tests |
| Task review | None | Only for a task whose finished diff touches a risky area and that makes something a later task uses, by the table "Between tasks". It comes before that later task |
| Branch review | Once | Once, always |
| Security review | None | Once, after the branch review, when the first risky area applies: `security-review.md` |
