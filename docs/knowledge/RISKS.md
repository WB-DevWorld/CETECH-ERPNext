# Risks and what we do about them

State on 30 December 2026. Chance and harm are our judgement, not measurements. What already went wrong is in [KNOWN_ISSUES_AND_TECHNICAL_DEBT.md](KNOWN_ISSUES_AND_TECHNICAL_DEBT.md). Security risks that are open go to the owner privately.

| No. | Risk | Chance | Harm | What lowers it today | What would lower it more |
|---|---|---|---|---|---|
| X-01 | One person approves everything and holds all access. If they are away, production waits | High | High | Written gates; a limit and a way back for each window (L-09) | A second person with the keys and a written mandate: [the page for it](../runbooks/SECOND_KEY_HOLDER.md). The owner fills in the paper copy |
| X-02 | The first busy day finds a limit nobody measured | Medium | High | Work goes through queues and is not lost; a [load test](../../sites/load_test/README.md) for the staff pages | The same test on staging, and the rest of R-09, before the next season |
| X-03 | Staff go around the PIM because it does not suit them | Medium | High | Simple pages; the old way still works | R-03, R-17: watch real people |
| X-04 | A shop or its team changes something we rely on | High | Medium | Contracts, the shop acceptance cases, the daily comparison | R-04; try each new version on staging |
| X-05 | An update of Frappe or ERPNext changes what our hooks rely on | Medium | High | Pinned by commit; both suites on the image; rehearsal; a [monthly list](../runbooks/MONTHLY_UPDATE.md) of newer versions | Do the update each month, and read the release notes for each hook in [HOOKS_AND_JOBS.md](../reference/HOOKS_AND_JOBS.md) |
| X-06 | A copy that cannot be restored is found on the day it is needed | Low | Very high | Copies of production were loaded several times in December | R-16, from the bucket itself: the [restore test](../runbooks/RESTORE_TEST.md) is ready and has not been run on it |
| X-07 | Finished work stays switched off and is forgotten, or is switched on unchecked | High | Medium | [SWITCHES.md](../reference/SWITCHES.md) lists them all | R-14: who, when, after which check |
| X-08 | Many agents change things faster than anyone understands them | Medium | High | Small slices, tests, one owner for each environment | Pauses to walk the whole; lessons collected every day |
| X-09 | Private facts enter a public repository | Medium | High | A check on each pull request; rules for writers | A person's eye on names and figures |
| X-10 | Documents drift from the code | High | Medium | Pages made from the code; links checked; the rules in [DOCUMENTATION_MAINTENANCE.md](DOCUMENTATION_MAINTENANCE.md) | Keep doing it |
| X-11 | Laws on tax and personal data differ by country as sales spread | Medium | High | Tax set-up as scripts; each connection names its personal data | Advice for each new country before selling there |
| X-12 | The only way in to a server is closed when a release needs it | Medium | High | One connection for a piece of work; the owner's own access | R-23: a second way, written and tried |
| X-13 | Something another team does on a shared server stops our staging, or ours stops theirs | Medium | Medium | Agreed commands and storage rules between the teams | A staging server of our own, or builds elsewhere |
| X-14 | All agents stop at once, because they share one account and its limits | High: it happened on 28 December | High on a launch day | The next steps stand in the runbooks and the project's notes | R-31: a second way, a part of the limit kept free, steps a person can take |

Look at this table at every third review, and when something on it happens.
