# Recommendations

In order of value for the effort. "Who" says who can take the step. Nothing here changes the launch plan; the launch thread decides what happens before it.

## Now

| No. | Do | Why | Who | State |
|---|---|---|---|---|
| R-01 | Take one product from a photo to a paid, delivered and refunded order on staging, and repeat it after each release that touches orders | W-01. No whole order has gone through on the launch versions | Launch thread, with the owner for the payment | Open |
| R-13 | Start `integration.yml` from `auto-merge.yml` after a new image, as "Suite image" and "Staging deploy" already are; until then, start it by hand for the launch image | K-04 | An agent; the launch thread decides when | **Done** 24 Dec, seen working (K-04) |
| R-02 | Keep a small set of questions to the real staging shops as a script, with their answers as test data | L-11, W-08 | An agent | Open |
| R-11 | One list each morning of what only the owner can do: what, why, how long, by when | W-17 | Coordinator | **Done** 27 Dec: one private list for the owner, kept by a thread of its own |
| R-04 | Put every format shared with another team in `docs/contracts/`, with an example, a version and an owner | L-12, W-09 | Whoever changes it | Begun: Delivery HQ |

## In the first two weeks after the launch

| No. | Do | Why | Who | State |
|---|---|---|---|---|
| R-03 | Watch three members of staff do five tasks without help, then fix what stopped them. Put the walk scripts in CI and fail a page that grows | L-30, K-01 | The owner names the staff; an agent prepares | Prepared: [Staff test](../runbooks/STAFF_TEST.md), now with five people. Waits for the names and a day |
| R-06 | One small file for each change instead of one changelog, joined at release; the same for decision numbers. Let the image workflow open the fingerprint pull request | L-42, K-14, K-15 | An agent | Open |
| R-08 | Write the lowest PIM version in the Bridge as data, and make the image build refuse a pair that does not fit | L-02, K-16 | An agent | Open |
| R-05 | One requirements table: number, owner, state, proof | L-44, W-03 | Coordinator | Open |
| R-14 | One table of all switches: what it does, state on staging and production, what must be checked first, who turns it on | K-05 | An agent, kept by whoever adds a switch | Begun: [the list](../reference/SWITCHES.md) is made from the code. States, checks and names are missing |
| R-07 | Remove old script copies from the apps, after comparing and keeping what is used | K-10 | An agent | Held until after the launch |
| R-10 | For each launch: a branch cut from the tag a week ahead, written cut-off times, only faults after that | W-14 | Release owner | Open |
| R-12 | Look again at branch protection, now that all three repositories are public | K-20 | The owner decides | Open |

## Before the next busy season

| No. | Do | Why | Who | State |
|---|---|---|---|---|
| R-09 | Load test on staging: many orders, till sales and stock changes at once. A screen reader walk. A day with a shop that does not answer | K-01, K-02 | An agent, with a person for the screen reader | Begun: [twenty staff logins on 10,000 products](../../sites/load_test/README.md), on a development machine. Orders, till sales, sending and staging are left |
| R-15 | One outside watcher for all systems that checks results: the newest order read, the newest stock sent, the newest nightly copy | L-08 | Agent builds, the owner chooses the tool | Open |
| R-16 | Restore a full copy into an empty place on a schedule, with the list in [FROM_CETECH_PLATFORM](../runbooks/FROM_CETECH_PLATFORM.md) section 2 | A copy is proven by a restore | Release owner | Built: [Restore test](../runbooks/RESTORE_TEST.md), each quarter. The first one from the real bucket is still to be done |
| R-17 | Use the PIM for a real group of products by real staff before adding functions | Much is built and not yet used | The owner | Open |
| R-18 | Choose a licence for this repository, or say in the README that all rights are kept | K-23 | The owner | Open |
| R-19 | Decide two figures: how many hours of work may be lost, and how long the shop may be down. Then set the copies to match | [BACKUP_AND_RECOVERY.md](../operations/BACKUP_AND_RECOVERY.md) | The owner | Open |
| R-20 | Move the laptop stack to the versions CI uses | K-22 | An agent | Open |
| R-21 | A test that compares the settings our code and servers read with the ones each compose file passes on | Three other teams were caught by one that never arrived ([FROM_OTHER_TEAMS](FROM_OTHER_TEAMS.md)) | An agent | Open |
| R-22 | Read our scripts and checks with three questions: does it look at the address it is given; does it fail on what it cannot read; has "everything off, then on" been rehearsed | The same page | An agent | Open |
| R-23 | A second, written way into each server we depend on, tried once | L-59 | The owner decides, the release owner tries it | Open |
| R-24 | Rehearse a restore with a stand-in shop that is a day ahead: stop a product, deliver an order and change a price after the copy, restore it, switch sending on. Then start the next release on the restored copy too (the storefront team's restore passed and would have stopped their next release) | [What the shops would be told](../operations/BACKUP_AND_RECOVERY.md#what-the-shops-would-be-told) was read, not tried | An agent, after the opening | Open |
| R-25 | See that a failing night job tells a person: the backup, its copy elsewhere, the rounds to the shops. Try it once by making one fail on staging | L-83: a night job failed and nobody was told | An agent, with the owner for where the note goes | Open |
| R-26 | After each deploy, let the update script read that the image's build mark differs from the one before, and say so | L-80, K-34 | An agent, after the launch | Open |
| R-27 | List the ways in for orders, payments and stock (message, timed reading, by hand) and give each rule that depends on the seller, the company or the price a test through every one | L-87, [Bridge issue 143](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/143) | An agent | Open |
| R-28 | Rehearse an update whose `migrate` fails half way, on the copy: what still runs, how long, and the way back. Write what was seen into the [recovery page](../operations/BACKUP_AND_RECOVERY.md) | AccessLobby 93, Tool Tracker L-046 and DonLoft 38 each believed the old version would keep running, and it did not | An agent, before the update after the launch | Open |
| R-29 | Give every job of our workflows a time limit. Without one a job that hangs holds its place for hours | DonLoft 55: almost four hours. Read in ours on 27 Dec: the merge, release and quality jobs and some of the test jobs have none | An agent; `auto-merge.yml` and `validate.yml` need the owner's yes by name | Open |
| R-30 | Make a restore and a `migrate` fail once with invented people, search every log for one of them, and let our scripts show only the start of the first error line: the code and the table | K-38; Medusa LL-084 and LL-089, AccessLobby 106 and 119, DonLoft 58, Matlao L-57, Tool Tracker L-057 | An agent, together with R-24 and K-27 | Open |
| R-31 | For each timed step on production: a second way to do it, proof the evening before that all it needs is ready, a part of the shared account's limit kept free, and the next step written so that a person can take it | L-131, X-14 | The launch thread, with the owner for the second way | Open |
| R-32 | Measure our own slowest presses (Save, Submit, the till, the first page of each app) and the shops' basket and checkout against [SPEED.md](../quality/SPEED.md), also with several people at once, on staging | L-134; R-09 is its load half | An agent, after the first real sales | Open |

## If you build something similar

General advice that does not depend on our systems:

1. Draw who owns each fact before drawing any screen.
2. Build one thin journey through every system first.
3. Make the road to production boring before the second feature.
4. Save money records as drafts until a daily comparison has been clean for weeks.
5. Put a switch on everything that reaches a customer, and test that off changes nothing.
6. Measure presses and screens the way you measure tests.
7. Write what was not tested in the same message as what was.
