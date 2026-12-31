# The business, and how to answer a question about it

Read this page before you answer a question, plan work or change code. It exists because on 31 December 2026 a question about product codes was answered for one web shop only, although the owner's rule had been given before and holds for every company and every shop. He then ordered a full audit and a record that stays alive, so that nobody has to recover the project again.

## Three records, always compared

| Record | Answers | Where |
|---|---|---|
| **Business truth** | What the companies, shops, people and processes are meant to do | [Companies and storefronts](COMPANIES_AND_STOREFRONTS.md), [the nine workflows](WORKFLOWS.md) |
| **Decision history** | What was decided, when, why, and whether it still holds | [The decision register](DECISION_REGISTER.md); details in the [ADRs](../adr/README.md) and the PIM's [DECISIONS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) |
| **Technical truth** | What the code, the settings and the data really do | [Architecture](../ARCHITECTURE.md), the [pages made from the code](../reference/DATA_MODEL.md), the code itself |

[Wanted and real](WANTED_AND_REAL.md) sets the three side by side, line by line, with the gaps in order of urgency.

## When they disagree

The newest code never replaces what the business wanted. In this order:

1. A requirement or decision the owner has approved
2. Current documents
3. What the code does, when it was looked at
4. Older discussions
5. Proposals nobody has decided (ADR 0016 to 0044 are such)
6. New ideas of our own

If the code differs from a decision, that is a gap: write it into [Wanted and real](WANTED_AND_REAL.md), and repair the code or ask the owner. Do not rewrite the decision to fit the code. If two of the owner's decisions differ, the later one wins, and the register says which one it replaced.

## Before you answer or build: five questions

1. **Which companies and which shops does this touch?** Answer for all of them, at the till and online, on every kind of shop. If the answer holds for one shop only, say so.
2. **What has the owner already decided about it?** Look in the register, then in the ADRs and D numbers. Ask only what is not there.
3. **What does the code really do?** Look, and name the version you looked at.
4. **How far is it?** Decided, designed, built, merged, released, on staging, switched on, tried there, on production, used by staff. These are ten different things. Never name a later one than you saw.
5. **Who has to know?** Another team, another repository, the owner.

## How it stays alive

- The pull request that changes a rule, a shop, a company, a workflow or the state of a gap also changes the page here. [The rules](../knowledge/DOCUMENTATION_MAINTENANCE.md).
- A new decision of the owner gets a row in the register the same day, with its date.
- Each day a scheduled run compares the owner's new messages with the register and adds what is missing. Every third day it reviews the whole.
- [Audit status](PROJECT_AUDIT_STATUS.md) says what has been looked at, against which version, and what nobody has looked at.

## What is not here

These pages are public. Prices, costs, stock, shares between companies, tax numbers and arrangements, accounts, names of people, addresses and open security matters are in the project's private files, under `project-knowledge/`. The owner's own words are kept there too, with date and message, as the proof behind each row.
