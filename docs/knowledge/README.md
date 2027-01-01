# What this project learned

One place for the history of the CETECH commerce project, what it taught us, and what the next person or AI agent should do with that. This page covers the three CETECH repositories: this one, [cetech_pim](https://github.com/WB-DevWorld/cetech_pim) and [cetech_commerce_bridge](https://github.com/WB-DevWorld/cetech_commerce_bridge).

All documents of the project, not only these, are found from [PROJECT_KNOWLEDGE_INDEX.md](../../PROJECT_KNOWLEDGE_INDEX.md).

| Read this | When |
|---|---|
| [AI_AGENT_GUIDE.md](AI_AGENT_GUIDE.md) | First, if you are an AI agent about to work here |
| [HANDOVER.md](HANDOVER.md) | If you take over, join, or build something similar |
| [LESSONS_LEARNED.md](LESSONS_LEARNED.md) | Before a kind of work you have not done here: releases, integrations, product data, tests |
| [FROM_OTHER_TEAMS.md](FROM_OTHER_TEAMS.md) | Before work that touches another team, or that another team has done before us |
| [WHAT_WE_WOULD_DO_DIFFERENTLY.md](WHAT_WE_WOULD_DO_DIFFERENTLY.md) | When you start something similar, or plan the next stage |
| [RECOMMENDATIONS.md](RECOMMENDATIONS.md) | To choose what to improve next, in order |
| [KNOWN_ISSUES_AND_TECHNICAL_DEBT.md](KNOWN_ISSUES_AND_TECHNICAL_DEBT.md) | Before you rely on a part, or are surprised by one |
| [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) | To find why something is the way it is, and whether we would choose it again |
| [PROJECT_HISTORY.md](PROJECT_HISTORY.md) | To know what was done, when, and what came of it |
| [PROJECT_RETROSPECTIVE.md](PROJECT_RETROSPECTIVE.md) | For our own honest review, area by area |
| [REUSABLE_PATTERNS.md](REUSABLE_PATTERNS.md) | To take a solution along to another project |
| [RISKS.md](RISKS.md) | When you plan, or decide what to protect |
| [DOCUMENTATION_MAINTENANCE.md](DOCUMENTATION_MAINTENANCE.md) | Whenever you change anything |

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

**Added on 24 December 2026:** both apps' records, public functions, hooks, jobs and switches, read by script from the code; every document in the three repositories, compared with the code where it makes a claim about it; and the project's private folder on one of the owner's two computers, for the early history. Its early papers were read; its thousands of work files were listed, not read.

**Not reviewed, or only in part:**

- Conversations before 15 December. That period is known from the repositories, their history files and the private papers.
- The project folder on the owner's second computer. It could not be reached.
- The code line by line. The reference pages read all of its declarations, not its logic.
- Parts of the ten longest threads. Their results are covered through the pull requests they produced.
- Other teams' work (Medusa, Matlao, AccessLobby, the Delivery Engine and the new storefront platform), except where it met ours. They have their own records.
- Live servers. Nothing here comes from reading them for this review.

**Left out on purpose:** keys, server addresses, names of staff, prices, stock and sales figures, company and tax arrangements, and anything about security that is not finished. This repository is public.

## Keeping it current

Lessons are collected every day, and a wider review runs every three days ([who and when](DOCUMENTATION_MAINTENANCE.md#who-does-it-and-when)). Both add only what is new. For whoever does it:

1. Start from the last row of the table below. Read what changed since: commits, merged and closed pull requests, new decisions and ADRs, changelogs, finished threads.
2. Add new tasks to PROJECT_HISTORY.md, new lessons to LESSONS_LEARNED.md with the next free number, and new debt to KNOWN_ISSUES_AND_TECHNICAL_DEBT.md.
3. Correct what is no longer true. A closed issue moves to "Closed since the last review" with its evidence. A recommendation that was carried out is marked done; it is not deleted.
4. Never renumber. Other pages and repositories point to L, W, R and K numbers.
5. Run `python3 scripts/check_public_safe.py` and `python3 scripts/check_knowledge_links.py`, then read the change once for names and business figures. No script can see those.
6. If nothing worth keeping happened, add a row that says so and change nothing else.

| Reviewed up to | CETECH-ERPNext | cetech_pim | cetech_commerce_bridge | What was added |
|---|---|---|---|---|
| 23 Dec 2026, 23:50 UTC | `c383400` | `08f35ee` | `c31926f` | First version, from the start of the project |
| 24 Dec 2026, 10:30 UTC | `81019c2` | `a5854dd` | `fc30571` | The complete knowledge base: index, overview, engineering, operations, quality, reference pages, handover, patterns, risks and maintenance rules. History H-25 to H-28, lessons L-54 to L-57, ten lessons in full. K-04 closed |
| 25 Dec 2026, 22:30 UTC | `bccfc03` | `6fd311e` | `ba03a81` | History H-30 to H-37, lessons L-58 to L-78, [what the other teams teach us](FROM_OTHER_TEAMS.md), daily collecting, reference pages made again. Read: commits, changelogs, decisions, the work records of these two days and the other teams' lessons pages. Not read: the code of each change |
| 26 Dec 2026, 20:15 UTC | `79f2f7b` | `1511fa2` | `1563d63` | Daily collection: lessons L-79 to L-93, history H-38 to H-41, K-25 corrected, K-33 to K-35, R-25 to R-27, twelve rows from the other teams. Not a full review |
| 26 Dec 2026, 21:05 UTC | `32252a1` | `1511fa2` | `1563d63` | Lesson L-94 only, on the owner's word: what is told directly is private until its giver says otherwise |
| 27 Dec 2026, 19:50 UTC | `74282dc` | `a2659c3` | `f763f65` | Daily collection: lessons L-95 to L-115, history H-42 to H-44, the page [ERPNEXT_AND_SHOP_FACTS.md](../engineering/ERPNEXT_AND_SHOP_FACTS.md), K-33 corrected, K-36 and K-37, R-28 and R-29, thirteen rows from the other teams. Not a full review |
| 30 Dec 2026, 19:30 UTC | `eaa7794` | `56c01e9` | `0f83f80` | Full review: lessons L-116 to L-133, history H-45 and H-46, K-25 and K-36 corrected, K-38 and K-39, R-30 and R-31, R-11 done, X-14, fifteen rows from the other teams, reference pages made again from both `main` branches. The runs of 28 and 29 December did not happen (H-46). Not done: one long page from top to bottom against the code |
| 31 Dec 2026, 20:00 UTC | `22674f2` | `4823f98` | `c0af03c` | Daily collection: lessons L-137 to L-150, history H-48, sixteen facts, BD-72 widened, BD-66, G-01, G-16, G-17 and G-20 brought up to date, K-41, one row from the other teams. Read: every pull request's text of the day. Not read: the code of each change. Not a full review |
| 1 Jan 2027, 20:00 UTC | `f1dce82` | `511e42d` | `6c8dadf` | Daily collection: lessons L-151 to L-166, history H-49, K-42 and K-43, K-41 corrected, BD-74, the released versions in the lines of G-01, G-16, G-17, G-20 and G-21, two rows from the other teams. Read: every pull request's text since the last row. Not read: the code of each change. Not a full review |
