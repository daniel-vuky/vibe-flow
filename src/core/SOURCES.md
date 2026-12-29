# Sources

What this plugin took from other projects, so it can be updated or audited.

## security-audit (cloudflare/security-audit-skill, commit ff8913ca900023b4b50b7d0db54fb9c321d7d29f, MIT, copied on 2026-12-27)

`skills/security-audit/` is an unchanged copy of the same folder upstream, without its own test files (`*.test.*`) and with the repository's `LICENSE` added. To update, copy the folder again at a newer commit, read the changes, and change the commit here.

`references/security-review.md` runs its `diff-review/build-packet.cjs` and `diff-review/gate.cjs`. After an update, check their options, exit codes, messages and the fields of the meta file against that file.

## superpowers (obra/superpowers 7.0.2, commit 22f0b463e7a5, MIT, read on 2026-12-27)

Ideas rewritten and shortened for this flow. The plugin does not need superpowers to be installed. Licence: [licenses/superpowers.md](licenses/superpowers.md).

| Superpowers skill | Where the idea went |
|---|---|
| brainstorming | `skills/project-brainstorming/SKILL.md` |
| test-driven-development | `agents/implementer.md`, "Test first" |
| systematic-debugging | `agents/implementer.md`, "When something breaks" |
| verification-before-completion | `agents/implementer.md`, "Before you say it is done" |
| writing-plans | `references/planning.md` |
| subagent-driven-development | `agents/implementer.md`, `agents/reviewer.md`, `references/review-loop.md` |
| receiving-code-review | `references/review-loop.md`, step 4 |

To pick up improvements, compare the release notes since 7.0.2 with these files by hand.
