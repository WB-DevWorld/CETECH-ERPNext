# Keeping the documents true

A standing rule of this project, set by the owner on 24 December 2026: the knowledge base is kept up to date with every change, not rewritten now and then. This page says how. It holds for people and agents, in all three repositories.

## The one rule

**The pull request that changes something also changes the page that describes it.** A pull request that leaves a page wrong is not finished, whatever its checks say.

## Which change touches which page

| You changed | Update, in the same pull request |
|---|---|
| What staff see or do | The app's staff guide and changelog |
| A record type, a public function, a hook, a scheduled job or a switch | Nothing by hand: the [reference pages](../reference/DATA_MODEL.md) are made again at the release (below). Give each new record type a description and each switch a help text, because that is what the pages show |
| A function or hook the other app uses | Changelog, under "Public surface"; [contracts/README.md](../contracts/README.md) if the version moved |
| A rule of the business, a decision of the owner | A row in the [decision register](../business/DECISION_REGISTER.md), the same day |
| A company, a shop, who sells where, what a code means | [Companies and storefronts](../business/COMPANIES_AND_STOREFRONTS.md) |
| Who does a step of the work, or hands it to whom | [Workflows](../business/WORKFLOWS.md) |
| Something the owner asked for is built, tried, or found to be different | Its line in [Wanted and real](../business/WANTED_AND_REAL.md) |
| Who owns a fact, or a boundary | An ADR, and [ARCHITECTURE.md](../ARCHITECTURE.md) section 4 or 7 |
| A product rule | A D-number in the PIM's [DECISIONS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) |
| A connection with anything outside | Its row in [CONNECTIONS.md](../CONNECTIONS.md), before it is switched on |
| How a journey runs | [DATA_FLOWS.md](../engineering/DATA_FLOWS.md) |
| A version of Frappe, ERPNext, Python, Node, MariaDB, Redis or Ruff | [TECH_STACK.md](../engineering/TECH_STACK.md), both READMEs, [DEVELOPMENT_GUIDE.md](../engineering/DEVELOPMENT_GUIDE.md) section 2 |
| A workflow, a test level or the way to merge | [DEVELOPMENT_GUIDE.md](../engineering/DEVELOPMENT_GUIDE.md) |
| How the site is watched, updated or brought back | [OPERATIONS_GUIDE.md](../operations/OPERATIONS_GUIDE.md) or [BACKUP_AND_RECOVERY.md](../operations/BACKUP_AND_RECOVERY.md) |
| A known issue or a recommendation, now done | Move it to "Closed" or mark it done, with the evidence |
| Something went wrong, or worked better than expected | A lesson in [LESSONS_LEARNED.md](LESSONS_LEARNED.md) |
| You found out what ERPNext, Frappe or WooCommerce does by itself | A line in [ERPNEXT_AND_SHOP_FACTS.md](../engineering/ERPNEXT_AND_SHOP_FACTS.md) |
| A new document | One line in [PROJECT_KNOWLEDGE_INDEX.md](../../PROJECT_KNOWLEDGE_INDEX.md). The check fails without it |

If no row fits, write "No document describes this" in the pull request, and ask whether one should.

## One place for each fact

- Write a fact once, where its owner looks after it. Everywhere else, link to it.
- When two sources disagree about what **should** be: the owner's approved requirements and decisions, then the accepted ADRs, then ARCHITECTURE.md, then other pages. The code never wins this question: code that differs from a decision is a gap, and goes into [Wanted and real](../business/WANTED_AND_REAL.md).
- When they disagree about what **is**: the code and the live system, looked at now. Correct the page in the same hour. (Until 31 December 2026 this page put the code first for both questions. That is how a difference about SKUs stayed unseen.)
- Numbers that move (versions, counts, dates) carry their date, or are linked and not copied.
- Before you write a new page, search. Add to a page that exists if it still answers one question.
- An old page that is no longer true is moved to `docs/history/` with a line at the top that says so. It is not deleted.

## Labels

| Label | Means | Use it for |
|---|---|---|
| **VERIFIED** | Seen in the code, a run, a log or a live system, on the date given | Claims somebody will act on |
| **HISTORICAL** | True then. From a record, not checked again | The story of the project |
| **INFERRED** | Our reading of facts | Reasons and causes |
| **RECOMMENDED** | What we advise. Not done unless it says so | Next steps |
| **UNKNOWN** | Nobody has checked, or it cannot be known from here | Gaps. Better than silence |

A page need not label each sentence. It must label each claim that could be mistaken for a stronger one. "Built", "merged", "on staging", "on production" and "used by staff" are five different things; never write a later one than you saw.

## What may never be written

These repositories are public. Not in files, titles, comments or commit messages: keys, addresses, host names, private emails, names of staff, prices, costs, stock, sales figures, company, supplier and tax arrangements, other teams' server details, and security weaknesses that are still open. Those go to the owner or the project's private files. If a page needs them to make sense, say what kind of thing is kept privately, and nothing more.

## What the machine checks

| Check | When |
|---|---|
| No addresses, hosts, keys or private emails (`scripts/check_public_safe.py`, all three repositories) | Every pull request |
| Every link between files leads somewhere, headings included; every L, W, R, K and H number is defined once; every document is named in the index (`scripts/check_knowledge_links.py`) | Every pull request here, through `scripts/validate.py` |
| The reference pages match the code (`scripts/make_reference.py --check`) | By hand: at each release and each review |

A machine cannot see a sentence that is no longer true, a name, or a business figure. A person or agent reads each change once for those.

### Make the reference pages again

With the three repositories side by side, both apps on `main`, and Python 3.14:

```bash
python3.14 scripts/make_reference.py --pim ../cetech_pim --bridge ../cetech_commerce_bridge
```

Never edit those pages by hand. If one says something wrong, the code's own description is wrong: correct it there.

## The copy on the owner's computer

GitHub is the only place where anyone writes. The project's folder on the owner's desktop holds a read-only copy, so that the documents can be read there and without a connection.

| | |
|---|---|
| Folder | `Project record (copy from GitHub)`, inside the project's folder |
| Holds | The documents on `main` of the three repositories, and the newest status pages from the branches they are written on. The newest launch status also replaces the older one that `main` holds |
| Made by | [`scripts/local_copy/Copy-ProjectRecord.ps1`](../../scripts/local_copy/Copy-ProjectRecord.ps1), every 15 minutes while the owner is signed in to the computer, as the Windows task `CETECH project record copy` |
| How fresh | `LAST_COPY.txt` in that folder: time, commits and any trouble |
| Safe because | It uses no key, only reads from GitHub, writes only inside its own folder, and refuses a folder it did not make |
| Copy now | Task Scheduler, right-click the task, Run |
| Remove | Delete the task in Task Scheduler, then the folder. Nothing else depends on them |

The task runs a copy of the script that lies outside the folders it replaces. A change to the script on GitHub does not reach the computer by itself: somebody reads it and puts it there.

Work that exists only on a computer is not covered by this copy. It goes to GitHub, or to the project's private files if it may not be public (L-53).

## Who does it, and when

| When | Who | What |
|---|---|---|
| Every pull request | Its author | The table above |
| Every release | The release owner | Changelog, reference pages, both apps' status |
| When a piece of work ends | Whoever did it | The lesson, if there is one: [how](#a-new-lesson) |
| Every day | The review thread | Compares the owner's new messages with the [decision register](../business/DECISION_REGISTER.md) and adds what is missing. Collects what the finished work taught, in all three repositories; looks at [the other teams' pages](FROM_OTHER_TEAMS.md); tells them what matters. A row in [the table](README.md#keeping-it-current) when something was added |
| Every three days | The review thread | [The review](README.md#keeping-it-current): also issues closed, claims no longer true, reference pages, the lines of [Wanted and real](../business/WANTED_AND_REAL.md), and a row in the [audit status](../business/PROJECT_AUDIT_STATUS.md) |
| Every third review | The review thread | [RISKS.md](RISKS.md); one long page read against the code from top to bottom |
| Every 15 minutes | A task on the owner's desktop | [The copy](#the-copy-on-the-owners-computer) |
| Every quarter | An agent, and the owner for the decisions | [STANDARDS.md](../quality/STANDARDS.md), and whether pages are still needed |

If a review finds the same page wrong twice, the page is the problem: make it from the code, make it shorter, or move it to history.

## A new lesson

Set by the owner on 25 December 2026: knowledge goes in while the work is fresh, not at the end of a project, and important lessons are told to the other teams.

**When a piece of work ends, ask four questions:** What surprised us? What did we assume that was wrong? What would have saved an hour? Would another team fall into it too? They are not only about code: a misunderstood request, a decision, a way of working that helped, all count. If every answer is "nothing", write nothing.

1. **Say it in the pull request,** under a line that begins `Learned:`. One or two sentences: what happened, and what to do. This keeps ten people from editing one page at once (L-42). A lesson of your own subject may also go straight into the page.
2. **The daily review** gives it the next free L number in [LESSONS_LEARNED.md](LESSONS_LEARNED.md), tied to its task. Never renumber.
3. What happened, then why, then **Do**. Say what is not established.
4. **End it with something that acts:** a test, a check, a step in a runbook, or an R or K number with an owner. A sentence alone does not stop the next mistake (Tool Tracker L-080).
5. If it cost or saved a day, or touched customers or money, also the full form at the end of that page.
6. **If another team could fall into it, tell them** the same day, in one short note with a link, on [the shared page of all teams](https://github.com/WB-DevWorld/POII/issues/446). A lesson about safety, money or a shared server does not wait for the daily review.
