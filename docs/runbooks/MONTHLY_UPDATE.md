# The monthly update of Frappe, ERPNext and the other apps

Small steps each month instead of a large one each year. Nothing updates itself: a robot writes a list, a person decides, and it goes the same road as every other change.

| When | Who | What |
|---|---|---|
| The 1st of the month | [`framework-updates.yml`](../../.github/workflows/framework-updates.yml) | Compares the pins with the newest releases of the same major version and keeps **one** issue, "Monthly look: newer versions of Frappe and its apps", with versions, commits and links. It changes no pin |
| Each week, five minutes | The release owner | Reads the security notices: [Frappe](https://github.com/frappe/frappe/security/advisories), [ERPNext](https://github.com/frappe/erpnext/security/advisories). One that touches us does not wait for the month. It is told to the owner **privately**, not in the issue |
| The first full week | An agent, for the release owner | Steps 1 to 6 below |
| After it ran on staging for some days | The owner | Step 7 |

The list by hand, at any time: `python3 scripts/framework_updates.py`, or start the workflow under Actions. GitHub stops scheduled workflows in a public repository after 60 days without a change to it: if there is no list on the 2nd, look there first.

## Steps

1. **Read.** For each app the compare link of the issue. Look for: a changed database field, a removed or renamed function that [HOOKS_AND_JOBS](../reference/HOOKS_AND_JOBS.md) says we rely on, and anything on stock, prices, payments or permissions. Write one line for each app into the issue: take it, or not yet and why.
2. **Choose the set.** Frappe and ERPNext together. CRM, Learning and Insights only in releases made for that Frappe; if one is not ready, take the newest Frappe it is made for. Telephony, Payments and `offsite_backups` have no releases: move them only for a reason, and look at which branch the pinned commit is on.
3. **Change the pins.** Version and commit together, in [`base/full/APPS`](../../base/full/APPS) (`offsite_backups`: in the manifest), on a branch `base/full-<month>`. The versions in both apps' CI and the pages that name them move with it ([Documentation maintenance](../knowledge/DOCUMENTATION_MAINTENANCE.md)).
4. **Build** the full base, and check it with `base/full/check.sh` ([its README](../../base/full/README.md)).
5. **Test.** The new base in `candidate.json`; the suite image; `integration.yml` green on that digest. Every fault gets its own issue. A test is not changed to fit the update without saying why.
6. **Rehearse** on a copy: `sites/rehearse_on_copy.sh`. Then staging: Error Log, a product from draft to approved, an order, the printed receipt. Every third month together with the [restore test](RESTORE_TEST.md); before a jump of many versions also the [load test](../../sites/load_test/README.md), old image against new.
7. **Production** by the owner's Deploy, as in the [Operations guide](../operations/OPERATIONS_GUIDE.md#updating). Never in the same window as a new version of our own apps. Never in a week of high sales.
8. **Close** the issue with what was taken, what was left and why.

**If a month is skipped,** say so in the issue, with the reason. Two months in a row is told to the owner.

**A new major version** (17) is not part of this. It is a project of its own, with its own decision.

State on 25 December 2026: script and tests are written and the list was made once by hand. The workflow has not run on GitHub yet, and no update has gone this road.
