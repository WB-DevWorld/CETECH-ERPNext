# What this project learned

One place for the history of the CETECH commerce project, what it taught us, and what the next person or AI agent should do with that. It covers the three CETECH repositories: this one, [cetech_pim](https://github.com/WB-DevWorld/cetech_pim) and [cetech_commerce_bridge](https://github.com/WB-DevWorld/cetech_commerce_bridge).

| Read this | When |
|---|---|
| [AI_AGENT_GUIDE.md](AI_AGENT_GUIDE.md) | First, if you are an AI agent about to work here |
| [LESSONS_LEARNED.md](LESSONS_LEARNED.md) | Before a kind of work you have not done here: releases, integrations, product data, tests |
| [WHAT_WE_WOULD_DO_DIFFERENTLY.md](WHAT_WE_WOULD_DO_DIFFERENTLY.md) | When you start something similar, or plan the next stage |
| [RECOMMENDATIONS.md](RECOMMENDATIONS.md) | To choose what to improve next, in order |
| [KNOWN_ISSUES_AND_TECHNICAL_DEBT.md](KNOWN_ISSUES_AND_TECHNICAL_DEBT.md) | Before you rely on a part, or are surprised by one |
| [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) | To find why something is the way it is, and whether we would choose it again |
| [PROJECT_HISTORY.md](PROJECT_HISTORY.md) | To know what was done, when, and what came of it |
| [PROJECT_RETROSPECTIVE.md](PROJECT_RETROSPECTIVE.md) | For our own honest review, area by area |

These pages explain and point. The rules themselves stay where they were: [AGENTS.md](../../AGENTS.md), [ARCHITECTURE.md](../ARCHITECTURE.md), the [ADRs](../adr/), the [PIM's decisions](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md), the [Bridge's jobs](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/JOBS.md) and [engineering notes](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/ENGINEERING_NOTES.md). If a page here disagrees with one of those, that one wins and this one needs correcting.

## How sure each statement is

- **Fact**: seen in a commit, a pull request, a file or a work record. Facts carry a link where a public one exists.
- **Conclusion**: our reading of why it happened. Marked "why" or "we think".
- **Recommendation**: what we advise. Marked "do" or listed in RECOMMENDATIONS.md.

"Built", "merged", "on staging", "on production" and "used by staff" are five different things here. We never write a later one than we saw.

## What was reviewed, and what was not

**Reviewed on 23 December 2026:**

- the commit history, tags, changelogs and all merged pull requests of the three repositories, by title and date; not every pull request's code;
- the archived `cetech-platform` repository, through [what we kept from it](../runbooks/FROM_CETECH_PLATFORM.md) and its commit list;
- the architecture documents, ADRs, decisions, quality audits and history files;
- the project's 36 work threads from 15 to 23 December, and its main chat.

**Not reviewed, or only in part:**

- Conversations before 15 December. That period is known only from the repositories and their history files.
- Parts of the ten longest threads. Their results are covered through the pull requests they produced.
- Other teams' work (Medusa, Matlao, AccessLobby, the Delivery Engine and the new storefront platform), except where it met ours. They have their own records.
- Live servers. Nothing here comes from reading them for this review.

**Left out on purpose:** keys, server addresses, names of staff, prices, stock and sales figures, company and tax arrangements, and anything about security that is not finished. This repository is public.

## Keeping it current

A review runs every three days and adds only what is new. For whoever does it:

1. Start from the last row of the table below. Read what changed since: commits, merged and closed pull requests, new decisions and ADRs, changelogs, finished threads.
2. Add new tasks to PROJECT_HISTORY.md, new lessons to LESSONS_LEARNED.md with the next free number, and new debt to KNOWN_ISSUES_AND_TECHNICAL_DEBT.md.
3. Correct what is no longer true. A closed issue moves to "Closed since the last review" with its evidence. A recommendation that was carried out is marked done; it is not deleted.
4. Never renumber. Other pages and repositories point to L, W, R and K numbers.
5. Run `python3 scripts/check_public_safe.py` and `python3 scripts/check_knowledge_links.py`, then read the change once for names and business figures. No script can see those.
6. If nothing worth keeping happened, add a row that says so and change nothing else.

| Reviewed up to | CETECH-ERPNext | cetech_pim | cetech_commerce_bridge | What was added |
|---|---|---|---|---|
| 23 Dec 2026, 23:50 UTC | `c383400` | `08f35ee` | `c31926f` | First version, from the start of the project |
