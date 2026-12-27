# Which security guidance to read

Files are in `skills/security-audit/` of this plugin. Give a reviewer the absolute path of the one or two that match, no more.

| The work touches | File |
|---|---|
| Sign-in, sessions, cookies, HTTP, uploads, redirects | `WEB-PROTOCOL-AND-AUTH.md` |
| Browser code, HTML from data, browser storage | `CLIENT-SIDE.md` |
| Who may see or change which data, tenants, deletion, backups | `DATA-ISOLATION-AND-LIFECYCLE.md` |
| Cloud accounts, containers, secrets, deployment | `CLOUD-AND-DEPLOYMENT.md` |
| Dependencies, build, CI, releases | `SUPPLY-CHAIN-AND-RELEASE.md` |
| Models, prompts, agents, tools for a model | `AI-AND-LLM.md` |
| RPC, webhooks, queues, messages | `PROTOCOLS-RPC-AND-MESSAGING.md` |
| Limits, quotas, expensive requests | `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` |
| Desktop or mobile apps, local sockets | `DESKTOP-MOBILE-AND-LOCAL-IPC.md` |
| Native code, binary parsing | `MEMORY-SAFETY-AND-BINARY.md` |

Use them as a list of what to look for. The report keeps this plugin's own four sections. A ticket that touches a security boundary also gets the review in `security-review.md`. The full audit of that skill runs only when the owner asks for one.
