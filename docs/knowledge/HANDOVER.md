# Handover: what another team needs

For a team that takes this project over, joins it, or builds something like it. Read this first if you never met the people who made it.

## If you take over or join

**The first day**

1. [PROJECT_OVERVIEW.md](../overview/PROJECT_OVERVIEW.md), then [ARCHITECTURE.md](../ARCHITECTURE.md) sections 1 to 5, with the [glossary](../overview/GLOSSARY.md) open.
2. [DATA_FLOWS.md](../engineering/DATA_FLOWS.md): the journeys of a product and an order.
3. The [status page](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md) and [known issues](KNOWN_ISSUES_AND_TECHNICAL_DEBT.md).

**The first week**

4. Bring up the laptop stack and run both suites ([DEVELOPMENT_GUIDE.md](../engineering/DEVELOPMENT_GUIDE.md)).
5. Add a product as an Editor, pass it as a Reviewer. Do it on a phone.
6. Change one sentence on a page, with a test, and follow it to staging.
7. Read the ten lessons named at the top of [LESSONS_LEARNED.md](LESSONS_LEARNED.md).

**Before you touch production**

8. [OPERATIONS_GUIDE.md](../operations/OPERATIONS_GUIDE.md) and [BACKUP_AND_RECOVERY.md](../operations/BACKUP_AND_RECOVERY.md).
9. Do one rehearsal yourself.

**What you must get from the owner, because it is in no repository:** access to Dokploy and the servers; the addresses of the sites; the backup store and its key; accounts at the shops, payment and AI providers; the private project notes; who the staff are and what each may approve.

**Prerequisites:** Python and SQL; Frappe's records, hooks and rights; how ERPNext books stock and sales; Docker Compose; enough of WooCommerce or Medusa to read their answers. Nobody needs to know everything: the PIM can be learned without the shops.

## If you build something similar

| Question | Our answer | More |
|---|---|---|
| What should we learn first? | Settle who sells, who owns the goods and who receives the money. Then take one product through one order | W-01, W-02, L-22 |
| What can we take as it is? | The nineteen patterns, most of them universal | [REUSABLE_PATTERNS.md](REUSABLE_PATTERNS.md) |
| What should we avoid? | A stand-in instead of the real system; forms instead of a page for the job; one environment with two owners; a fix for a cause nobody has seen | L-11, L-31, L-40, L-01 |
| What standards should we adopt from the first day? | Every one in the list below | |
| Which tools held up? | Frappe and ERPNext, Docker Compose with Dokploy, GitHub Actions, Ruff, Node's own test runner | [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) |
| Which did not? | Tags by hand, a single changelog, a watcher that only sends email | L-03, L-42, L-08 |

**Adopt on the first day**

1. One owner for each fact, in a table.
2. Contracts in a repository, with an example and a version.
3. Tests for the rules that must never break, in files that need the owner's word to change.
4. Merge by rule; release by tag; one manifest.
5. New behaviour off by default.
6. A copy that was restored, not only made.
7. A decision log, a lesson log, and [rules that keep them true](DOCUMENTATION_MAINTENANCE.md).

## What is ours, and what is general

| Only true here | True anywhere |
|---|---|
| Companies, shops and who supplies whom | One seller for each order, decided before the code |
| Units of hardware: metres, rolls, boxes | Show the unit beside every number |
| Frappe's defaults ([list](AI_AGENT_GUIDE.md#frappe-and-erpnext-defaults-that-surprise)) | A framework's helpful defaults are your hidden requirements |
| Medusa and WooCommerce details | Ask the real system once before you build |
| One owner approves; agents do the rest | Say in writing what needs a person, and gather it in one list |

## How the work was done

Unusual, and part of the explanation of what you will find. One owner directed AI agents, many at once, each with its own thread and branch. Agents wrote the code, tests and documents; the owner decided. So there is no developer to telephone. Everything a developer would remember has to be in these pages, and if you find it is not, add it.

What that way of working taught us is under "Working together" in [LESSONS_LEARNED.md](LESSONS_LEARNED.md).
