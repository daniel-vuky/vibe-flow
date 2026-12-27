# Simple or complex

A ticket is **complex** when it touches any of these:

- sign-in, permissions, secrets or another security boundary;
- a data migration or deletion;
- concurrency or background jobs;
- a public API, or a contract with another system;
- deployment or infrastructure;
- a choice that needs a new ADR;
- several areas of the code at once.

Otherwise it is **simple**. In doubt, it is complex. A simple ticket that turns out to touch one of these is complex from then on: tell the owner, and write the spec and plan for what is left.

| | Simple | Complex |
|---|---|---|
| Spec and plan | None | Written by `code_model`, reviewed by `review_model` |
| Code review | Once, on the whole branch | After each task or review group, then the whole branch |
| Security review | None | Once, after the whole branch, when the first point above applies: `security-review.md` |
