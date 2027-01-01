# What the other teams teach us

Nine teams work on systems that meet. Each keeps its own lessons in its own public repository. This page says where they are, what we took, and what we did with it. **Read the pages of the teams your work touches before you start.** They have already paid for these lessons.

**The shared page of all nine teams is [POII issue 446](https://github.com/WB-DevWorld/POII/issues/446).** New lessons that others could need are told there, and POII keeps it.

Their claims are theirs. We mark what we checked ourselves; the rest is advice.

## Where each team writes

Read on 1 January 2027, on each repository's main branch. "Last change" is the last commit to that page.

| Team | Lessons | Last change | Read it before you |
|---|---|---|---|
| Storefront for many brands | [Lessons](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/LESSONS_LEARNED.md), [for other teams](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/docs/lessons/FOR-OTHER-TEAMS.md), [collected from all teams](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/docs/lessons/README.md) | 1 Jan | Add a field that a shop should show |
| Matlao | [Lessons](https://github.com/WB-DevWorld/ContentDomains/blob/main/docs/retrospective/LESSONS_LEARNED.md) | 1 Jan | Touch payments, or test with real accounts |
| Medusa | [Lessons](https://github.com/WB-DevWorld/CETECH_Medusa/blob/main/docs/knowledge/LESSONS_LEARNED.md) | 31 Dec | Change anything in the Bridge's `medusa/` |
| AccessLobby | [Lessons](https://github.com/WB-DevWorld/AccessLobby/blob/main/docs/handoff/LESSONS_LEARNED.md) | 29 Dec | Change staff sign-in, or run agents in parallel |
| Delivery Engine | [Lessons](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/blob/master/docs/knowledge/LESSONS_LEARNED.md) | 23 Dec | Touch WooCommerce orders or delivery |
| Tool Tracker | [Lessons](https://github.com/WB-DevWorld/Tool-Tracker/blob/main/docs/knowledge/LESSONS_LEARNED.md) | 28 Dec | Design rights, or use a shared server |
| DonLoft | [Lessons](https://github.com/WB-DevWorld/DonLoft/blob/main/docs/knowledge/LESSONS_LEARNED.md) | 1 Jan | Plan backups, or store files |
| POII | [Lessons](https://github.com/WB-DevWorld/POII/blob/main/docs/lessons/LESSONS_LEARNED.md) | 24 Dec | Build a page that loads many records |

Ours for them: [LESSONS_LEARNED.md](LESSONS_LEARNED.md), and [REUSABLE_PATTERNS.md](REUSABLE_PATTERNS.md) for solutions to copy.

## What several teams learned separately

When teams that did not compare notes write the same thing, believe it.

| Lesson | Who wrote it | With us |
|---|---|---|
| A stand-in proves your belief, not the other system | Storefront, Medusa, Delivery Engine 1, Tool Tracker L-020, DonLoft 13, POII L-37 | L-11, L-57, R-02 |
| A backup exists only after a restore | Medusa LL-039, AccessLobby D, DonLoft 9, POII L-26 | X-06, R-16: the first restore from the real store is **still to be done** |
| "Merged" is far from "works for a customer" | Matlao L-01, Tool Tracker L-070, AccessLobby 15 | The five words in [DOCUMENTATION_MAINTENANCE.md](DOCUMENTATION_MAINTENANCE.md#labels) |
| Files that everybody edits collide | Storefront, AccessLobby B, Medusa LL-043, DonLoft 20, POII L-52 | L-42; R-06 is **still open** |
| "Placed" or "authorised" is not "paid" | Medusa LL-015, Matlao L-13 | The Bridge drafts an order only when the money is captured; the one exception is Medusa's own manual payment ([MEDUSA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/MEDUSA.md)) |
| A new setting must reach every layer | Storefront, Medusa LL-031, POII L-16 | Not checked by a machine here: R-21 |
| Look at the live state before you report or ask | POII L-54, Matlao L-20, Medusa LL-042, DonLoft 4 | L-47, L-60 |
| Test at the size you promise | Matlao L-08, Delivery Engine 4, DonLoft 27, POII L-34 | L-76 |

## New to us, and worth doing

RECOMMENDED. Nothing in this table is done unless it says so.

| From | Lesson | What it means here |
|---|---|---|
| DonLoft 26, AccessLobby 66 | A restore brings back what people had withdrawn since the backup | After a full restore: stopped products, erased customers and removed users would return. Added to [Backup and recovery](../operations/BACKUP_AND_RECOVERY.md#what-a-restore-brings-back) |
| Medusa LL-061 | Try every off switch once on staging. One of theirs had never been connected | R-14: "tried off" becomes a column |
| Medusa LL-062 | A script that refuses production must look at the address it is given, and allow only safe targets by name | R-22: read ours for this |
| AccessLobby E | Rehearse "everything off, then on". Two servers each waited for the other | R-22: our four servers have not been rehearsed that way in any record we found |
| Storefront | A safety check that skips what it cannot read reports success about something it never saw | R-22: see what `check_public_safe.py` does with such files |
| POII L-17 | An optional part with a bad setting must not stop the whole product | A question for each new integration |
| DonLoft 6, POII L-43 | Keep "read", "empty" and "not read" apart; and "saved", "not saved" and "not confirmed" | L-65, L-71 |
| AccessLobby H | Limit how much finished work may wait untried | Our own largest gap: K-05 |
| Medusa LL-075 | With a cut-off backup file, a restore that first drops the tables leaves an empty database | **Checked 25 Dec:** our [restore test](../runbooks/RESTORE_TEST.md) reads the file to its last line and refuses it, with a test for that. The steps by hand did not say so; they do now ([Bringing it back](../operations/BACKUP_AND_RECOVERY.md#bringing-it-back)) |
| DonLoft | A check whose output goes through a pipe stays green when it fails | **Checked 25 Dec:** found once in ours, L-78 and K-27 |
| Matlao L-35, and its question to us | What would be sent twice after a restore, or sent although it was stopped? | **Answered 25 Dec** from the code: [What the shops would be told](../operations/BACKUP_AND_RECOVERY.md#what-the-shops-would-be-told). A rehearsal is still to do (R-24) |
| AccessLobby PR 402 | A good backup restored over a newer database brought nothing back, and the next migrate hid it (PostgreSQL) | Our rule was already: into an empty place, never over a running site. New: compare the counts **before** the migrate |
| Tool Tracker L-080 | A lesson on a page does not stop the next mistake | Taken over: a lesson ends in a test, a check or a numbered task ([how](DOCUMENTATION_MAINTENANCE.md#a-new-lesson)) |
| AccessLobby | Docker's logs grow without a limit unless one is set | **Checked 25 Dec:** our compose files set none (K-28) |
| Matlao L-26 | A check that never starts looks green | Happened here twice: L-04, L-63 |
| Storefront, 26 Dec | When one thing can arrive in two ways, run the same test through both | **Found in ours by their walk:** [Bridge issue 143](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/143), L-87, R-27 |
| Storefront, 25 Dec | "It did not answer" and "it did not happen" are two things. For each button, throw the answer away once and press again | Our send list has "Not Confirmed" for this (L-65). Not tried from the staff's buttons: a question for the next walk on the [practice system](../../sites/journeys/README.md) |
| Storefront, 25 Dec | A restore that passed would have stopped the next release | Added to R-24: start the next release on the restored copy |
| Storefront, 26 Dec | A number for people and a number for machines are two fields, also while they look the same | The Bridge finds an Item by the shop's own code. Keep it so when a new message is added |
| Storefront; Tool Tracker L-081 | Before you ask the owner, or open a discussion, look whether another team has the answer or the discussion | Our threads read the shared issues first; write "reported by" beside what we did not hear ourselves |
| AccessLobby 78 | A log limit added later makes Compose create every container again, databases included | Changes how K-28 is closed: together with an update that restarts everything anyway, after a backup, never as a small change by itself |
| AccessLobby 86 | Compare the time limits of every step a person passes, also across two systems | Ours to compare: days kept for collection, the promised day, the shop's own time for a payment. Not done |
| AccessLobby 87 | Write "read, not tried" about another product until you have tried it | Our label for it is INFERRED; L-81 is our own case of the day |
| DonLoft 47 | On the first day, list what only the owner or an outside company can give, and the last day it can arrive | R-11 is still open here, and the launch waited on such things more than once |
| DonLoft 45, Tool Tracker L-083 | All teams work with the same AI model, so agreement among them is weak evidence. Ask each for one test that could prove the plan wrong | L-68 |
| Matlao L-36 | For everything there is only one of (a time, the last piece, a name), write a test with two people and one of it | Ours is the last piece, sold at the till and on the web at once. Today a person looks through the web drafts ([opening day rules](../runbooks/OPENING_DAY_2026-12-28.md)); there is no test with two buyers |
| Tool Tracker L-082 | An approval has a subject, a scope and an end | Done here since 24 Dec: an approval is written with its hour and what it was for, and never stretched |
| AccessLobby 93, Tool Tracker L-046 | After a failed migration the old version does **not** keep running: Compose has already taken it away | Not rehearsed here. R-28 |
| AccessLobby 100, from Medusa | In a workflow, a line that starts with `! grep` may never fail | **Checked 27 Dec:** none in the workflows and scripts of our three repositories |
| AccessLobby 98, Matlao L-50 | On a shared server a merge is a turn, because it starts a build | Ours too: merging a staging image deploys staging. Only the launch thread does it, after a word on the shared issue |
| AccessLobby 102 | A limit for each address does not stop robots that use many. Never challenge a program: payment messages and calls between our own systems cannot pass one | A question to ask wherever a program of ours reads a shop, before a rule against robots is switched on there |
| Storefront, 27 Dec | At Medusa, an order's "last changed" does not move when it is paid | **Checked 27 Dec** in the Bridge's code: not affected. It asks by the day an order was placed, never by "last changed", and each hour reads all orders again from the set first day (`medusa/orders.py`). Keep it so when that reading is made shorter |
| Storefront, 27 Dec | When two programs could do the same work, let one conditional step in the database decide; the setting only chooses who looks | Same idea as our send list. L-105 is the other half |
| Storefront, 27 Dec | Before you replace something, run its old tests against the new one | For the next rebuilt page: the walks go through the front door, so they can |
| Matlao L-45 | A partner answers, fails, or stays silent. A stand-in that accepts the call and never answers shows the third | Not tried against our send list and readings |
| Matlao L-47 | Prove a guard twice: it stops the bad change and lets the good one through | Same as L-63 from the other side |
| DonLoft 51 | A field can change its meaning without changing its name: a username became an email address | Our staff sign-in was asked about it by AccessLobby. Never show a username as a name |
| DonLoft 53 | Silence must never delete. List every answer the other side can give, with "nothing" as one | L-65 and L-71 for anything that stops a product or an order |
| DonLoft 56, Tool Tracker L-086 | When a date moves, go through all that waited for it, and ask whose date it was | The launch has moved more than once: "after the launch" in our lists means after the first real sale, not a day |
| Tool Tracker L-091 | Follow one piece of work from person to person, not only one person through the screens | L-101, L-102 |
| Medusa LL-084, LL-089; AccessLobby 106, 107, 119; DonLoft 58; Matlao L-57; Tool Tracker L-057 | A failed restore or migration prints a customer's row, and filters were fooled by a line break inside a row | **Read 30 Dec:** two of our scripts pass error lines on. K-38, R-30. Five teams found it in a few days, so expect it in every new script |
| Matlao L-54 | Between asking and approving, the world moves. Keep with a request what it was asked about, and compare at the moment of the change | A question for our own approvals: a price, a listing or a customer's request approved days later. Not checked |
| Matlao L-55, DonLoft 64, Storefront | A comma in a number: "12,50" became 1250 or nothing, and "1,250" became 1.25 | Prices are typed on our simple pages and in the price workbook. Not tried; for the next walk |
| Matlao L-60 | Before you move to a new server, list what the old one did without being asked: redirects, timed jobs, removal rules, workers | For the move of any of our sites |
| Matlao L-61 | A confirming button in the same place as the asking one is pressed by a held Enter | Guided presses ask in a window of their own. Try once with Enter held |
| Medusa LL-072 | Remove an old backup only after a new one has succeeded | **Read 30 Dec:** no script in this repository removes backups. A question for whoever keeps the servers' own clean-up |
| AccessLobby 109, Matlao L-53 | GitHub's request limit belongs to the account, and all agents share it. `git fetch` goes on working | Happened to us on 27 Dec. Read files with `git fetch`, keep the API for issues and pull requests, never in a loop. L-131 is the same thing one size larger |
| AccessLobby 124 | Try the update on a copy of the real data, on the real server, with the images already there | Our rehearsals use a copy of the real data. R-28 adds the failing half |
| AccessLobby 110 | An install that changes one image can restart everything, databases too | Announce the longer time, and see K-28 |
| Tool Tracker L-047 | A script installed by hand is not live when it is merged | True of all we put on a site by script: "merged" says nothing about the site. Read it back there |
| DonLoft 59 | One switch for two things turns on the wrong one | When a setting gets a second value, look at everybody who reads it |
| DonLoft 63 | A GitHub job planned for every hour ran four times a day | **Checked 30 Dec:** our only planned job is monthly. Nothing of ours may lean on GitHub for "every few minutes" |
| DonLoft 70 | An alarm page must fail out loud | R-15, R-25 |
| Storefront, 29 Dec | "After the opening" had come to mean a year. Beside each "wait until", write why and for whom | Many of our rows wait for "after the launch". Go through them on the first quiet day (L-132) |
| Storefront, 29 Dec | Good copies that a new server could not have used: practise with the old machine gone | Added to what R-16 has to show |
| [Storefront, 31 Dec](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/LESSONS_LEARNED.md#quick-for-one-buyer-slow-for-twenty-five) | Quick for one buyer, slow for twenty-five: one Medusa process works on one core, so changes to baskets wait in one line. A stand-in without a line hides it | Our speed was measured with one visitor (L-134). Measure buying with 1, 10 and 25, and count the questions the store app asks in each step |
| [Storefront, 31 Dec](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/LESSONS_LEARNED.md#we-knew-what-was-built-and-not-what-was-forgotten) | A list of tasks can't show what is missing from it. They held every message of the owner against their tasks: 33 wishes had no task at all | Same find as our L-135 and L-136. Our requirements were written from his words; the small sentences beside a large request were not counted one by one. For the full review of 2 January |
| [Storefront, 1 Jan](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/LESSONS_LEARNED.md#a-page-that-was-there-and-counted-as-late) | A speed test that opened only a product with a photo could not show that pages without one counted as later | For our measurements of a shop ([SPEED.md](../quality/SPEED.md)): one product with a photo and one without, and ask the browser which part it counted |

## How we keep this alive

1. Every day, a review looks at what changed on these pages ([rhythm](DOCUMENTATION_MAINTENANCE.md#who-does-it-and-when)).
2. A lesson that fits us goes in the table above, with the number of our own lesson, issue or recommendation. "Interesting" is not enough: say what changes here.
3. When one is carried out, say so in its row, with the link.
4. A lesson of ours that another team needs is **told** to them on [the shared page](https://github.com/WB-DevWorld/POII/issues/446), not only written here.
