# How we stand against known standards

An honest look on 24 December 2026, by the agent that reviewed the repositories. **It is a self-assessment. CETECH holds no certificate and claims no compliance with any standard named here.** Nobody independent has checked it.

Our own standard, which decides day to day, is the PIM's [quality standard](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/STANDARD.md). This page says where the wider ones agree with it and where we fall short.

**Security.** Gaps in security that are still open are not written in a public repository. Rows about security say what is in place; what is missing has gone to the owner privately ([SECURITY.md](../../SECURITY.md)).

**States:** *In place*: seen in code, a test or a workflow. *In part*: some of it. *Not yet*: nothing found. *Not needed now*: with the reason.

## Engineering practice

| Standard | Why it applies | State | Evidence | Improve | Priority |
|---|---|---|---|---|---|
| ISO/IEC 25010:2023, product quality | Names what "good" means beyond "it works" | In part | See the table below | The rows marked Not yet | See below |
| ISO/IEC/IEEE 12207, life-cycle processes | A check that no stage is forgotten | In part | Decisions, reviews, releases, operation and knowledge are written down | One requirements table (R-05) | Medium |
| Semantic Versioning | Others must know what an update may break | In part | One version, one tag, made by machine. While the first number is 0 a middle number may break things, and the changelog says so | 1.0.0 once the public functions are stable | Low |
| Conventional Commits | Would let a machine write changelogs | Not needed now | Titles are sentences for the owner | Small change files instead (R-06) | Low |
| Twelve-Factor | Runs in containers on several machines | In part | One image for all services, settings outside the code, logs and queues apart. Frappe keeps site settings and files on a shared disk, against two of the factors | Accept: it is how Frappe works | None |
| SOLID, DRY, KISS | Two apps, many hands | In part | One-way dependencies held by tests; one shared page layer; one connection module for each kind of shop | Old copies under `dev/` (K-10) | Medium |
| Test practice | Money and stock | In place for rules, records and roles; not yet for load and people | 2,328 Python tests; JS tests; both suites on the image | R-01, R-03, R-09 | High |
| Continuous integration and delivery | Many changes each day | In place to staging. Production is a person's decision on purpose | Workflows in [DEVELOPMENT_GUIDE.md](../engineering/DEVELOPMENT_GUIDE.md) section 7 | R-08 | Medium |
| Infrastructure as code | Rebuild a server without guessing | In part | Images, Compose files and ERPNext set-up are code. Servers and Dokploy's own settings were made by hand | Write down how each server was made | Medium |
| GitHub practice | Public repositories | In part | Templates in both apps, checks, SECURITY and CONTRIBUTING files | A licence for this repository: the owner decides | Medium |

### ISO/IEC 25010:2023, characteristic by characteristic

| Characteristic | State | Evidence or gap |
|---|---|---|
| Functional suitability | In part | Suites pass; a whole order on the launch versions is not proven (R-01) |
| Performance efficiency | Staff pages measured under load on a development machine; orders and production not | K-02. Single pages measured (PIM audit EA-007). Targets: [SPEED.md](SPEED.md) |
| Compatibility | In place | Works beside ERPNext and nine other apps in one image, tested there |
| Interaction capability | In part | Pages walked as each role on a phone; no real staff yet (K-01) |
| Reliability | In part | Retries, repeats dropped, a person at the end of every failure; no failure drill yet |
| Security | See above | |
| Maintainability | In place | Tests, one-way dependencies, decisions written down |
| Flexibility | In place | A second kind of shop was added beside the first |
| Safety | Not needed now | No part controls anything that can hurt a person. Hazard facts about goods are product data (D49) |

## Security and data

| Standard | Why it applies | What is in place | Evidence |
|---|---|---|---|
| OWASP Top 10:2025 | Pages and doors on the internet | Rules on the server for every role; four-eyes approval; signed messages from shops, checked before anything is kept; limits on open doors; keys encrypted and never shown; upstream apps pinned by commit; every attempt logged; each action of the workflows pinned by commit | [INTERFACES.md](../reference/INTERFACES.md), role tests in both apps, `receiving/door.py` |
| OWASP ASVS 5.0 | A list to check against | Not used as a checklist yet. RECOMMENDED: level 1 for the open doors and the Store Connection, results kept privately. Priority: high, after the launch | |
| ISO/IEC 27001 | A way to manage security, for the company and not for code | Pieces only: least access for each key, one approver, a check on public files. It is not a goal today | [CONNECTIONS.md](../CONNECTIONS.md) |
| Secure development, DevSecOps | Faults are cheapest before merge | A public-safety check on every pull request in all three repositories; safety tests in gated files; no key in code | `scripts/check_public_safe.py` |
| Data protection (Ghana's Act 843; others by country) | Orders hold customers' details | Each connection says which personal data it carries; the buyer's internet address and browser are not kept; AI providers get product facts only; a System Manager erases one customer from the store app when the customer asks, and the same in every system is planned | [PERSONAL_DATA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PERSONAL_DATA.md). Whether the law is met is a lawyer's question, not answered here |

## Access for everyone

| Standard | State | Evidence | Improve | Priority |
|---|---|---|---|---|
| WCAG 2.2, level AA | In part, for our own simple pages | An automatic checker found nothing in the PIM's simple pages on phone and desktop (PIM audit EA-006). What it found around them is Frappe's own | A person with a screen reader; the remaining forms | High |

An automatic check finds only some of the problems. It is not proof.

## Look again

After each quarter, or when a new edition comes out. Put the date here, change the state only with evidence, and never write "complies".
