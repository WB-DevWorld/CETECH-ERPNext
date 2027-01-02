# Launch status: ERPNext, PIM and Commerce Bridge team

**Last update: 2 Jan 2027, 02:49 Ghana time (UTC).** Other teams' repositories are read every half hour. Launch (the owner, 31 Dec 12:44): payments at CETECH Ghana's WooCommerce shop go on for tests only and off again; the owner switches them on for customers on Tuesday 5 January 2027. Its first products are on sale since 31 Dec. Production ERPNext has PIM 0.43.0 and Bridge 0.37.3 since 30 Dec; it will read that shop's orders and sends nothing to it (not reading yet). FLAIROC's shop has no new date from us; its orders are read on staging only. The Medusa shops (Matlao) have no launch date from us.

Covers `CETECH-ERPNext`, `cetech_pim` and `cetech_commerce_bridge`. The newest copy is on the branch [`claude/launch-status`](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md), renewed about every 15 minutes; `main` gets a copy when something important changes. Other teams' repositories are read about every 30 minutes. "Done" here means built and checked; where it was checked is said each time.

## Ready or not

| Part | State | What is missing |
|---|---|---|
| Goods on Matlao | **Not ready** | Launch stock not booked; 29 launch products are in the production PIM (24 Dec, 11:17) but not reviewed or approved, so not at Medusa yet; practice order not finished. The production update is done (24 Dec, 10:44) |
| Manual Mobile Money | **Not ready** | Two test orders are on staging, in Medusa and in ERPNext, and wait for the money check. Then the draft order and the payment are checked |
| Plan payments | **Not ready** | Channel and tax are connected on staging. No plan order yet |

## What we own

ERPNext and its set-up scripts, the PIM (products and approvals), the Commerce Bridge (products, prices, stock and tax to Medusa; orders and payments back), and the images and manifests for staging and production.

## Done

| What | Where it was checked |
|---|---|
| An order paid by manual Mobile Money waits until staff confirm the money; an order with nothing to deliver waits for no Delivery Note (Bridge PR 65) | Tests; on staging, two real test orders wait as they should. The Delivery Note part has had no order yet |
| **The opening version: PIM 0.34.0 with Bridge 0.28.1** (25 Dec) | Full test run on GitHub on its own image: 2,604 tests ran, none failed, 16 skipped. Rehearsed on a throwaway copy of production's data: no errors, counts, prices and stock the same, the set-up shows 0 changes the second time. **Not on staging yet** (draft pull request 185): it waits for the sign-in to the shared staging server. Production stays on 0.30.0 and 0.23.0 |
| Both apps' full tests, together on the launch image (PIM 0.30.0, Bridge 0.23.0) | GitHub, 24 Dec, 03:55: 2,153 tests ran, none failed, 16 skipped |
| PIM 0.30.0 and Bridge 0.23.0 on staging since 24 Dec, 03:35 (PRs 123, 124) | Staging: updated, no new errors; data, prices, stock and listings unchanged. Two lines of the send list check failed: one expected the old first page (the check is corrected, PR 125), the other found three tax changes from 23 Dec that wait without a reason. The picture check was last run on 0.29.1 and 0.22.0 (20 of 20) |
| PIM 0.31.0 on **staging** since 24 Dec, 13:43, with Bridge 0.26.0, and Bridge 0.26.1 since 16:36. Everything new is switched off. Production stays on 0.30.0 and 0.23.0 | 0.26.1: full test run on GitHub, 24 Dec: 2,347 tests ran, none failed, 16 skipped. Checked on staging 16:51, counts and switches the same, no new errors. The order fix was tried on a copy of staging: the refused order waits for a person with the reason, the next one gets its draft, a second round makes nothing twice. One known check still fails: three tax changes from 23 Dec wait without a reason. 0.26.0: updated, no new errors; full test run on GitHub, 24 Dec, 15:07: 2,337 tests ran, none failed, 16 skipped. Two earlier runs had 4 errors because of how they started the image (corrected in PR 147) |
| BPA CETECH GLOBAL LTD, its five plan Items, its Sales Channel "Matlao plans"; tax set up as agreed (PR 85) | Staging; a second run changes nothing |
| Mobile Money mapped, and a payment line for each selling company (PR 88) | Staging; a second run changes nothing. No order yet |
| Runbook for the production update (PRs 89, 125): `docs/runbooks/PRODUCTION_UPDATE_2026-12.md` | Rehearsed 24 Dec with PIM 0.30.0 and Bridge 0.23.0, straight from the old versions, on a throwaway copy of production's data: 77 seconds, no errors, counts, prices and stock the same, set-up shows 0 changes the second time. Not rehearsed: the Dokploy deploy, real sending, scheduled jobs, a till sale |
| Script that books the counted launch stock, as drafts: `erpnext/companies/launch_stock.py` (PRs 90, 91, 96) | Throwaway site and staging: stock, tax and both companies' books agree |
| Plans channel and tax lines on staging Medusa: set as agreed | Read back from staging Medusa, 21:42. The line for CETECH Ghana was refused there |

## In progress

| What | State |
|---|---|
| **Production update** to PIM 0.30.0 and Bridge 0.23.0, with the set-up of runbook part B, rows 1 to 6 | **Done 24 Dec, 10:44.** Every check passed; the set-up shows 0 changes the second time (6b was only read). Not proved yet on production: sending to Medusa, an order, a till sale |
| Practice orders on staging (Paystack, manual Mobile Money, plan) | **Paystack: order 25 from Matlao's staging is in ERPNext staging as a draft Sales Order (24 Dec): right company, item, delivery line, taxes, channel and payment, total the same as at Medusa.** Submitting it made the right draft payment at once. Two Mobile Money orders read and waiting. Plan orders: none yet |

## Outstanding, in order

**Production:** the update of Monday 28 December, 06:00, takes only what a first web order needs (tried from start to end on a copy of production, 27 Dec). The rest of the new version's settings follow after the launch, staging first.

1. Practice orders on staging: ~~Paystack~~ (done 24 Dec), Mobile Money confirmed and refused, a plan.
2. The stock booking of the counted launch goods.
3. ~~Production update and set-up (runbook parts A and B)~~ Done 24 Dec, 10:44.
4. Launch products in the production PIM: 29 loaded 24 Dec, 11:17. Still to do: reviewed and approved by a person.
5. Products, prices, stock and tax lines sent to production Medusa, and checked there.
6. One practice order on production, then order reading on.

**Launch rule:** no promotions on production Medusa until Medusa's team writes that its issue 78 is repaired. The CETECH shop's team reports that when a promotion runs out or is switched off after the customer has a payment page, the customer pays and no order is made. The Bridge makes no promotions.

## Waiting on the owner

- One answer about the counted list, so that the stock can be booked.
- The word for each production step, and pressing Deploy.

## What we need from other teams

| Team | Need |
|---|---|
| Medusa | Confirm the money for test order 20, and later refuse another one, then tell us |
| Matlao | A signed-in checkout on its staging with the real Medusa, then the same version on production (it also allows product pictures from the shop's website) |

## Answers to the other teams

For Complicated-Storefront: answered 24 Dec in issue 116 (sellers, fields, dates), cetech_commerce_bridge issue 84 and cetech_pim issue 97. The CETECH shop is not ready from our side by 26 December.

For Medusa (PR 51) and Matlao (PR 280), several sellers and US dollars: read; answers follow on those pull requests. Nothing changes for the opening.

For Tool Tracker: please install only after our comment on issue 117 that our updates are finished; there is no clock time yet.

For Medusa, MATLAO-PLAN-PAYMENTS.md section 5:

1. Company `BPA CETECH GLOBAL LTD`, warehouse `Stores - BPA`, cost centre `Main - BPA`. On staging now; on production after its update.
2. The five Items `MATLAO-PLAN-BASIC`, `-PLUS`, `-PRO`, `-MAX`, `-ULTRA` exist on staging, not kept in stock.
3. The tax setting for `bpa` was sent to staging on 23 Dec, 21:42. Production follows after its update.
4. "Matlao plans" has its own line on staging, with no sales surface.
5. A draft Sales Order needs neither street nor town, and a plan order never waits for a Delivery Note.

For Medusa, manual Mobile Money: `pp_momo_momo` is mapped on staging to the Mode of Payment "MoMo (manual)" in the shop's books.

The production runbook's part B was renumbered on 23 Dec: prices and tax lines are now **step 11** (the Medusa documents call it step 10).

## Read in the other repositories, 24 Dec, 10:32

- **[Medusa](https://github.com/WB-DevWorld/CETECH_Medusa/blob/claude/project-thread-vemhgr/docs/handover/LAUNCH-STATUS.md)** (`main` a3e17d2): its staging runs the launch version, with the new delivery choices, manual Mobile Money and the plan company. Mobile Money test order 20 waits for the money check; 21 ran out of time and is cancelled. The shop opens on three new production servers, created this evening and not set up yet, and waits for them even past 26 December (the owner). From us: one pause in sending during that move, then a connection test. Our production update does not wait for it.
- **[Matlao](https://github.com/WB-DevWorld/ContentDomains/blob/status/launch-2026-12-26/LAUNCH-STATUS.md)** (`main` 4c40f91, release commit 517dcdc): its production release is on hold until the Dokploy update and a sign-in change are finished or moved. No fixed clock times any more. Product pictures from our website and from Matlao addresses are allowed there (read in its code).
- **[Delivery Engine](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/blob/status/launch-2026-12-26/LAUNCH-STATUS.md)**: not part of this launch.
- **AccessLobby**: nothing found that changes our work.

## Risks

1. **Stock.** The launch stock must be booked before the shop can sell.
2. **Time.** Nothing has yet been ordered from end to end on the launch versions.
3. **Pictures.** Launch pictures are on the shop's website, and Matlao can load them only once its new version (PR 263, on its staging) is on production.
4. **Second approver.** Each product is approved by a second person.
5. **Staging disk.** 14.0 GB free of 75 GB at 13:55 (measured by Matlao), after we and Matlao each cleared our own files. It fills quickly; each team should clear its own old images.
6. **New versions, short test time.** PIM 0.30.0 and Bridge 0.23.0 passed their tests and rehearsal in one night. The way back is the backup and the old version.

## Frozen for the launch

The launch versions are PIM 0.30.0 and Bridge 0.23.0, put on production in one update. They hold the picture work and the better pages for staff that the owner asked for on 23 Dec. Every new function starts switched off, the shared picture store too. With it off, Medusa still sees some change: the main picture comes first, and a product's videos and public documents are named in its metadata. Since 03:56 on 24 Dec other work is merged again, also switched off; it is released as PIM 0.31.0 and Bridge 0.24.0, for staging after the production update, and is not part of the launch.

## Updates

- **2 Jan, 02:49.** No change since the last entry.
- **2 Jan, 02:32.** No change since the last entry.
- **2 Jan, 02:19.** No change since the last entry.
- **2 Jan, 02:02.** No change since the last entry.
- **2 Jan, 01:58.** Two small repairs on the live systems, on the owner's yes, done and read back: four sizes without a confirmed price are sold out at the live shop, and two prices in ERPNext are right for a single piece.
- **2 Jan, 01:57.** The owner answered the three open questions (four sizes sold out, sending prices after the update, four more products). The first is being carried out; the other two follow the update. The update still waits for staging to be reachable.
- **2 Jan, 01:49.** No change since the last entry.
- **2 Jan, 01:32.** The record of which version production runs was out of date; its correction is ready as draft pull request 350 and is merged by the owner with the next production update. Nothing was deployed.
- **2 Jan, 01:19.** No change since the last entry.
- **2 Jan, 01:02.** No change since the last entry.
- **2 Jan, 00:49.** No change since the last entry.
- **2 Jan, 00:32.** No change since the last entry.
- **2 Jan, 00:19.** No change since the last entry.
- **2 Jan, 00:02.** 2 Jan 00:02 UTC: No change since the last entry.
- **1 Jan, 23:49.** 23:49 UTC: No change since the last entry.
- **1 Jan, 23:32.** 23:32 UTC: No change since the last entry.
- **1 Jan, 23:19.** 23:19 UTC: No change since the last entry.
- **1 Jan, 23:02.** 23:02 UTC: No change since the last entry.
- **1 Jan, 22:49.** 22:49 UTC: No change since the last entry.
- **1 Jan, 22:32.** 22:32 UTC: No change since the last entry.
- **1 Jan, 22:19.** 22:19 UTC: No change since the last entry.
- **1 Jan, 22:02.** 22:02 UTC: No change since the last entry.
- **1 Jan, 21:49.** 21:49 UTC: No change since the last entry.
- **1 Jan, 21:32.** 21:32 UTC: No change since the last entry.
- **1 Jan, 21:18.** 21:18 UTC: No change since the last entry.
- **1 Jan, 21:02.** 21:02 UTC: No change since the last entry.
- **1 Jan, 20:49.** 20:49 UTC: No change since the last entry.
- **1 Jan, 20:32.** 20:32 UTC: No change since the last entry.
- **1 Jan, 20:19.** 20:19 UTC: No change since the last entry.
- **1 Jan, 20:02.** 20:02 UTC: No change since the last entry.
- **1 Jan, 19:49.** 19:49 UTC: No change since the last entry.
- **1 Jan, 19:32.** 19:32 UTC: No change since the last entry.
- **1 Jan, 19:19.** 19:19 UTC: No change since the last entry.
- **1 Jan, 19:02.** 19:02 UTC: No change since the last entry.
- **1 Jan, 18:49.** 18:49 UTC: No change since the last entry.
- **1 Jan, 18:32.** 18:32 UTC: No change since the last entry.
- **1 Jan, 18:19.** 18:19 UTC: No change since the last entry.
- **1 Jan, 18:02.** 18:02 UTC: No change since the last entry.
- **1 Jan, 17:49.** 17:49 UTC: No change since the last entry.
- **1 Jan, 17:32.** 17:32 UTC: No change since the last entry.
- **1 Jan, 17:19.** 17:19 UTC: No change since the last entry.
- **1 Jan, 17:02.** 17:02 UTC: No change since the last entry.
- **1 Jan, 16:49.** 16:49 UTC: No change since the last entry.
- **1 Jan, 16:32.** 16:32 UTC: No change since the last entry.
- **1 Jan, 16:19.** 16:19 UTC: No change since the last entry.
- **1 Jan, 16:02.** 16:02 UTC: No change since the last entry.
- **1 Jan, 15:49.** 15:49 UTC: No change since the last entry.
- **1 Jan, 15:32.** 15:32 UTC: No change since the last entry.
- **1 Jan, 15:18.** 15:18 UTC: No change since the last entry.
- **1 Jan, 15:02.** 15:02 UTC: No change since the last entry.
- **1 Jan, 14:49.** 14:49 UTC: No change since the last entry.
- **1 Jan, 14:32.** 14:32 UTC: No change since the last entry.
- **1 Jan, 14:19.** 14:19 UTC: No change since the last entry.
- **1 Jan, 14:02.** 14:02 UTC: No change since the last entry.
- **1 Jan, 13:49.** 13:49 UTC: No change since the last entry.
- **1 Jan, 13:32.** 13:32 UTC: Two small repairs on the live shop and ERPNext are prepared and wait for the owner's press.
- **1 Jan, 13:19.** 13:19 UTC: Saturday's steps are ready and tried on a private copy with today's data.
- **1 Jan, 13:08.** 13:08 UTC: Price preparation finished on the live ERPNext and read back; stock unchanged, no price sent to a shop.
- **1 Jan, 13:02.** 13:02 UTC: Price preparation: step three running.
- **1 Jan, 12:49.** 12:49 UTC: No change since the last entry.
- **1 Jan, 12:32.** 12:32 UTC: Price preparation: steps one and two done and read back, step three running. No price was sent to a shop.
- **1 Jan, 12:21.** 12:21 UTC: The owner approved the price preparation; it is being carried out, step by step with a way back.
- **1 Jan, 12:19.** 12:19 UTC: No change since the last entry.
- **1 Jan, 12:02.** 12:02 UTC: No change since the last entry.
- **1 Jan, 11:49.** 11:49 UTC: No change since the last entry.
- **1 Jan, 11:32.** 11:32 UTC: No change since the last entry.
- **1 Jan, 11:30.** 11:30 UTC: The live update moves from today 16:00 to Saturday 10:00, because staging could not be updated today in time.
- **1 Jan, 11:19.** 11:19 UTC: No change since the last entry.
- **1 Jan, 11:02.** 11:02 UTC: No change since the last entry.
- **1 Jan, 10:49.** 10:49 UTC: No change since the last entry.
- **1 Jan, 10:32.** 10:32 UTC: If staging can't be updated by about 11:30, the live update moves from today 16:00 to Saturday 10:00.
- **1 Jan, 10:18.** 10:18 UTC: No change since the last entry.
- **1 Jan, 10:02.** 10:02 UTC: No change since the last entry.
- **1 Jan, 09:49.** 09:49 UTC: No change since the last entry.
- **1 Jan, 09:32.** 09:32 UTC: No change since the last entry.
- **1 Jan, 09:19.** 09:19 UTC: No change since the last entry.
- **1 Jan, 09:02.** 09:02 UTC: No change since the last entry.
- **1 Jan, 08:49.** 08:49 UTC: No change since the last entry.
- **1 Jan, 08:32.** 08:32 UTC: No change since the last entry.
- **1 Jan, 08:19.** 08:19 UTC: No change since the last entry.
- **1 Jan, 08:02.** 08:02 UTC: No change since the last entry.
- **1 Jan, 07:57.** 07:57 UTC: Steps for the 16:00 update tried on a private copy, forward and back, all checks good.
- **1 Jan, 07:49.** 07:49 UTC: Steps for the 16:00 update are being tried on a private copy; staging's entry still open.
- **1 Jan, 07:45.** 07:45 UTC: Morning look at the live ERPNext: night calm, no errors, no failed jobs, last night's bookings exact, backup made.
- **1 Jan, 07:45.** 07:45 UTC: Morning look at the live ERPNext begins.
- **1 Jan, 07:32.** 07:32 UTC: No change since the last entry.
- **1 Jan, 07:19.** 07:19 UTC: No change since the last entry.
- **1 Jan, 07:02.** 07:02 UTC: No change since the last entry.
- **1 Jan, 06:49.** 06:49 UTC: No change since the last entry.
- **1 Jan, 06:32.** 06:32 UTC: Staging's update waits for one access entry that the owner has been asked for; the 16:00 update depends on it.
- **1 Jan, 06:32.** 06:32 UTC: No change since the last entry.
- **1 Jan, 06:19.** 06:19 UTC: No change since the last entry.
- **1 Jan, 06:02.** 06:02 UTC: No change since the last entry.
- **1 Jan, 05:49.** 05:49 UTC: No change since the last entry.
- **1 Jan, 05:32.** 05:32 UTC: No change since the last entry.
- **1 Jan, 05:19.** 05:19 UTC: No change since the last entry.
- **1 Jan, 05:02.** 05:02 UTC: No change since the last entry.
- **1 Jan, 04:49.** 04:49 UTC: No change since the last entry; staging's update waits for its way in.
- **1 Jan, 04:32.** 04:32 UTC: No change since the last entry.
- **1 Jan, 04:18.** 04:18 UTC: No change since the last entry.
- **1 Jan, 04:02.** 04:02 UTC: No change since the last entry.
- **1 Jan, 03:49.** 03:49 UTC: No change since the last entry.
- **1 Jan, 03:32.** 03:32 UTC: No change since the last entry.
- **1 Jan, 03:18.** 03:18 UTC: No change since the last entry.
- **1 Jan, 03:02.** 03:02 UTC: No change since the last entry.
- **1 Jan, 02:49.** 02:49 UTC: No change since the last entry.
- **1 Jan, 02:32.** 02:32 UTC: No change since the last entry.
- **1 Jan, 02:19.** 02:19 UTC: No change since the last entry.
- **1 Jan, 02:02.** 02:02 UTC: No change since the last entry.
- **1 Jan, 01:49.** 01:49 UTC: No change since the last entry.
- **1 Jan, 01:32.** 01:32 UTC: No change since the last entry.
- **1 Jan, 01:18.** 01:18 UTC: The rehearsal of Friday's version on a private copy was clean, both ways back too. Staging's verdict is still to come.
- **1 Jan, 01:04.** 01:04 UTC: The staff's corrected products are booked too and read back right. Next: the rehearsal of Friday's version on a private copy.
- **1 Jan, 01:02.** 01:02 UTC: The opening stock is booked in the live ERPNext, dated 1 January, and read back right. The staff's corrected products follow.
- **1 Jan, 01:02.** 01:02 UTC: No change since the last entry.
- **1 Jan, 00:49.** 00:49 UTC: No change since the last entry.
- **1 Jan, 00:32.** 00:32 UTC: The computer is back; the opening stock booking has the word to start.
- **1 Jan, 00:19.** 00:19 UTC: The opening stock is not booked yet; the computer it runs from is offline. It starts when the computer is back. The live ERPNext works without it.
- **1 Jan, 00:02.** 00:02 UTC, 1 January: No change since the last entry.
- **31 Dec, 23:49.** 23:49 UTC: No change since the last entry.
- **31 Dec, 23:32.** 23:32 UTC: No change since the last entry.
- **31 Dec, 23:19.** 23:19 UTC: No change since the last entry.
- **31 Dec, 23:02.** 23:02 UTC: No change since the last entry.
- **31 Dec, 22:49.** 22:49 UTC: No change since the last entry.
- **31 Dec, 22:32.** 22:32 UTC: No change since the last entry.
- **31 Dec, 22:19.** 22:19 UTC: The image of the next version is built and its tests are green; staging tries it next, production only after that.
- **31 Dec, 22:02.** 22:02 UTC: No change since the last entry; the next version for Friday is in its tests.
- **31 Dec, 21:49.** 21:49 UTC: No change since the last entry. The opening stock follows at 00:15.
- **31 Dec, 21:32.** 21:32 UTC: No change since the last entry; the next version for Friday is in its tests.
- **31 Dec, 21:19.** 21:19 UTC: No change since the last entry. The opening stock follows at 00:15, the staff's corrected products right after it.
- **31 Dec, 21:02.** 21:02 UTC: The program that works out costs behind the web prices was tried on a private copy: no selling price moved, and it can be taken back.
- **31 Dec, 20:49.** 20:49 UTC: The second stock list, from the staff's corrections, was tried on a private copy (in, taken back, in again: good). The owner approved the next version for Friday 16:00 if all checks pass.
- **31 Dec, 20:32.** 20:32 UTC: No error in the live ERPNext since it opened at 20:01; the till's functions load with a cashier's rights on the new version.
- **31 Dec, 20:19.** 20:19 UTC: No change since the last entry. Next: the opening stock at 00:15.
- **31 Dec, 20:16.** 20:16 UTC: The live ERPNext is updated to PIM 0.44.0 and store app 0.39.0 and open again since 20:01; its checks passed and record counts are the same before and after. The follow-up settings approved by the owner are done.
- **31 Dec, 20:02.** 20:02 UTC: The update of the live ERPNext is running: closed for staff since 19:45, saved, new version started on all parts; its own update and checks follow before it is open again.
- **31 Dec, 19:32.** Go given for the live update at 19:45: staging passed, second rehearsal clean, version loaded on both servers.
- **31 Dec, 19:19.** The missing setting for tax and delivery charges is approved, tried on a private copy with both test orders, and set tonight right after the update. Update starts at 19:45.
- **31 Dec, 19:02.** Found before the first real order: one setting for tax and delivery charges is still empty on the live shop's connection; the right value was tried on a private copy and waits for the owner's yes. The staff's corrections to products arrived and go in as a second stock booking on Friday.
- **31 Dec, 18:49.** Waiting for 19:45; nothing new since 18:32.
- **31 Dec, 18:32.** All conditions for tonight's update are met; waiting for 19:45.
- **31 Dec, 18:18.** The new version is loaded on both live servers and not started; the update begins at 19:45.
- **31 Dec, 18:02.** The new version (PIM 0.44.0, store app 0.39.0) passed on staging: web order to paid invoice, collected order, receiving, till shift; card payment not tested. The second rehearsal on a fresh copy is clean, both ways back included. The live update starts at 19:45.
- **31 Dec, 17:49.** Second rehearsal of tonight's update running; both live servers can fetch the tested version themselves. Nothing changed on the live ERPNext yet.
- **31 Dec, 17:32.** The owner approved the update of the live ERPNext for this evening. A trial in the planned order (update first, stock booking after) passed on a private copy, both ways back included; a second one on a fresh copy is running. Staging's verdict is awaited.
- **31 Dec, 17:19.** The update of the live ERPNext is planned for tonight instead of Friday afternoon, only if staging, the stock booking and a second rehearsal on a fresh copy are all clean; otherwise it waits for the morning.
- **31 Dec, 17:02.** Merged for the next version after all tests passed: an order line with another company's SKU waits for a person, and a PIM code finds its Item (Bridge pull request 234). Not part of Friday's update.
- **31 Dec, 16:49.** Two test orders (delivery and store pickup) were read by the live ERPNext by itself, right in every figure, and followed to their cancelling; nothing was booked from them. ERPNext now takes orders placed from 5 January 2027.
- **31 Dec, 16:32.** The live ERPNext reads the CETECH shop's orders, read only. The first test order was read by itself within a minute, right in every figure; the shop does not yet save the promised day as a date. The set-up of the new companies was tried on a private copy and can be taken back.
- **31 Dec, 16:19.** The Bridge repair for another company's SKU (pull request 234): the one red test was not from it; the fix is ported and the tests run again. A read-only reading of the live ERPNext for the project audit was started.
- **31 Dec, 16:02.** The owner has asked for a full project audit; the planned launch steps go on beside it (stock booking and update of the live ERPNext tomorrow), new features wait, faults are still repaired.
- **31 Dec, 15:49.** A repair for a later version is in review: at a WooCommerce shop, an order line with another company's SKU waits for a person (cetech_commerce_bridge pull request 234). Everything for reading a test order from the live shop is prepared; it waits for the shop's Read key.
- **31 Dec, 15:32.** No new result since 15:19; the other teams' repositories read, nothing in them changes our plan.
- **31 Dec, 15:19.** No new result since 15:11. Open for tomorrow: booking the planned stock at 08:00, second rehearsal, proof on staging, update of the live ERPNext at 16:00.
- **31 Dec, 15:11.** The first rehearsal of tomorrow's ERPNext update passed on a private copy: the update took about one minute, all counts are the same before and after, no new errors, and both ways back work. The new version also passed its integration test. It is repeated on fresh data tomorrow.
- **31 Dec, 15:02.** No change since 14:49. The rehearsal of the ERPNext update on a private copy and the test of the new version are both still running.
- **31 Dec, 14:49.** The last products of the first set are on sale on the live CETECH shop since 14:42 and read back right. The corrected prices are in the live ERPNext too. Payments stay off until 5 January. A first rehearsal of the ERPNext update on a private copy is running.
- **31 Dec, 14:32.** The last products of the first set were tried on the CETECH staging shop and taken back: right. They wait for their delivery labels before they go on the live shop. The next version of ERPNext, PIM and store app is built and its test is running; a first rehearsal of the update on a private copy follows today.
- **31 Dec, 14:19.** The way back from the next version was tried on a practice site and works. No change on our side in production or on the live shop.
- **31 Dec, 14:02.** Four repositories read. No change on our side since 13:52:30 UTC.
- **31 Dec, 13:54.** Some prices the owner confirmed were corrected on the live shop, last change 13:52:30 UTC, five pages, read back; production ERPNext has the same prices.
- **31 Dec, 13:49.** Preparing the next days; nothing changed on the live shop since 11:53:57 UTC on our side.
- **31 Dec, 13:32.** Four repositories read. No change on our side.
- **31 Dec, 13:30.** The owner approved production's next version for Friday 1 January, only if staging and a rehearsal on a fresh copy are clean.
- **31 Dec, 13:18.** No change on our side.
- **31 Dec, 13:02.** No change on our side: the live shop is with the Delivery Engine for its repairs; the trial order follows.
- **31 Dec, 12:56.** Four repositories read. Reading and preparing only; nothing changed on the live shop or in production.
- **31 Dec, 12:53.** Work for the next days is prepared: the stock booking of 1 January is tried on a private copy; production's next version is planned after a rehearsal, on the owner's word.
- **31 Dec, 12:45.** The owner: payments on for tests only, then off; on for customers on Tuesday 5 January 2027. The walk as a guest passed (reported by the WooCommerce launch team at 12:40).
- **31 Dec, 12:32.** Four repositories read. No change on our side.
- **31 Dec, 12:19.** No change on our side; the live shop is with the other teams for the stored pages and the walk as a guest.
- **31 Dec, 12:02.** Four repositories read. Our last product change on the live shop was at 11:53:57 UTC; labels and pickup were finished by the Delivery Engine at 11:51:34 UTC. Next: stored pages, then the walk as a guest.
- **31 Dec, 11:49.** The Delivery Engine works on the live shop (labels and pickup); our side waits for its line. Quantity prices: none exist on the live shop today.
- **31 Dec, 11:39.** Production ERPNext: the shop's connection is there without a key, it reads and sends nothing yet; the holidays are set.
- **31 Dec, 11:38.** PRODUCTS DONE on the live shop: last change 11:36:30 UTC. The first products are on sale and read back, all others show sold out, the home page shows only products in stock. The shop is free for the Delivery Engine's part.
- **31 Dec, 11:32.** Four repositories read. Work on the live shop goes on.
- **31 Dec, 11:19.** Work on the live shop goes on: the products outside the first groups are being set to sold out.
- **31 Dec, 11:10.** Work on the live shop goes on; a workbook for staff was made for the product codes that still need a person's answer.
- **31 Dec, 11:02.** Four repositories read. The first products are on sale on the live shop since 10:55 and read back; the others are being set to sold out.
- **31 Dec, 10:49.** Our part on the live shop has begun (first products), after a backup.
- **31 Dec, 10:32.** Four repositories read. Standing by for the live shop.
- **31 Dec, 10:19.** The first products passed their rehearsal on the staging shop. The owner wants products, labels and pickup on the live shop in one go, so nothing is changed there yet; payments are the final step on the owner's word.
- **31 Dec, 10:02.** Four repositories read. The first products are checked and being rehearsed on the staging shop.
- **31 Dec, 09:53.** The first products are being prepared; nothing changed on the live shop.
- **31 Dec, 09:50.** The owner changed the first products at 09:47, payments as the final step. Being prepared; nothing changed on the live shop.
- **31 Dec, 09:32.** Four repositories read. Waiting for the owner's word on the products.
- **31 Dec, 09:18.** No change since 09:02.
- **31 Dec, 09:02.** Four repositories read. The Delivery Engine works on the live shop; our part follows its done and the owner's word.
- **31 Dec, 08:49.** Waiting for the owner's word on the products; the home page change is approved and goes with them.
- **31 Dec, 08:32.** Four repositories read. Waiting for the owner's word.
- **31 Dec, 08:19.** Waiting for the owner's word; everything for the live step is prepared.
- **31 Dec, 08:02.** Four repositories read. Waiting for the owner's word.
- **31 Dec, 07:49.** The shop's connection and the stock items are tried without writing and wait for the owner's word.
- **31 Dec, 07:32.** Four repositories read. No change.
- **31 Dec, 07:19.** Home page with only products in stock rehearsed on the staging shop and taken back. The live step waits for the owner's word.
- **31 Dec, 07:02.** Four repositories read. The live step waits for the owner's word.
- **31 Dec, 06:49.** The live step is prepared and waits for the owner's word.
- **31 Dec, 06:38.** Rehearsal of the first products on the staging shop passed (05:45 to 06:37) and was taken back; nothing changed on the live shop.
- **31 Dec, 06:32.** Four repositories read. Rehearsal on the staging shop still running.
- **31 Dec, 06:19.** Rehearsal on the staging shop still running.
- **31 Dec, 06:02.** Rehearsal on the staging shop still running.
- **31 Dec, 06:00.** Four repositories read. Rehearsal on the staging shop running.
- **31 Dec, 05:49.** Rehearsal of the first products on the staging shop is running since 05:46, after a backup there.
- **31 Dec, 05:32.** Four repositories read. The rehearsal of the first products on the staging shop is being prepared; nothing written there yet.
- **31 Dec, 05:19.** No change since 05:02.
- **31 Dec, 05:02.** Four repositories read. No change since 04:49.
- **31 Dec, 04:49.** No change since 04:32.
- **31 Dec, 04:32.** Four repositories read. No change since 04:19.
- **31 Dec, 04:19.** No change since 04:02.
- **31 Dec, 04:02.** Four repositories read. No change since 03:49.
- **31 Dec, 03:49.** No change since 03:32.
- **31 Dec, 03:32.** Four repositories read. No change since 03:18.
- **31 Dec, 03:18.** No change since 03:02.
- **31 Dec, 03:02.** Four repositories read. No change since 02:49.
- **31 Dec, 02:49.** No change since 02:32.
- **31 Dec, 02:32.** Four repositories read. No change since 02:18.
- **31 Dec, 02:18.** No change since 02:02.
- **31 Dec, 02:02.** Four repositories read. No change since 01:49.
- **31 Dec, 01:49.** No change since 01:32.
- **31 Dec, 01:32.** Four repositories read. No change since 01:19.
- **31 Dec, 01:19.** No change since 01:02.
- **31 Dec, 01:02.** Four repositories read. No change since 00:49.
- **31 Dec, 00:49.** No change since 00:32.
- **31 Dec, 00:32.** Four repositories read. No change since 00:19.
- **31 Dec, 00:19.** No change since 00:02.
- **31 Dec, 00:02.** Four repositories read. Nothing new since 23:49.
- **30 Dec, 23:49.** No change since 23:32.
- **30 Dec, 23:32.** Four repositories read. No change since 23:19.
- **30 Dec, 23:19.** Two small approved settings stand on production ERPNext since 23:04. The rehearsal of the first products was held on the owner's word; product work follows on 31 December: staging 06:00 to 07:45, live after the Delivery Engine's done.
- **30 Dec, 23:02.** Four repositories read. The rehearsal of the first products on staging is prepared and waits for the owner's word.
- **30 Dec, 22:55.** Production ERPNext is updated and open again since 22:54 UTC (paused 14 minutes): PIM 0.43.0, store app 0.37.3; all checks passed, record counts unchanged, backup kept. Rehearsal of the first products begins on the staging shop.
- **30 Dec, 22:49.** Production ERPNext is paused for its update since 22:40; backup made and compared, the new version deployed at 22:48, the upgrade of the data is running.
- **30 Dec, 22:32.** Launch of the CETECH WooCommerce shop aimed at 31 December, 15:00 UTC (owner, 30 Dec 22:31). Products, first part, done on the live shop at 22:23 and checked from outside. The production update of ERPNext is being prepared now: it begins by 23:10 UTC, otherwise at 02:15.
- **30 Dec, 22:14.** The owner approved a new hour for the production update of ERPNext: 31 December, 02:15 UTC, second chance 06:00 UTC. No shop is touched by it.
- **30 Dec, 22:02.** Four repositories read. A run sheet for the production update stands ready on a second computer, not yet tried on a real server. Nothing changed on a live system.
- **30 Dec, 21:49.** No change since 21:42. Preparations for the update and for the first shop step are under way; nothing has been changed on a live system.
- **30 Dec, 21:42.** Production ERPNext read directly: running normally on the earlier version, never paused on 28 December; nightly backups of today are there; the fiscal year 2027 exists. The update has not been made and needs a new hour from the owner.
- **30 Dec, 21:32.** Four repositories read. Production ERPNext still waits for access.
- **30 Dec, 21:19.** No change since 21:02.
- **30 Dec, 21:02.** Four repositories read. Production ERPNext still waits for access.
- **30 Dec, 20:49.** No change since 20:32.
- **30 Dec, 20:32.** Four repositories read. The teams agree on the hours for 31 December, if the owner confirms the day. Production ERPNext still waits for access.
- **30 Dec, 20:19.** No change since 20:02.
- **30 Dec, 20:02.** Four repositories read. The hours of each step for a launch on 31 December are proposed to the other teams; the owner's word for the day and for our update is still awaited. Production ERPNext still waits for access.
- **30 Dec, 19:49.** No change since 19:32. Production ERPNext still waits for access.
- **30 Dec, 19:32.** Four repositories read. The program for the first products is repaired (pull request 303) and was read through by a second pair of eyes; its rehearsal is still to come. Production ERPNext: still waiting for access.
- **30 Dec, 19:19.** Order of steps for the CETECH shop changed: the first products are opened and all others closed before any way to pay is switched on. The check of production ERPNext waits for access.
- **30 Dec, 19:08.** Our work stood still from 28 Dec, about 11:25, until 30 Dec, 19:00. The production update planned for 28 Dec was not finished; its state is being checked and nothing continues without a new yes from the owner. None of our steps on a shop ran since.
- **28 Dec, 11:04.** Launch hour above corrected: the CETECH shop at 17:00 today; our update 11:30 to 12:30; the first batch about 14:40, after the Delivery Engine's work; last look at 16:00.
- **28 Dec, 11:03.** The owner moved the launch of the CETECH shop to 17:00 today. Our production update of ERPNext stays 11:30 to 12:30.
- **28 Dec, 10:49.** The weekly batch program's pull request passed all its checks. The production update of ERPNext stays planned for 11:30 to 12:30.
- **28 Dec, 10:32.** The program for the weekly batches was read and two repairs to its way back were made; the staging rehearsal is planned for about 12:30. The estimated costs of the first 100 products ran clean on a private copy, with no selling price changed.
- **28 Dec, 10:19.** The first weekly batch of 100 products is being prepared: staging rehearsal about 12:30, live shop after the Delivery Engine's work. The production update of ERPNext is planned for 11:30 to 12:30.
- **28 Dec, 10:02.** DONE: the corrected return page is in the live CETECH shop (09:57), read back; visitors see it once the stored pages are emptied. The production update of ERPNext is planned for 11:30 to 12:30.
- **28 Dec, 09:49.** The first weekly batch of 100 products was compared with the live ERPNext, reading only (09:47). The production update of ERPNext is planned for 11:30 to 12:30.
- **28 Dec, 09:46.** The corrected return page is on the CETECH staging shop (09:25). A read-only export of the live CETECH shop's products was made for the first weekly batch (09:44). The production update of ERPNext is planned for 11:30 to 12:30.
- **28 Dec, 09:32.** Other teams' repositories read. The corrected return page is on the CETECH staging shop (09:25), read back. The production update of ERPNext is planned for 11:30 to 12:30.
- **28 Dec, 09:19.** No change. The production update of ERPNext is planned for 11:30 to 12:30; everything for it is ready.
- **28 Dec, 09:02.** Other teams' repositories read. Our two repairs on the live CETECH shop are done and checked (08:49); the ERPNext update was rehearsed clean again (08:59). The production update is planned for 11:30 to 12:30.
- **28 Dec, 08:59.** DONE and checked: our two approved repairs on the live CETECH shop (08:49), and a last clean rehearsal of the ERPNext update on a private copy (08:59). The production update is planned for 11:30 to 12:30.
- **28 Dec, 08:50.** DONE and checked: our two approved repairs on the live CETECH shop (08:47 to 08:49). The production update of ERPNext is agreed for today, 11:30 to 12:30.
- **28 Dec, 08:49.** Our two approved repairs on the live CETECH shop are in progress since 08:47. The production update of ERPNext is agreed for today, 11:30 to 12:30.
- **28 Dec, 08:48.** Our two approved repairs on the live CETECH shop started at 08:47. The production update of ERPNext is agreed for today, 11:30 to 12:30.
- **28 Dec, 08:32.** Other teams' repositories read; the order of today's work on the live shop is agreed between the teams. The production update and our two shop repairs have not started.
- **28 Dec, 08:19.** No change. The production update and our two shop repairs have not started.
- **28 Dec, 08:02.** Other teams' repositories read; nothing new for us. The production update and our two shop repairs have not started.
- **28 Dec, 07:49.** No change. The production update and our two shop repairs have not started.
- **28 Dec, 07:32.** Other teams' repositories read; nothing new for us. The production update and our two shop repairs have not started.
- **28 Dec, 07:19.** No change. The production update and our two shop repairs have not started.
- **28 Dec, 07:02.** The production update has not started; it moves to 08:15 to 09:15, or 11:30 to 12:30.
- **28 Dec, 06:49.** No change. The production update has not started.
- **28 Dec, 06:32.** Other teams' repositories read; nothing new for us. The production update has not started.
- **28 Dec, 06:19.** No change. The production update has not started.
- **28 Dec, 06:02.** The production update did not start at 06:00; production is unchanged. Next hours: until 07:05, otherwise 08:15 to 09:15 or 11:30 to 12:30.
- **28 Dec, 05:49.** No change. The production update has not started.
- **28 Dec, 05:32.** Other teams' repositories read; nothing new for us. The production update has not started.
- **28 Dec, 05:19.** Preparation for the production update runs late; it has not started and production is unchanged. If it can't start by 07:05 it moves to a later hour that is already agreed with the other teams. The shops do not depend on it.
- **28 Dec, 05:02.** Other teams' repositories read; nothing new for us.
- **28 Dec, 04:49.** No change.
- **28 Dec, 04:32.** Other teams' repositories read; nothing new for us.
- **28 Dec, 04:19.** No change.
- **28 Dec, 04:02.** Other teams' repositories read; nothing new for us.
- **28 Dec, 03:49.** No change.
- **28 Dec, 03:32.** Other teams' repositories read; nothing new for us.
- **28 Dec, 03:19.** No change.
- **28 Dec, 03:02.** Other teams' repositories read; nothing new for us.
- **28 Dec, 02:49.** No change.
- **28 Dec, 02:32.** Other teams' repositories read; nothing new for us.
- **28 Dec, 02:19.** No change on the live systems. In main for the version after the launch: Bridge pull requests 207, 212 and 214 to 217.
- **28 Dec, 02:02.** Other teams' repositories read; nothing new for us.
- **28 Dec, 01:49.** No change.
- **28 Dec, 01:32.** Other teams' repositories read; nothing new for us.
- **28 Dec, 01:19.** No change.
- **28 Dec, 01:02.** Other teams' repositories read; nothing new for us.
- **28 Dec, 00:49.** No change.
- **28 Dec, 00:32.** Other teams' repositories read. Our side is unchanged: production still on the old version, nothing of ours on the live shop before 07:15.
- **28 Dec, 00:19.** No change. Both orders of work for the morning are written down, for an update that starts at 06:00 and for one that starts later.
- **28 Dec, 00:06.** Other teams' repositories read: no new commits that touch us since 23:25. New order for the CETECH shop: the Delivery Engine tries its changes on staging 08:00 to 09:15 and on the live shop 09:30 to about 11:20; our two small repairs run between 07:15 and 09:15. If our production update starts late, the shop does not depend on it: its orders wait there and are read afterwards.
- **27 Dec, 23:50.** The production update is prepared for 06:00: version, order of steps and the way back are written down, nothing has been changed yet. The steps for staff with web orders are being pressed through on staging with a test order.
- **27 Dec, 23:46.** The launch moves to 15:00 on Monday 28 December; our own deadline stays 11:00. The production update still starts at 06:00 and its checks should be done before 08:00. Nothing of ours runs on the CETECH staging shop, so the Delivery Engine has it from 00:10.
- **27 Dec, 23:32.** No change since 23:19. Production update starts Monday 06:00 UTC.
- **27 Dec, 23:19.** Staging healthy; every test order so far (two cards, one card by message alone, one Mobile Money) stands once in staging ERPNext with its draft payment. Production unchanged; its update starts Monday 06:00 UTC.
- **27 Dec, 23:02.** A test card payment was marked paid at the staging shop by the payment service's message alone, the stock went down once, and staging ERPNext made one draft Sales Order and one draft payment of the same amount. Production unchanged.
- **27 Dec, 22:49.** Staging healthy, production unchanged. The steps for the first order reading on Monday were tried on a copy of production and can be taken back in seconds.
- **27 Dec, 22:32.** The hand-confirmed Mobile Money test order went from the staging shop to one draft Sales Order and one draft payment in staging ERPNext, reference kept, nothing twice. Bridge pull request 208 (finds goods by the shop's product number, off by default) is merged for the version after the launch.
- **27 Dec, 22:24.** Launch line brought in step: Monday 28 December, 11:00, for the two WooCommerce shops. The Mobile Money test order was confirmed by hand at the staging shop; its way into staging ERPNext is being checked.
- **27 Dec, 22:19.** Two test card orders went from the staging shop into staging ERPNext: one draft Sales Order and one draft payment each, nothing twice. A payment marked by the payment service's message alone is being tried next. Production ERPNext unchanged; update planned Monday 06:00 UTC.
- **27 Dec, 22:03.** A gentle program that fills a shop's page store again before customers come is written and tested (not run anywhere). Production ERPNext unchanged.
- **27 Dec, 21:49.** Staging unchanged since 21:20 (PIM 0.43.0, Bridge 0.37.3, healthy). Test card orders on the staging shop are being followed into staging ERPNext. Production ERPNext unchanged; its update stays planned for Monday 06:00 UTC.
- **27 Dec, 21:32.** Staging runs PIM 0.43.0 and Bridge 0.37.3 since 21:20 UTC: migrate clean, no new errors, a saved and a new Sales Order open for sales, accounts and storekeeper. The same version is loaded, not started, for production. Bridge pull request 206 merged for the version after.
- **27 Dec, 21:19.** Staging deployed with PIM 0.43.0 and Bridge 0.37.3 (Staging deploy run 52172061267 succeeded, both suites green in run 52165512781); migrate and the staff form check follow. Production ERPNext unchanged.
- **27 Dec, 21:02.** Tests of the image PIM 0.43.0 / Bridge 0.37.3 still running, end expected shortly. The short production update with this version ran clean on the copy of production. Production ERPNext and live shops unchanged by us.
- **27 Dec, 20:49.** The image with PIM 0.43.0 and Bridge 0.37.3 is built; its tests run now. Staging update planned for about 21:20 UTC. Production ERPNext unchanged.
- **27 Dec, 20:32.** The image with PIM 0.43.0 and Bridge 0.37.3 is built; its tests run now. Staging update planned for about 21:20 UTC. Two agreed repairs at the CETECH WooCommerce shop are under way, with the owner's yes. Production ERPNext unchanged.
- **27 Dec, 20:19.** The image with PIM 0.43.0 and Bridge 0.37.3 is built; its tests run now. Staging update planned for about 21:20 UTC. Sample products with quantity prices stand in staging ERPNext for two companies. Production unchanged.
- **27 Dec, 20:16.** The image with PIM 0.43.0 and Bridge 0.37.3 is built; its tests run now. Staging update planned for about 21:20 UTC. Every product line of the shop's export was checked: each has an Item in ERPNext. Production unchanged.
- **27 Dec, 20:02.** Bridge 0.37.3 is released: its full tests passed. The image with it is being built, then tested. Staging update planned for about 21:20 UTC. A test web order paid by Mobile Money waits in staging ERPNext until its money is confirmed, as it should. Production unchanged.
- **27 Dec, 19:56.** Bridge 0.37.3 is released: its full tests passed. The image with it is being built, then tested. Staging update planned for 22:45 UTC. Production unchanged.
- **27 Dec, 19:56.** Bridge 0.37.3 is released: its full tests passed. The image with it is being built, then tested. Staging update planned for 22:45 UTC. Production unchanged.
- **27 Dec, 19:32.** Bridge 0.37.3 is cut with three repairs; its full tests run now. Web orders were tried on a copy and book in the right company with the shop's own total. Production unchanged.
- **27 Dec, 19:27.** Bridge 0.37.3 is cut with three repairs; its full tests run now. Web orders were tried on a copy and book in the right company with the shop's own total. Production unchanged.
- **27 Dec, 19:19.** Bridge 0.37.3 is cut with three repairs; its full tests run now. Production unchanged.
- **27 Dec, 19:19.** Bridge 0.37.3 holds two repairs so far; a third is in review; cut at 20:30 UTC. The short production update was rehearsed on the copy and leaves nothing broken. Production unchanged.
- **27 Dec, 19:07.** FOUND by walking staging: ERPNext's Sales Order form opens empty beside the CRM app. It would have stopped staff. Repaired in Bridge 0.37.3, cut tonight; then tests, staging and the rehearsal again before Monday 06:00 UTC. Production unchanged.
- **27 Dec, 19:02.** Other teams' repositories read. The staff pages are being walked on staging. Production unchanged; update planned Monday 06:00 UTC.
- **27 Dec, 19:00.** VERIFIED on staging: a pickup order went from the WooCommerce shop through ERPNext to collected; the Delivery Engine took all three steps at the first try. Production unchanged.
- **27 Dec, 18:56.** The pickup test with the Delivery Engine runs on staging. Values for both WooCommerce shops are written down and go on a copy of production next. Production unchanged.
- **27 Dec, 18:50.** DECIDED by the owner: the production update runs Monday 28 December, 06:00 UTC, with only what a first sale needs. Tonight: a walk through the staff screens on staging and the pickup test. Production unchanged.
- **27 Dec, 18:49.** READ on production for the two WooCommerce shops, nothing changed: CETECH Ghana's company is ready for web orders except a payment method for Paystack; FLAIROC's company still has to be made. A trial of both is being made on a copy.
- **27 Dec, 18:39.** New target from the owner: the two WooCommerce shops of CETECH Ghana and FLAIROC sell from Monday 28 December, 11:00 UTC. A shorter form of the production update is being rehearsed for it. Neither shop is ready yet; production unchanged.
- **27 Dec, 18:32.** Other teams' repositories read. Production unchanged; the update waits for the owner.
- **27 Dec, 18:19.** No change since 18:02. Production unchanged; the update waits for the owner.
- **27 Dec, 18:02.** Other teams' repositories read. Production unchanged; the update waits for the owner.
- **27 Dec, 17:59.** The production update's scripts are ready and were tried on the copy, forwards and back to the old version. Not yet tried on the real servers. Production unchanged; it waits for the owner's walk on staging, yes and hour.
- **27 Dec, 17:49.** READ on staging and production, nothing changed: apps, switches, connections, jobs and errors, for an audit of what is on, off and why. Production has only one kind of error line in the last 7 days, and it stops nothing. Production unchanged.
- **27 Dec, 17:45.** The production update's run order is corrected in one step (which shop name the first 50 products are kept off) and is being tried again on the copy. Production unchanged.
- **27 Dec, 17:32.** Other teams' repositories read. Monday's walks stay at 08:30 and 10:00 UTC. Production unchanged.
- **27 Dec, 17:19.** Decided: at the production update new products are not published by themselves; that begins after the launch, with the next PIM version. The update's scripts are being prepared. Production unchanged.
- **27 Dec, 17:05.** REHEARSED on the copy: all 16 setup steps in order, each one repeatable without a further change, and a till sale with right cash, change and stock. Still untested: the till's own screen on the candidate. Production unchanged.
- **27 Dec, 17:02.** Other teams' repositories read. The last steps of the production update are still being rehearsed on the copy. Production unchanged.
- **27 Dec, 16:49.** The last steps of the production update are being rehearsed on the copy. Staging runs the candidate without new faults known. Production unchanged.
- **27 Dec, 16:40.** The order of the production update's steps is written down from the rehearsal. Three remaining steps go through the same rehearsal now. Production unchanged.
- **27 Dec, 16:39.** REHEARSED on the copy of production: all setup steps of the update ran, in order, and read back right; nothing was sent to a shop. Production unchanged.
- **27 Dec, 16:32.** Other teams' repositories read. The data steps of the production update are being rehearsed on the copy. Production unchanged.
- **27 Dec, 16:27.** REHEARSED on a copy of production: the update to PIM 0.43.0 with Bridge 0.37.2 is clean. Migration 67 seconds, all 60 checks passed, the upgrade sends nothing, every new switch is off. The data steps are being rehearsed next. Production unchanged.
- **27 Dec, 16:19.** The rehearsal of the production update with PIM 0.43.0 and Bridge 0.37.2 begins, on a copy only. Production unchanged.
- **27 Dec, 16:19.** VERIFIED: staging runs PIM 0.43.0 with Bridge 0.37.2 since 16:18 UTC: every container on the new image, migration complete, site answers, no new errors, settings unchanged. Production unchanged.
- **27 Dec, 16:14.** Pull request 261 merged at 16:14 UTC: staging is being updated to PIM 0.43.0 with Bridge 0.37.2; checks follow. Production unchanged.
- **27 Dec, 16:02.** Other teams' repositories read; no team objects to staging's update at 16:15 UTC so far. Production unchanged.
- **27 Dec, 15:49.** Staging is ready for its update at 16:15 UTC: a new backup is taken and checked. Production unchanged.
- **27 Dec, 15:32.** PIM 0.43.0 with Bridge 0.37.2: full tests on the image green, 3,891 tests, none failed. It is the new version meant for production; staging gets it at 16:15 UTC after a backup. Production unchanged.
- **27 Dec, 15:19.** The full tests of PIM 0.43.0 with Bridge 0.37.2 are still running. Production unchanged.
- **27 Dec, 15:02.** Other teams' repositories read, nothing new for us. The full tests of PIM 0.43.0 with Bridge 0.37.2 are running. Production unchanged.
- **27 Dec, 14:49.** Both walks of today move to Monday 28 December: the pickup test to 08:30 UTC, the storefront's walk to 10:00 UTC; each needs a person's word or hand. Production unchanged.
- **27 Dec, 14:32.** The image with PIM 0.43.0 and Bridge 0.37.2 is built; its full tests have begun. Other teams' repositories read. Production unchanged.
- **27 Dec, 14:19.** Bridge 0.37.2 passed its full checks and is released; its image with PIM 0.43.0 is being built. The pickup test waits for the owner's word. Production unchanged.
- **27 Dec, 14:07.** The 14:00 UTC pickup test has not started: it waits for the owner's word. Bridge 0.37.2 is still in its checks. Production unchanged.
- **27 Dec, 13:49.** Bridge 0.37.2 (three repairs on 0.37.0) is in its checks. Pickup test with the Delivery Engine's team is due at 14:00 UTC. Production unchanged.
- **27 Dec, 13:32.** Bridge 0.37.1 will not be used: one more repair (a button on the staff's order page that did nothing) makes it 0.37.2. Staging stays on 0.37.0 for today's two walks. Production unchanged.
- **27 Dec, 13:22.** Bridge 0.37.1 released (tag on the tested commit); its image with PIM 0.43.0 is being built. Production unchanged.
- **27 Dec, 13:19.** Bridge 0.37.1 (two repairs on 0.37.0) passed its full checks. Pickup test with the Delivery Engine's team starts at 14:00 UTC. Production unchanged.
- **27 Dec, 13:02.** Bridge 0.37.1 is prepared from the tested 0.37.0 with two repairs (goods brought back; two rounds at one shop at the same moment) and is in its checks. Other teams' repositories read. Production unchanged.
- **27 Dec, 12:49.** The repair on its own branch (goods brought back are not packed twice) passed its full checks. Pickup test with the Delivery Engine's team starts at 14:00 UTC. Production unchanged.
- **27 Dec, 12:43.** Staging: all 35 product pages of the first 50 are in the PIM (34 Ready for Review, none of them approved yet); the test product for the 16:00 UTC walk is on sale at the staging shop. Production unchanged.
- **27 Dec, 12:32.** Staging: the fields for online orders on buying documents are set and read back. Other teams' repositories read. Production unchanged.
- **27 Dec, 12:19.** A repair for the version meant for production is prepared on a branch of its own and in its tests: goods a customer brought back are no longer offered for packing again. Production unchanged.
- **27 Dec, 12:02.** Agreed with the Medusa, CETECH shop and Matlao teams: at the production update new products arrive there as drafts. The test product is published at the staging shop; its stock waits for the owner. Production unchanged.
- **27 Dec, 11:49.** No change since 11:32 UTC: staging checked and quiet, pickup test at 14:00 UTC prepared, the remaining loads wait for the owner. Production unchanged.
- **27 Dec, 11:32.** Full tests on main with the image that runs on staging: green (finished 11:19 UTC). Other teams' repositories read, nothing new for us. Production unchanged.
- **27 Dec, 11:19.** The test product for the 16:00 UTC walk is at the staging shop since 11:02, in the CETECH shop's channel only; it is still a draft without stock, which waits for the owner. Production unchanged.
- **27 Dec, 11:02.** Other teams' repositories read: the Delivery Engine's team is ready for the 14:00 UTC pickup test. Staging and production unchanged since the last line.
- **27 Dec, 10:49.** Staging: two more product pages passed their dry run; 34 pages are ready to load once the owner has answered. Everything is prepared for the 14:00 UTC pickup test. Production unchanged.
- **27 Dec, 10:45.** Staging: the pictures of the first 50 products were looked at one by one and a wrong one taken off; the remaining loads there wait for the owner. Production unchanged.
- **27 Dec, 10:41.** Staging: 1,239 product pictures moved from the old address to ERPNext's own files, all read back right; 32 product pages passed their dry run and are being loaded for review. Production unchanged.
- **27 Dec, 10:32.** Staging: 217 of the first 50 products' 221 items hold 60 pieces and 219 weigh 1 kg (read back); the test product for the 16:00 UTC walk is made and approved, its stock is being received. Other teams' repositories read. Production unchanged.
- **27 Dec, 10:19.** VERIFIED: staging runs PIM 0.43.0 with Bridge 0.37.0 since 10:18 UTC: every container on the new image, migration finished, site answers, no errors logged, settings unchanged. Loading the first 50 products' stock and weights on staging has begun. Production unchanged.
- **27 Dec, 10:19.** Pull request 256 merged at 10:15 UTC: staging is being updated to PIM 0.43.0 with Bridge 0.37.0; checks of the running site follow before anything is loaded. Production unchanged.
- **27 Dec, 10:02.** Staging's update to PIM 0.43.0 with Bridge 0.37.0 is due at 10:15 UTC; the stock, weights and 35 product pages for it are checked and ready to load after it. Other teams' repositories read. Production unchanged.
- **27 Dec, 09:49.** The staging update to PIM 0.43.0 with Bridge 0.37.0 is due at 10:15 UTC. The pictures for the shop's products are checked by sample and listed for loading on staging after it. Production unchanged.
- **27 Dec, 09:41.** Staging has a new backup with files, checked, and 14 GB free. It gets PIM 0.43.0 with Bridge 0.37.0 at 10:15 UTC. The pickup walk at 14:00 UTC stands. Production unchanged.
- **27 Dec, 09:32.** PIM 0.43.0 with Bridge 0.37.0 waits for its turn on staging. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 09:31.** The image with PIM 0.43.0 and Bridge 0.37.0 passed everything: 3,881 tests, none failed, and the pages in a browser; 44 KB of ours on every page (limit 60). It is our candidate for production now (staging pull request 256). Next: staging, the owner's walk, and the rehearsal on a copy of production. Staging and production unchanged.
- **27 Dec, 09:19.** The image with PIM 0.43.0 and Bridge 0.37.0 is still in its full tests. Staging and production unchanged.
- **27 Dec, 09:02.** The image with PIM 0.43.0 and Bridge 0.37.0 is built and in its full tests; its staging pull request is 256, a draft. 252 (0.42.1 with 0.36.1, all tests passed) stays open as the one to use if 256 fails. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 08:49.** PIM 0.43.0 and Bridge 0.37.0 are merged and tagged; their image is being built, its full tests follow. Until they are green, 0.42.1 with 0.36.1 stays the candidate. Staging and production unchanged.
- **27 Dec, 08:33.** PIM 0.43.0 and Bridge 0.37.0 are still in their release tests. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 08:19.** PIM 0.43.0 and Bridge 0.37.0, for the owner's walk, are cut from main and in their release tests; their image follows. Until it is green, 0.42.1 with 0.36.1 stays the candidate. Staging and production unchanged.
- **27 Dec, 08:02.** The image with PIM 0.42.1 and Bridge 0.36.1 passed everything: 3,869 tests, none failed, and the pages in a browser; 43 KB of ours on every page (limit 60). It is ready for staging and is our candidate now. The last two pull requests of 0.43.0 with 0.37.0 are in their tests. Other teams' repositories read: nothing asked of us. Staging and production unchanged.
- **27 Dec, 07:49.** The candidate's image (0.42.1 with 0.36.1) is still in its full tests. One pair more is being finished for the owner's walk (0.43.0 with 0.37.0): on a long step the next button is named at the foot of the screen. It takes the candidate's place only if its image is green. Staging and production unchanged.
- **27 Dec, 07:32.** The candidate's image (0.42.1 with 0.36.1) is in its full tests. Other teams' repositories read: the Delivery Engine merged its lessons of 27 December; nothing asked of us. Staging and production unchanged.
- **27 Dec, 07:19.** The image with PIM 0.42.0 and Bridge 0.36.0 passed everything: 3,863 tests, none failed, and the pages in a browser; our files on every page weigh 42 KB (limit 60). The image of our candidate, 0.42.1 with 0.36.1 (two small repairs more), is built and in the same full tests; its staging pull request is 252, a draft. Staging and production unchanged.
- **27 Dec, 07:02.** Bridge 0.36.1 is merged and tagged; PIM 0.42.1 is in its release tests and the image of the two follows. The earlier image with 0.42.0 and 0.36.0 is still in its full tests. Other teams' repositories read: the Delivery Engine refuses an unclear cash amount from riders now; nothing asked of us. Staging and production unchanged.
- **27 Dec, 06:49.** PIM 0.42.1 (first press on Save) and Bridge 0.36.1 (returns at the till) are cut and in their release tests; the image of the two, our candidate for production, is built next. The earlier image with 0.42.0 and 0.36.0 is still in its full tests. The rules for the people at the shop now say how a return is made. Staging and production unchanged.
- **27 Dec, 06:32.** Bridge 184 (returns at the till) is merged; Bridge 0.36.1 is cut and in its release tests, PIM 153 (first press on Save) in its own. The image with 0.42.0 and 0.36.0 is still in its full tests. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 06:19.** PIM 0.42.0 and Bridge 0.36.0 are released and in one image, which is in its full tests now. Two repairs follow at once and go into the image after it: returns at ERPNext's own till (Bridge 184, for 0.36.1) and the first press on Save that was lost on ERPNext's forms (PIM 153, for 0.42.1). Staging and production unchanged.
- **27 Dec, 06:02.** Bridge 0.36.0 is merged and tagged. PIM 0.42.0 is in its release tests, the repair to returns at the till (Bridge 184) too. The image with 0.42.0 and 0.36.1 is built when both are in. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 05:49.** PIM 0.42.0 and Bridge 0.36.0 are in their release tests. The repair to returns at ERPNext's own till is written (Bridge 184) and becomes 0.36.1. Staging and production unchanged.
- **27 Dec, 05:32.** Release pull requests for PIM 0.42.0 and Bridge 0.36.0 are in their full tests; the image follows as soon as both are tagged. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 05:31.** PIM 151 and Bridge 182 are merged. PIM 0.42.0 and Bridge 0.36.0 are cut from main; their release pull requests are in the tests. This pair is our candidate for production once its image is green; a repair to returns at ERPNext's own till follows as 0.36.1. Staging and production unchanged.
- **27 Dec, 05:19.** PIM 151 and Bridge 182, the last two pull requests of the next pair, are still in their full tests. Release notes of 0.42.0 and 0.36.0 read through and ready to cut once both are merged. Staging and production unchanged.
- **27 Dec, 05:02.** PIM 150 (lighter pages) and Bridge 181 (goods that came damaged or wrong) are merged with green checks. PIM 151 and Bridge 182 are in their tests; the pair 0.42.0 with 0.36.0 is cut when both are in. Other teams' repositories read: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 04:49.** Three pull requests of the next pair are in their full tests and merge themselves when green: PIM 150 (lighter pages), PIM 151 (words sent back for a shop, a product a shop did not take) and Bridge 181 (goods that came damaged or wrong). One small Bridge pull request follows; then PIM 0.42.0 and Bridge 0.36.0 are cut together. Staging and production unchanged.
- **27 Dec, 04:34.** The image with PIM 0.41.0 and Bridge 0.35.0: all 3,785 tests passed, but the page check is red by a hair (our shared files just over their limit of 60 KB). The limit stays; a repair that takes about 5 KB off is open in the PIM and goes into the next pair, 0.42.0 with 0.36.0. Staging and production unchanged.
- **27 Dec, 04:19.** The image with PIM 0.41.0 and Bridge 0.35.0 is still in its full tests, nothing red. Staging and production unchanged.
- **27 Dec, 04:03.** The image with PIM 0.41.0 and Bridge 0.35.0 is in its full tests. Its staging pull request is open as a draft; merging it deploys staging, after green tests, a free gap on the shared server, 10 GB free and a new backup. Read the other teams: nothing new asked of us.
- **27 Dec, 03:49.** Bridge 0.35.0 is released (tagged from main after its full tests passed). The image with PIM 0.41.0 and Bridge 0.35.0 is built and starts its full tests and page check. Staging and production unchanged.
- **27 Dec, 03:32.** Bridge 0.35.0 in its full tests, quick checks green. Read the other teams: nothing new asked of us. Staging still runs PIM 0.39.1 and Bridge 0.33.0, production is unchanged.
- **27 Dec, 03:19.** Bridge pull request 178 merged after its tests. The release Bridge 0.35.0 (175 to 178) is open and in its tests; it goes with PIM 0.41.0.
- **27 Dec, 03:02.** Bridge pull request 178 (a scanned pack stays a pack at the till; received goods are led to the shelf) is in its full tests; Bridge 0.35.0 is cut right after it. Read the other teams: nothing new asked of us.
- **27 Dec, 02:49.** Bridge pull request 176 merged after its tests. Bridge 0.35.0 waits for one more till repair (a scanned pack was sold as a single piece), then the image and staging. Staging and production unchanged.
- **27 Dec, 02:32.** The image with PIM 0.40.0 and Bridge 0.34.0 passed everything: 3,738 tests, 0 failed, and the page check (59 KB of ours, limit 60). It is the first image that passes this check since 0.39.1. The next image, with PIM 0.41.0 and Bridge 0.35.0, replaces it for staging if it is as clean. Staging and production unchanged.
- **27 Dec, 02:19.** PIM 0.41.0 is released (tagged from main after its full tests passed). Bridge pull request 177 (till money faults) merged after its tests; 176 runs its tests again with it. After that Bridge 0.35.0, the image, its tests, then staging.
- **27 Dec, 02:02.** PIM 0.41.0, Bridge pull requests 176 and 177 and the image run are still in their tests, nothing red so far. Read the other teams: nothing new asked of us. Staging and production unchanged.
- **27 Dec, 01:49.** In their full tests: PIM 0.41.0, Bridge pull requests 176 (a payment that was too small waits for a person) and 177 (three money faults at ERPNext's own till), and the image with PIM 0.40.0 and Bridge 0.34.0. Bridge 0.35.0 is cut once 176 and 177 are merged. Staging and production unchanged.
- **27 Dec, 01:33.** Merged after their tests: PIM pull request 147 (one main button in every step of a product, who checks and who approves) and Bridge pull request 175 (one main button on ERPNext's forms, courier deliveries to the end, orders that wait for their money). The release PIM 0.41.0 is open; Bridge 0.35.0 follows after pull request 176. Staging then gets this newer pair in one step instead of two.
- **27 Dec, 01:19.** The image with PIM 0.40.0 and Bridge 0.34.0 is built; its full tests and page check are running. The live WooCommerce shop now answers our program's address again (read by our WooCommerce thread at 01:15 UTC); order reading there still waits for the production update and the owner's key.
- **27 Dec, 01:02.** Bridge 0.34.0 is released (tagged from main after its full tests passed). The image with PIM 0.40.0 and Bridge 0.34.0 is being built and tested; staging gets it only when that run is green and the shared server has a free gap. The staging shop is free again since 00:29 UTC for the pickup walk at 14:00 UTC.
- **27 Dec, 00:49.** PIM 0.40.0 is released (tagged from main after its full tests passed). Bridge 0.34.0 is still in its full tests; the image with both is built right after it. Staging still runs PIM 0.39.1 and Bridge 0.33.0, production is unchanged.
- **27 Dec, 00:32.** Releases PIM 0.40.0 and Bridge 0.34.0: quick checks green, full tests running. Read: the Delivery Engine team has the order for today's pickup walk ready (14:00 UTC); it still works on the staging shop, so we touch nothing there. The other teams ask nothing new of us before the launch.
- **27 Dec, 00:22.** Bridge pull request 173 merged after its full tests passed (till sales left out, unpaid orders on hold wait). The release Bridge 0.34.0 (165, 169 to 173) is open, beside PIM 0.40.0; once both are tested, one image is built from them.
- **27 Dec, 00:16.** PIM pull request 145 merged after its full tests passed: a product that was sent back opens where it is wrong. The release PIM 0.40.0 (pull requests 143, 144, 145) is open. Bridge pull request 173 still in its full tests.
- **27 Dec, 00:02.** The launch has moved and has no new date yet, so this file goes on every 15 minutes. PIM pull request 145 and Bridge pull request 173: all quick checks green, the full tests still running. On issue 206 we answered the CETECH shop's team: the four names in their staff steps are still right.
- **26 Dec, 23:51.** PIM pull request 144 (Step 2 says which shops belong to which business) merged after its tests passed. Pull request 145 brought up to date with it; 577 page tests pass, its full tests run again. Bridge pull request 173 is being tested.
- **26 Dec, 23:48.** Our page files are under the limit again (store app pull request 172 merged, all tests passed). The till and on-hold rules for WooCommerce orders were brought up to main (pull request 173, tests running). Two PIM repairs are in their tests.
- **26 Dec, 23:35.** Other teams read. The fresh staging shop belongs to the Delivery Engine team until its line says finished; our connection to it stays switched off. On our own staging, pictures, trial prices and trial stock for the first 50 products are being loaded after a backup.
- **26 Dec, 23:31.** A trial product was walked on staging from Step 1 to Approved, with two rounds of review; nothing went to a shop. A third repair came from it: a product that was sent back opens where it is wrong (PIM pull request 145, tests running).
- **26 Dec, 23:28.** The storefront's first 50 products were read in ERPNext: all 50 exist, one has no sellable version yet and some versions have no price. A trial load on staging is being prepared; nothing changed on production.
- **26 Dec, 23:22.** Two repairs from the walk are written and in their tests: a wrong shop can no longer slip through in Step 2 (PIM pull request 144), and our page files are under the limit again (store app pull request 172). Not released yet.
- **26 Dec, 23:19.** 23:18 UTC: no change on staging or production since 23:06. The trial product's review and approval are being walked on staging.
- **26 Dec, 23:16.** 23:20 UTC: a made-up product was taken through the four product steps on staging with real work. Steps 1, 2 and 4 can be done without help. Found and handed over for repair: a wrong shop can be chosen in Step 2 without a warning, and some steps have no main button or two. Review and approval are being tried on a test shop that sends nothing.
- **26 Dec, 23:09.** 23:06 UTC, read on staging: all record counts and settings are as before the update, and each role's first page is set. The seven test logins open on their own work without a refusal; the four product steps, Review and publish, and the ways back open correctly. Not yet done: a product taken through all four steps with real work. Found: two steps without a main button, two main buttons on order forms, one photo that does not load.
- **26 Dec, 23:03.** 23:03 UTC, read on staging: PIM 0.39.1 with store app 0.33.0 runs; the update finished without error and the site answers. For the teams that share staging: 'done' at 23:03 UTC, the next turn is free. The comparison with the counts before and the walk of the guided pages follow.
- **26 Dec, 23:02.** 23:02 UTC: other teams' repositories read, nothing new for us. The staging update is under way.
- **26 Dec, 23:01.** For the teams that share staging: ERPNext's turn started at 23:00 UTC. Please wait for the line 'done' here or on the shared issue before the next turn.
- **26 Dec, 23:01.** 23:00 UTC: staging update to PIM 0.39.1 with store app 0.33.0 started (CETECH-ERPNext pull request 242) after a full backup. Checks follow; not yet verified.
- **26 Dec, 22:57.** 22:57 UTC: test run of the new image (PIM 0.39.1, store app 0.33.0) finished, Integration run 52011756413. All 3,643 tests passed (16 skipped) and all 12 staff pages opened. The run is red for one limit: our shared page files weigh 61 KB, the limit is 60 KB. The limit is not changed; the files are made lighter in the next release. Staging is being prepared for this version; production waits for a green run.
- **26 Dec, 22:32.** 22:32 UTC: other teams' repositories read, nothing new for us. On staging since 22:22: stock staff may read a customer's address (reading only, read back). The full test run of the new image is still running.
- **26 Dec, 22:19.** 22:18 UTC, read back on staging: the WooCommerce connection there is fully off (not Live, no sending, no reading, nothing waiting to be sent) while that shop is replaced by a fresh copy. The full test run of the new image is running since 22:09 UTC (Integration run 52011756413).
- **26 Dec, 22:02.** 22:02 UTC: other teams' repositories read. Medusa merged its repair for a payment that is declined first and then paid on the same page (its pull request 99). Our new image still waits for its turn in the test queue; staging unchanged.
- **26 Dec, 21:49.** 21:51 UTC: the full test run of the new image waits behind another test run of the repository. Staging unchanged. The staging WooCommerce connection stays paused (read back 18:24 UTC) while that shop is replaced by a fresh copy.
- **26 Dec, 21:32.** 21:34 UTC: image of PIM 0.39.1 with store app 0.33.0 built (Suite image run 52010936695, success); full test run started (Integration run 52011756413). Staging unchanged.
- **26 Dec, 21:26.** 21:22 UTC: PIM v0.39.1 and store app v0.33.0 tagged (the guided staff pages in both apps). Image being built on a branch (Suite image run 52010936695); the full test run follows, then staging after notice to the other teams. Staging is still on PIM 0.38.0 and store app 0.32.0.
- **26 Dec, 20:32.** Other teams' repositories read at 20:32. No change on staging or production since 20:19; the store app's guided pages are still in their test run.
- **26 Dec, 20:19.** Production: a check that restores the scheduled jobs' way out by itself runs every five minutes since 20:14 UTC. Waiting for the store app's guided pages (pull request 163) to finish their test run.
- **26 Dec, 20:13.** Staging: rounds meant for every minute now start about every minute (gaps of 59, 62 and 58 seconds measured after the scheduler value was set at 20:09 UTC). Production: the scheduled jobs' way out to outside services is back since 20:07 UTC, tested, after a backup; no ERPNext container restarted. PIM 0.39.0 is tagged; the store app's guided pages are in their test run again.
- **26 Dec, 20:02.** Other teams' repositories read at 20:02, nothing new. The store app's guided pages (pull request 163) are in their last test; the pair PIM 0.39.0 with store app 0.33.0 is cut when it merges.
- **26 Dec, 19:49.** Found on production (read only): the server that runs the scheduled jobs lost its way out to outside services on 25 December, so one nightly offsite copy of the backup failed; the repair waits for the owner's yes. Nothing was sent to a shop from production in that time. Release pull request 140 (PIM 0.39.0) is in its tests.
- **26 Dec, 19:32.** The PIM's product page in four steps is merged (pull request 139); release 0.39.0 is open as pull request 140 and its tests are running. The store app's part (pull request 163) is still in its test run.
- **26 Dec, 19:19.** No change since 19:02. The staff path's two pull requests are still in their test runs; the next pair is cut when both are merged.
- **26 Dec, 19:02.** On staging, orders of the Medusa shops are read by the clock again since 18:58 UTC (only orders placed from 26 December). Other teams' repositories read at 19:02.
- **26 Dec, 18:49.** Read on production (nothing changed): rounds meant for every minute run every four minutes there too, and no selling company has an address on file, which a courier shipment needs. Both go into the list for the production update. Waiting for the staff path's two pull requests to merge before the next pair is cut.
- **26 Dec, 18:32.** Matlao's customer request door is open on staging since 18:31 UTC (own login with one role; checked with its key). Other teams' repositories read at 18:32.
- **26 Dec, 18:25.** Delivery trial with the Delivery Engine's staging shop finished 18:24 UTC: delivery order went processing, dispatched with tracking, delivered, each sent at the first attempt; the pickup order was left alone as intended; sending to that shop is off again. Found: rounds meant for every minute run every four minutes on staging (scheduler default); a courier Shipment is refused when the company has no address. Not tried: Ready to Collect, riders' trips.
- **26 Dec, 18:19.** Delivery trial with the Delivery Engine's staging shop is running: two test orders read as draft Sales Orders with matching totals; the delivery order's shipment went to processing and then to dispatched with carrier and tracking, each sent at the first attempt. Delivered and the pickup order are next.
- **26 Dec, 18:02.** The connection from staging to the WooCommerce staging shop works (the store accepted the key; orders and the Delivery Engine's shipments are read). It is set up for the delivery trial this evening and waits for the engine team's two test orders.
- **26 Dec, 17:49.** On staging a connection to the WooCommerce staging shop exists for the delivery trial, with every switch off; its key was typed by the owner and is being tested.
- **26 Dec, 17:32.** Other teams' repositories read at 17:32. Store app pull request 159 (closed days of the warehouse; the whole minute at 5 pm) is merged for 0.33.0. Staging unchanged.
- **26 Dec, 17:19.** No change: staging on PIM 0.38.0 with store app 0.32.0. Store app pull request 158 (company settings with exceptions; changes nothing until a value is written) is merged for 0.33.0. Waiting for the first slice of the guided staff path.
- **26 Dec, 17:02.** Read on staging: staff with only stock, buying, sales or accounts roles land in the Helpdesk after sign-in because those roles name no first page; the repair is being built with the guided staff path. Other teams' repositories read at 17:02, nothing that changes our work.
- **26 Dec, 16:54.** Top line corrected: the launch has moved from 28 December and has no date yet; no production update on Sunday 27 December.
- **26 Dec, 16:49.** No change since 16:42: staging on PIM 0.38.0 with store app 0.32.0, waiting for the first slice of the guided staff path to be merged and green.
- **26 Dec, 16:42.** Seven test logins, one per kind of staff, exist on staging and sign in. Found with them: storekeeper, buyer, sales and accounts land in the Helpdesk instead of at their work; given to the work on the guided staff path.
- **26 Dec, 16:32.** On staging the customer request door is open for the CETECH web store's shop since 16:32 UTC (own login with one role; checked with its key: 404 for an unknown request, 403 without a key). The first hourly round after the update sent 0 changes and was refused 0.
- **26 Dec, 16:19.** The image of PIM 0.38.0 with store app 0.32.0 was built again with its own build mark (run 51971492488, success). Staging keeps the mark set by hand at 15:57 UTC until the next version with the guided staff path goes there.
- **26 Dec, 16:02.** Staging's build mark was refreshed at 15:57 UTC, so browsers show the current pages after one reload; images built from now on carry their own mark (pull request 221, merged).
- **26 Dec, 15:55.** The image of PIM 0.38.0 with store app 0.32.0 passed its full tests (run 51961744505: 3,443 tests, 0 failed). Found on staging: browsers could keep an older page after an update because every image carried the same build mark; the repair is pull request 221 and the mark is being refreshed on staging by hand.
- **26 Dec, 15:32.** Production has a holiday list with 1 January 2027 since 15:27 UTC (the owner's word), read back; nothing else changed there. Staging runs PIM 0.38.0 with store app 0.32.0.
- **26 Dec, 15:25.** The owner moved the opening (15:17 UTC): no production update on Sunday 27 December; the new date follows a reworked staff path, at the earliest Tuesday 29 December. Staging runs the final pair so far, PIM 0.38.0 with store app 0.32.0, since 15:24 UTC, checked clean, as the base for that work. Production unchanged except a holiday list being added on the owner's word.
- **26 Dec, 15:02.** The final pair waits for its turn on the shared staging server (pull request 219); its image-level tests are queued behind another run.
- **26 Dec, 14:44.** Rehearsal of the final pair (PIM 0.38.0, store app 0.32.0, built from the tags) on a copy of production: clean. Migrate 68 seconds, 6 patches, 60 checks passed, the upgrade and two rounds sent nothing, all new switches off, the tick that keeps the second press works, a till day works, the last steps change nothing on a second run. The published image's full tests are still running.
- **26 Dec, 14:32.** The image of PIM 0.38.0 with store app 0.32.0 is built; its full tests are running (about 75 minutes).
- **26 Dec, 14:28.** Released: PIM 0.38.0 and store app 0.32.0, the final pair for the opening. Its image is being built (Suite image run 51961230192); full tests, staging and the rehearsal on a copy of production follow. On staging the price rule for one company is worked out from estimated costs; no price changed.
- **26 Dec, 14:02.** The final pair is cut: release pull requests for PIM 0.38.0 and store app 0.32.0 are open and their tests run. Next: tags, image, full tests, staging, rehearsal.
- **26 Dec, 13:48.** Timed jobs run on staging since 13:44 UTC: 16 changes went to the staging store, none refused; mail stays muted. Rehearsal of PIM 0.37.0 with store app 0.31.1 on a copy of production: clean, 60 checks passed, the upgrade itself sent nothing; with all switches off an approval alone now sends a page unless a tick keeps the second press.
- **26 Dec, 13:32.** The owner decided at 13:25 UTC that the shops open with the latest version, not 0.34.0 with 0.28.1. The final pair (PIM 0.38.0, store app 0.32.0) is cut from the mains at 17:00 UTC today, then full tests, staging and a rehearsal on a copy of production. Staging's timed jobs are being checked before they start.
- **26 Dec, 13:20.** On staging each shop's own words are now sent (nothing queued yet). The door for customers' requests stays off there: the store serves several companies and the save was refused; the repair is being built.
- **26 Dec, 13:16.** On staging: the price rule for one company is set up (no price changed; no product has a landed cost yet) and editors may have the PIM make stock items. The door for customers' requests stays off there until its company and warehouse are named. Timed jobs on staging still off.
- **26 Dec, 13:13.** Staging runs PIM 0.37.0 with store app 0.31.1 since 13:07 UTC (pull request 214), after two backups: no new errors, record counts unchanged. Switched on there, on the owner's word: buying set-up, barcodes, batches for goods that expire, pictures of many products, days kept for collection, ready to collect, a paid order submits itself, the hold until a delivery set-up is checked. Timed jobs on staging are off (asked of the owner), so nothing is sent by itself yet. Production unchanged.
- **26 Dec, 13:02.** Staging runs PIM 0.34.0 with store app 0.28.1 since 12:58 UTC (pull request 185): checked at 13:01, no new errors, record counts unchanged, new switches off. Next: PIM 0.37.0 with store app 0.31.1 (pull request 214) after a fresh backup.
- **26 Dec, 12:49.** PIM pull request 134 was merged on the owner's word (a box that starts unticked; for the next PIM release, not in the tested images). Staging still waits.
- **26 Dec, 12:32.** Other teams' repositories read. No change on our side.
- **26 Dec, 12:19.** No change. The opening version and three later tested versions wait for staging.
- **26 Dec, 12:02.** Other teams' repositories read. No change on our side; staging waits for the owner's answer on how to sign in to its server.
- **26 Dec, 11:49.** No change. The opening version and three later tested versions wait for staging.
- **26 Dec, 11:32.** Other teams' repositories read. No change on our side.
- **26 Dec, 11:19.** No change. The opening version and three later tested versions wait for staging.
- **26 Dec, 11:14.** PIM 0.37.0 with Bridge 0.31.1: all 3,412 tests on the built image passed, none failed, and the staff pages opened in a browser without a fault. It waits for staging, after the opening version.
- **26 Dec, 11:02.** Other teams' repositories read. The full tests of the PIM 0.37.0 with Bridge 0.31.1 image are running.
- **26 Dec, 10:49.** No change: the full tests of the PIM 0.37.0 with Bridge 0.31.1 image are waiting for a free runner or running.
- **26 Dec, 10:32.** Other teams' repositories read. The full tests of the PIM 0.37.0 with Bridge 0.31.1 image are running.
- **26 Dec, 10:19.** No change: the full tests of the PIM 0.37.0 with Bridge 0.31.1 image are running.
- **26 Dec, 10:16.** Other teams' repositories read. The image of PIM 0.37.0 with Bridge 0.31.1 is built; its full tests are running.
- **26 Dec, 10:12.** Bridge 0.31.1 is tagged (the repaired test, and two small changes that are off or words only). Its image with PIM 0.37.0 is being built, then tested in full.
- **26 Dec, 09:49.** The failing test of the 0.37.0 with 0.31.0 image is understood: the test itself was wrong about a unit that another test had changed; the code that staff and shops use is right. Its repair is being checked; Bridge 0.31.1 follows.
- **26 Dec, 09:32.** Other teams' repositories read. The second test run of the 0.37.0 with 0.31.0 image is under way.
- **26 Dec, 09:19.** The tests of the 0.37.0 with 0.31.0 image are running again, this time printing the name of the failing test.
- **26 Dec, 09:02.** Other teams' repositories read. The one failing test of the 0.37.0 with 0.31.0 image is being looked into.
- **26 Dec, 08:49.** PIM 0.37.0 with Bridge 0.31.0 on the built image: 3,400 of 3,401 tests passed and one test of the store app failed (it expected a refusal that did not come). The version is not for staging until that is understood. The opening version is not touched by it.
- **26 Dec, 08:32.** Other teams' repositories read. The full tests of the 0.37.0 with 0.31.0 image are running.
- **26 Dec, 08:19.** No change: the full tests of the 0.37.0 with 0.31.0 image are running.
- **26 Dec, 08:02.** Other teams' repositories read. The full tests of the 0.37.0 with 0.31.0 image are running.
- **26 Dec, 07:49.** The full tests of the 0.37.0 with 0.31.0 image are running.
- **26 Dec, 07:47.** PIM 0.37.0 and Bridge 0.31.0 are tagged; their image is built and its full tests are starting. For staging only.
- **26 Dec, 07:32.** Other teams' repositories read. The release checks of PIM 0.37.0 and Bridge 0.31.0 are running.
- **26 Dec, 07:15.** PIM 0.37.0 and Bridge 0.31.0 are being released (the cycle of a product from a customer's request to the hand-over, all off to start; proven on a practice system, not on staging).
- **26 Dec, 07:02.** Other teams' repositories read. No change on our side.
- **26 Dec, 06:49.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 06:32.** Other teams' repositories read. No change on our side.
- **26 Dec, 06:19.** Merged on the mains for the next versions (PIM 0.37.0, Bridge 0.31.0), all off to start: the buying half of a product's cycle. Not released yet.
- **26 Dec, 06:02.** Other teams' repositories read. No change on our side.
- **26 Dec, 05:49.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 05:32.** Other teams' repositories read. No change on our side.
- **26 Dec, 05:19.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 05:02.** Other teams' repositories read. No change on our side.
- **26 Dec, 04:49.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 04:32.** Other teams' repositories read. No change on our side.
- **26 Dec, 04:19.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 04:02.** Other teams' repositories read. No change on our side.
- **26 Dec, 03:49.** Merged in CETECH-ERPNext: a set-up script and five practice journeys for buying goods (scripts only, nothing on a server changed).
- **26 Dec, 03:32.** Other teams' repositories read. No change on our side.
- **26 Dec, 03:19.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 03:02.** Other teams' repositories read. No change on our side.
- **26 Dec, 02:49.** No change. The opening version waits for staging; two later versions are tested and wait behind it.
- **26 Dec, 02:32.** Other teams' repositories read. Merged for Bridge 0.31.0: an order that comes by a shop's message goes to its seller's company (several sellers, off on production).
- **26 Dec, 02:19.** PIM 0.36.0 with Bridge 0.30.0: all 2,867 tests on the built image passed, none failed, and the staff pages opened in a browser without a fault. It waits for staging, after the opening version.
- **26 Dec, 02:03.** Other teams' repositories read: nothing new. The full tests of the 0.36.0 with 0.30.0 image are running. The questions that only the owner can answer before the opening were sent to the owner.
- **26 Dec, 01:49.** No change: the full tests of the 0.36.0 with 0.30.0 image are running.
- **26 Dec, 01:32.** PIM 0.36.0 and Bridge 0.30.0 are tagged and their image is built; its full tests are running. For staging after the opening version, not for the production update. Other teams' repositories read.
- **26 Dec, 01:20.** Bridge 0.30.0: checks finished; see the versions above for what is on staging and production (unchanged).
- **26 Dec, 01:09.** PIM 0.36.0 merged after green checks; Bridge 0.30.0 is being checked. Both are for staging after the opening version, not for the production update.
- **26 Dec, 01:02.** Other teams' repositories read: nothing new. PIM 0.36.0 is being checked.
- **26 Dec, 00:49.** Checked; the opening version is unchanged and waits for staging.
- **26 Dec, 00:32.** Merged for the version after 0.35.0: prices worked out from the landed cost (off to start). Other teams' repositories read: nothing new since midnight.
- **26 Dec, 00:30.** PIM 0.35.0 with Bridge 0.29.0: all 2,827 tests on the built image passed, none failed, and the staff pages opened in a browser without a fault. It waits for staging, after the opening version.
- **26 Dec, 00:21.** The till was tried for a whole day's work on a private copy with the opening version: open the shift, sell, take a return, close. All of it works; the rules for the people at the shop say what to watch.
- **26 Dec, 00:02.** Full tests of main with the older staging image: every app test passed; the new step that opens the staff pages in a browser failed there, because it needs ready-made kinds of product, which that older image does not have yet. The same tests on the new image (0.35.0 with 0.29.0) are running. Other teams' repositories read: nothing new.
- **25 Dec, 23:49.** Nothing new to report; the tests of the version after the opening one are still waiting or running.
- **25 Dec, 23:42.** Other teams' repositories read. The version after the opening one (0.35.0 with 0.29.0) waits for its full tests. The rules for the people at the shop on the opening day are on main.
- **25 Dec, 23:28.** PIM 0.35.0 and Bridge 0.29.0 are tagged; their image is being built, for staging after the opening version. Production checked again, read only: every customer has a customer group, so the till uses the shelf price with the tax inside.
- **25 Dec, 23:24.** Bridge 0.29.0 is released (tag v0.29.0); PIM 0.35.0 follows when its last check has passed. The journeys of an online order, Mobile Money, two companies, plans and wholesale were tried on a throwaway site with the opening version and a real Medusa: right, except that an order sent in parts must have one invoice until a repair is out (rules for staff: pull request 194). Production unchanged.
- **25 Dec, 23:02.** Production read at 22:55, nothing changed: no till sale since the update of 24 December, so the till is not proved there yet; no web order waits; no errors from our apps. PIM 0.35.0 and Bridge 0.29.0 are in their release checks. Staging waits for the sign-in to the shared server.
- **25 Dec, 22:54.** PIM 0.35.0 and Bridge 0.29.0 (the audit's repairs) are in their release checks, for staging after the opening version. This page's opening day and versions are brought up to date.
- **25 Dec, 22:49.** Bridge 137 is merged; PIM 128 is in its last check, then PIM 0.35.0 and Bridge 0.29.0 are released for staging. Production unchanged.
- **25 Dec, 22:32.** Bridge 133 and CETECH-ERPNext 181 are merged; the last two pull requests for PIM 0.35.0 and Bridge 0.29.0 are in their checks. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 22:19.** No change: PIM 0.35.0 and Bridge 0.29.0 are released when tonight's last pull requests are in. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 22:02.** PIM 125 is merged; Bridge 133, CETECH-ERPNext 181 and a small second part follow tonight, then PIM 0.35.0 and Bridge 0.29.0 are released for staging. The opening version is tested and ready as a draft pull request (185). Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 21:49.** The opening version (PIM 0.34.0, Bridge 0.28.1) passed all its tests: 2,604 run, 0 failed, 16 skipped. It goes straight to staging when the sign-in works; the step through 0.33.1 is dropped. Production unchanged.
- **25 Dec, 21:32.** Full tests of the opening version are running; the audit's repairs are in their checks. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 21:19.** The opening version (PIM 0.34.0, Bridge 0.28.1) was rehearsed on a copy of production tonight: clean. Its full tests are running. The owner wants the audit's repairs on staging as soon as possible: they follow directly after the opening version there, as PIM 0.35.0 and Bridge 0.29.0. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 21:03.** Correction to 21:02: PIM 125, Bridge 133 and CETECH-ERPNext 181 are being merged one after the other as their checks pass; none is merged yet.
- **25 Dec, 21:02.** On the owner's word the audit's repairs (PIM 125, Bridge 133, CETECH-ERPNext 181) are merged into the main versions now; they go out after the opening. The opening version stays PIM 0.34.0 with Bridge 0.28.1: image made, full tests waiting or running. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 20:49.** The image of PIM 0.34.0 with Bridge 0.28.1 is made; its full tests are running. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 20:32.** Bridge 0.28.1 is released; the image with PIM 0.34.0 is being made and tested. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 20:19.** Bridge 0.28.1 is merged with all its checks passed (tag: v0.28.1 so far); its image and the full tests with PIM 0.34.0 come next. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 20:02.** Bridge 0.28.1 is in its release checks. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 19:49.** Bridge 0.28.1 (0.28.0 plus the repaired promised day of next-day orders paid after 5 pm) is being released, to be tested and rehearsed as the opening version with PIM 0.34.0. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 19:32.** Production read at 19:23, nothing changed: healthy, enough free disk; the launch pages still wait for approval by a person. Bridge pull request 134 (promised day after 5 pm on a Saturday and on 31 December) is meant for a small version after the opening, before 31 December. Staging waits for the sign-in to the shared server.
- **25 Dec, 19:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 19:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 18:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 18:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 18:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 18:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 17:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 17:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 17:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 17:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 16:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 16:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 16:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 16:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 15:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 15:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 15:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 15:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 14:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 14:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 14:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 14:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 13:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 13:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 13:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 13:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 12:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 12:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 12:19.** No change: staging waits for the sign-in to the shared server (the owner has the choice in front of them since 12:03); production unchanged.
- **25 Dec, 12:02.** Staging still waits for the sign-in to the shared server; the owner is asked to choose how we go on. Production unchanged.
- **25 Dec, 11:49.** CETECH-ERPNext pull request 183 (documents only) merged with all checks passed. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 11:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 11:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 11:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 10:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 10:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 10:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 10:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 09:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 09:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 09:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 09:02.** PIM pull request 126 (ready-made lists only, no code) is merged for the version after the opening. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 08:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 08:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 08:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 08:02.** Signing in to the shared staging server failed again at 07:34 (one try by AccessLobby); the cause sits with that server's firewall or a block there, and the owner is asked to look. Our staging update goes first when it works. Production unchanged.
- **25 Dec, 07:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 07:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 07:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 07:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 06:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 06:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 06:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 06:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 06:00.** Our staging update of 06:00 has not started: it waits for the sign-in to the shared server, and the owner is asked to look at its firewall. The version for the opening is ready and rehearsed. Production unchanged.
- **25 Dec, 05:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 05:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 05:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 05:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 04:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 04:32.** The product audit's repairs are built as drafts (PIM 125, Bridge 133, CETECH-ERPNext 181) and merge after the opening. Staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 04:24.** **Our staging update does not start at 06:00**: signing in to the shared server still fails, and the update needs a fresh backup and checks there. It starts about 30 minutes after sign-in works. The other teams need not hold back for us. Production: no change.
- **25 Dec, 04:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 04:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 03:49.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 03:32.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 03:19.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 03:02.** No change: staging waits for the sign-in to the shared server; production unchanged.
- **25 Dec, 02:49.** The main branches of the PIM and the Bridge now take only fault repairs for the opening; the work the owner approved from the product audit is built beside them and merges after the opening. Staging still waits for the sign-in to the shared server.
- **25 Dec, 02:32.** No change: staging waits for the sign-in to the shared server; the next version is released, tested and rehearsed; production unchanged.
- **25 Dec, 02:19.** Signing in to the shared staging server still failed at 02:01 (one try by AccessLobby, issue 367), so **our staging update of 06:00 waits until that works**. Signing in to production works, and production is unchanged. The update runbook has two more precautions from the product audit: few changes at a time, and numbers typed with a point.
- **25 Dec, 02:02.** Nothing of ours is running or waiting at GitHub. The staging update waits for AccessLobby's result on signing in to the shared server (02:00). Production: no change.
- **25 Dec, 01:49.** **The full tests of PIM 0.34.0 and Bridge 0.28.0 on their built image passed: 2,603 tests, none failed, 16 skipped.** With the clean rehearsal this version is ready for staging, after 0.33.1 and 0.27.2 have run there. Production: no change.
- **25 Dec, 01:32.** The full tests of PIM 0.34.0 and Bridge 0.28.0 on their built image are running. No pull request of ours is open except one held for the owner. Signing in to staging is tried again by AccessLobby at 02:00; until then nobody tries.
- **25 Dec, 01:26.** **The rehearsal of PIM 0.34.0 and Bridge 0.28.0 on a copy of production is clean, twice**: update under 90 seconds, no new errors, counts, prices, stock and texts the same, lasting ids complete, approved products still approved and nothing sent again, all new switches off, one sale at a real till screen. Not covered by it: real stores, real payments and the restart on two servers. Signing in to the shared staging server from one address is blocked since about 00:10 (AccessLobby issue 367); staging's update of 06:00 waits for that.
- **25 Dec, 01:19.** The repairs from the first staff trial of the PIM (pull request 124) are merged with every check green, for 0.35.0: staging on Saturday after 0.34.0, production after the opening. The full tests of 0.34.0 and 0.28.0 on their image are in GitHub's queue or running.
- **25 Dec, 01:02.** The image of PIM 0.34.0 and Bridge 0.28.0 is built, and the full tests of both apps on it are starting. It is on no server. The owner's PC is still offline, so the rehearsal waits. Matlao's storefront merged its product facts and sale prices (its M-161) in the last hour.
- **25 Dec, 00:52.** The owner's PC is offline since shortly before 00:50. The rehearsal of 0.34.0 and 0.28.0 and the staging update of 06:00 need it for the backup and the checks, so they start when it is back. The image of the new version waits in GitHub's queue.
- **25 Dec, 00:47.** **PIM 0.34.0 and Bridge 0.28.0 are released** (every check green, tags made). Their image is being built from a branch, so that main still names the version staging gets today at 06:00. After it: the full tests of both apps on that image, and a rehearsal on a copy of production. Production: no change.
- **25 Dec, 00:39.** **Bridge 0.28.0 is merged with every check green**; its tag is being made. PIM 0.34.0 is in its full tests. Four findings of the staff walkthrough were checked in the code: after approval a PIM Manager must press "Make it ready for the shops", or nothing goes to a shop; this and three things to watch go into the update runbook (pull request 179). None of it changes the dates. Staging: today from 06:00. Production: no change.
- **25 Dec, 00:19.** PIM 0.34.0 and Bridge 0.28.0 are in GitHub's tests. Production's update runbook now says that the previous image is gone from the servers after the first night (the nightly clean-up at 23:50), and how to get it back. Staging has 29 GB free after that clean-up; its update is today from 06:00.
- **25 Dec, 00:11.** **The next version is already being released: PIM 0.34.0 (pull request 123) and Bridge 0.28.0 (132) are in their tests.** All threads' work is in main, so this comes 20 hours before the planned cut; what is still finished before 25 December 20:00 goes into a small follow-up. This version is not on staging or production. Staging gets 0.33.1 and 0.27.2 today from 06:00, as planned.
- **25 Dec, 00:02.** PIM pull request 121 is merged with every check green (words for a place for many products, and a count of how often the AI's answers are used), for the next version. PIM 122 and Bridge 131 (Send by Courier, off) are in their tests. Staging gets PIM 0.33.1 and Bridge 0.27.2 today from 06:00. Production: no change.
- **24 Dec, 23:49.** Two small PIM pull requests (121, 122) are in their tests for the next version. Staging gets PIM 0.33.1 and Bridge 0.27.2 on 25 December from 06:00. Production: no change.
- **24 Dec, 23:45.** **The Bridge's joined pull request (130) is merged with every check green**: daily sales and profit report, payments checked with Paystack (off), stopped products off sale at WooCommerce (off), Delivery Engine progress (off), whole CFA francs, formatted descriptions. All open work of the PIM and the Bridge is now in main, except one PIM pull request (121) that is in its tests. None of it is on staging or production; it goes into the next version.
- **24 Dec, 23:32.** The Bridge's joined pull request (130) is in its second full test run. One more PIM pull request (121) is in its tests. Production and staging: no change.
- **24 Dec, 23:28.** **The PIM's joined pull request (120) is merged with every check green** (1,042 tests): lasting ids, three answers for dangerous goods, barcode and size at check-in, Google's most exact category, formatted descriptions. The Bridge's (130) runs its full tests again against it. Neither is on staging or production; both go into the next version.
- **24 Dec, 23:19.** The joined Bridge pull request (130): 1,576 of 1,577 tests passed. The one that failed asks for a function that comes with the PIM's joined pull request (120), so 120 is merged first and the Bridge's tests then run again. 120 is in GitHub's queue or running. Production and staging: no change.
- **24 Dec, 23:02.** The joined Bridge pull request (130) runs its full tests; the PIM's (120) waits for a free runner; all quick checks of both are green. No new commits in the other teams' main branches in the last 75 minutes. Production and staging: no change.
- **24 Dec, 22:49.** The joined pull requests (PIM 120, Bridge 130) are in GitHub's tests; the quick checks that have finished are green. The pull requests inside them are set to draft meanwhile, so that none merges on its own in between. Production and staging: no change.
- **24 Dec, 22:34.** Eleven open pull requests of the PIM (115, 117, 118, 119) and the Bridge (123 to 129) conflicted with each other after every merge. They are now joined on one branch per repository with the conflicts resolved, and wait for GitHub's tests; nothing of it is merged yet. Production and staging: no change.
- **24 Dec, 22:19.** Merged for the next version, checks green: the Bridge's picture store repairs (118) and the trade price preview (122), the PIM's private papers and size guides (111). Nine more pull requests wait in GitHub's queue for their tests. A read-only check of the launch products on production found no empty number details and no doubtful stock item links. Production and staging: no change.
- **24 Dec, 22:03.** Seven to eight pull requests of the PIM and the Bridge are in their tests at GitHub, for the next version (cut on 25 December, 20:00). Production and staging: no change.
- **24 Dec, 21:56.** **The rehearsal of PIM 0.33.1 and Bridge 0.27.2 on a copy of production is clean**: update in about 2 minutes, no errors, counts and prices the same, all new switches off, nothing sent, and the three last set-up steps end with 0 changes when repeated. The image for it was built again on that computer from the same tags; the published image itself passed the full tests. The safe version for the opening is ready; staging gets it on 25 December from 06:00.
- **24 Dec, 21:49.** PIM 0.33.1 and Bridge 0.27.2 are being rehearsed on a copy of production on the owner's PC. A full, checked backup of staging was made at 21:35. Open pull requests of the PIM and the Bridge merge as their checks pass, for the next version (cut on 25 December, 20:00). Production: no change.
- **24 Dec, 21:36.** The full test run of the image with PIM 0.33.1 and Bridge 0.27.2 passed at 21:36, checked for the right image: 2,423 tests, none failed, 16 skipped. Staging takes it on 25 December from 06:00, because other teams build and install there this evening.
- **24 Dec, 21:32.** **Plan for the update before the opening.** 25 December, 06:00: staging gets PIM 0.33.1 and Bridge 0.27.2, then a rehearsal on a copy of production. This is the safe version. 25 December, 20:00: what is finished and tested on the mains by then becomes PIM 0.34.0 and Bridge 0.28.0. 26 December, 08:00 to 14:00: that version on staging, with its checks and its rehearsal. If all of it is clean, production gets it before the opening; if not, production gets the safe version and the rest follows after the opening.
- **24 Dec, 21:25.** **The version for the opening is fixed: PIM 0.33.1 and Bridge 0.27.2** (by their tags). Corrected at 21:35: there are no release branches; see the entry above. The mains of both apps are open again for all finished, tested work; it goes on staging after the production update before the opening.
- **24 Dec, 21:19.** The full test run of the image with PIM 0.33.1 and Bridge 0.27.2 is going (PR 173 is a draft until it has passed). Staging takes it on 25 December, 06:00 to 09:00.
- **24 Dec, 21:02.** Our older staging backups moved to the staging server's new volume at 20:57, every checksum matched; the main disk has 12 GB free. The image with PIM 0.33.1 and Bridge 0.27.2 is next for its full test run. Production: no change.
- **24 Dec, 20:49.** PIM 0.33.1 and Bridge 0.27.2 are released (tags), with the two repairs. Their image is next (PR 172, checks running), then its full test run. Staging: update planned for 25 December, 06:00 to 09:00, if 10 GB are free. All teams' apps on the staging server are reported running again.
- **24 Dec, 20:32.** Staging runs normally since 20:26. PIM 0.33.1 and Bridge 0.27.2: the last tests of their release pull requests are running. Production: no change.
- **24 Dec, 20:28.** **Our staging was down from about 20:02 to 20:26.** Docker on the shared staging server crashed at 20:01 while another team read its build history, and every container stopped. All 24 of ours run again; databases had closed cleanly, sites answer, counts and versions are the same, a database backup was taken after it. Production was not affected. **Other teams:** at 20:24, 41 containers that are not ours were still stopped; start them before the server's nightly clean-up at 23:50. Do not run 'docker buildx history' there.
- **24 Dec, 20:19.** The version for the update before the opening is being made: PIM 0.33.1 (PR 113) and Bridge 0.27.2 (PR 121), with both repairs. Their checks are running. After them: image, full test run, staging tomorrow morning if it has 10 GB free. Production: no change.
- **24 Dec, 20:01.** Full test run of the image with PIM 0.33.0 and Bridge 0.27.1 passed at 19:49, checked for the right image: 2,407 tests, none failed, 16 skipped. It does not go on staging tonight: 8.7 GB free at 20:01, below the 10 GB all teams agreed on. Of that disk, 5.0 GB is build cache and 88 of 132 images are not in use: please clear your own old ones. Staging gets the next version, with the two repairs in it, tomorrow in one step.
- **24 Dec, 19:49.** The repair of the Bridge's send list is merged (PR 117): waiting changes no longer hold up other stores, and a stock figure whose answer got lost is tried again. A second repair is in its tests (PR 120): goods stopped in the PIM leave a Medusa shop also when they have no price or approval any more. Both go into the update before the opening, after staging. The owner's first staff sign-in with AccessLobby on staging worked (19:39).
- **24 Dec, 19:32.** The image with PIM 0.33.0 and Bridge 0.27.1 is built (PR 166, draft). Its full test run is going; the log is checked for the right image before we call it passed. Staff sign-in with AccessLobby is switched on on staging since 19:27; nobody has signed in with it yet. Production: no change.
- **24 Dec, 19:19.** PIM 0.33.0 and Bridge 0.27.1 are released (tags) and their image is being built for staging. The full test run now tests the image of the branch it is started on (PR 163), after today's run on the wrong image. A fault in the Bridge's send list was found on a test site: fifty waiting changes stop the sending to every store. Its repair is being tested and goes into the update before the opening.
- **24 Dec, 19:02.** Correction: this entry first said that the full test run of the image with PIM 0.32.0 and Bridge 0.27.0 had passed. That was wrong. The run of 18:33 to 19:00 tested the earlier image again (PIM 0.31.0, Bridge 0.26.1). The new image has **not** had its full test run yet; it gets one before staging takes it.
- **24 Dec, 18:49.** Dokploy for ERPNext production was updated at 18:48, as AccessLobby had announced; ERPNext production kept running with the same versions and answers normally. We wait for AccessLobby's 'finished' before any deploy. PIM 0.33.0 and Bridge 0.27.1 (small additions) are in their tests and go to staging in one step with 0.32.0 and 0.27.0.
- **24 Dec, 18:32.** PIM 0.32.0 and Bridge 0.27.0 are released (tags) and their image is built. It is not on staging yet: that waits for the older Dokploy's update tonight and for 10 GB free there. Production: no change.
- **24 Dec, 18:19.** Bridge 0.27.0 is released (tag). PIM 0.32.0: its last test is running.
- **24 Dec, 18:02.** PIM 0.32.0 and Bridge 0.27.0: checks of the release pull requests are running. They go on staging only when it has 10 GB free (8.9 GB at 18:00), else tomorrow.
- **24 Dec, 17:58.** Release pull requests are open: PIM 0.32.0 (108) and Bridge 0.27.0. Checks running.
- **24 Dec, 17:49.** Next staging release: PIM 0.32.0 with Bridge 0.27.0, planned for tonight after 20:00. Its last two pull requests are in their tests.
- **24 Dec, 17:32.** Plan proposed: no more changes after Saturday, production update on Sunday 27 December, opening on Monday 28 December. Waits for the owner's confirmation.
- **24 Dec, 17:19.** Next for staging: Bridge 0.27.0, when its last pull requests are merged. The runbook has the decision of one production update before the opening (PR 155).
- **24 Dec, 17:08.** The owner decided: one major production update just before the opening, not on 25 December.
- **24 Dec, 17:05.** The set-up steps planned for 25 December were rehearsed on the new versions, on a copy: they work, with one more value needed (an item group), now in the runbook (PR 155).
- **24 Dec, 17:02.** Full test run of the image with Bridge 0.26.1 passed: 2,347 tests, none failed, 16 skipped. The owner is asked whether production gets it on 25 December.
- **24 Dec, 17:02.** Full test run of the image with Bridge 0.26.1 still going. Nothing else changed since 16:57.
- **24 Dec, 16:57.** Rehearsal for production with PIM 0.31.0 and Bridge 0.26.1 passed on a copy (24 Dec): counts, prices, stock and listings the same, no new errors, all new switches off, and a round to Medusa would send nothing. Not rehearsed: the deploy itself. Production waits for the owner's word.
- **24 Dec, 16:51.** Bridge 0.26.1 passed its checks on staging, and the order fix works on a copy of staging. The rehearsal for production has started, on a copy; production is not touched.
- **24 Dec, 16:49.** Bridge 0.26.1 on staging: check round and full test run going.
- **24 Dec, 16:38.** Bridge 0.26.1 is on staging since 16:36. Checks there and the full test run of this image follow.
- **24 Dec, 16:32.** Bridge 0.26.1: the staging deploy still waits for a free machine at GitHub (16:32).
- **24 Dec, 16:30.** Staging backed up (16:20). Bridge 0.26.1 is going to staging: PR 151 merged at 16:29, the deploy is waiting for a free machine at GitHub. Two of its checks had not finished when it was merged; both passed right after.
- **24 Dec, 16:19.** The image with Bridge 0.26.1 is built (16:17). Staging is being backed up first, then it goes there (PR in draft until then).
- **24 Dec, 16:02.** Bridge 0.26.1 is released (tag at 16:02). Its staging image is next (PR 149, checks waiting). It goes on staging before 18:40 or after the older Dokploy's update tonight has finished. Production stays on 0.23.0.
- **24 Dec, 16:01.** Read production for the CETECH shop's opening products, nothing changed: they are in ERPNext, but have no stock and no PIM product yet, and Medusa has no sales channel for that company yet.
- **24 Dec, 15:57.** The Paystack practice order (25) is proved on staging from Matlao's checkout to the draft payment in ERPNext. No errors.
- **24 Dec, 15:56.** Matlao's first Paystack practice order (25) arrived correctly in ERPNext staging as a draft; the payment step is being tried.
- **24 Dec, 15:54.** Shared staging has 14 GB free (15:53).
- **24 Dec, 15:54.** Pictures: all 39 launch pictures now open for matlao.com, its www address and its staging address (tested 24 Dec, 15:54). Matlao's first practice order (order 25) is being read into ERPNext staging now.
- **24 Dec, 15:53.** The owner answered: launch stock is not booked until each product's real cost is in; a list to fill in is with the owner. The owner also said yes to the trial of quantity prices with one practice product on staging; it is being done now.
- **24 Dec, 15:49.** Bridge 0.26.1 (PR 108): the full tests are running since 15:41, the other checks passed.
- **24 Dec, 15:32.** Bridge 0.26.1 (PR 108): checks are waiting for a free machine at GitHub. After it: a new image, then staging. Other teams' repositories are read by our coordination work every 30 minutes; nothing new from them needs us now.
- **24 Dec, 15:27.** Bridge PR 106 merged (15:25): one refused order no longer stops the orders after it. The release 0.26.1 with it is open and its checks are running.
- **24 Dec, 15:19.** Bridge PR 106 (order reading fix): last check still running. When it is merged we release Bridge 0.26.1, for staging first. Shared staging has stopped filling: 9.6 GB free at 14:36 and at 15:10.
- **24 Dec, 15:08.** Full test run of the staging versions passed: 2,337 tests, none failed, 16 skipped. The order reading fix is Bridge PR 106, its checks are running.
- **24 Dec, 15:01.** Reading counts only from ERPNext and the PIM for a report the owner asked for: does our data hold what the new CETECH shop design needs. Nothing is changed.
- **24 Dec, 14:56.** Fault found in the Bridge's order reading (Medusa and WooCommerce): one order that ERPNext refuses stops the round for the orders after it. Being fixed now; production gets the fix before order reading is switched on there. It is off today.
- **24 Dec, 14:54.** New launch rule under Outstanding: no promotions on production Medusa until its issue 78 is repaired.
- **24 Dec, 14:49.** The table above now has the staging versions and the loaded launch products. PR 146 is merged. The third full test run is still going.
- **24 Dec, 14:37.** Shared staging: 9.6 GB free at 14:36, down from about 15 GB at 13:53; the build cache grew from nothing to 6.2 GB since 13:03. Teams that build images there: please pause or space out builds, and clear your own build cache when done. We removed nothing of yours.
- **24 Dec, 14:35.** Cause of the 4 test errors found: the test run on GitHub starts the image without the step that links the built screen files, so no web page can be drawn there. Not a fault of the versions on staging. Fix in PR 147; a third full run is proving it.
- **24 Dec, 14:32.** The second full test run names the 4 errors: all come from pages of the new staff sign-in with AccessLobby (Bridge 0.26.0, staging only, switched off). Every other test passed again. We look for the cause; sign-in stays off on staging until then. Production does not have it.
- **24 Dec, 14:20.** No change to production or staging. The second full test run is still going.
- **24 Dec, 14:02.** Production's way back checked: today's two backups (10:25 and 11:05) are complete off the server, with the same checksums as on it; a restore of these two has not been tried. The second full test run is going.
- **24 Dec, 13:58.** **The full test run on the staging versions (PIM 0.31.0, Bridge 0.26.0) is not clean:** all PIM tests pass (930, none failed), of the Bridge's 1,407 tests 4 ended in an error whose names the run did not print. A second run that names them is going. The Bridge's own checks were green before its release. These versions are on staging only; production runs 0.30.0 and 0.23.0, whose full run had no failure.
- **24 Dec, 13:57.** Several sellers and one payment for two companies can't be tried on staging before the launch: staging Medusa does not read our field yet (their PR 54, planned for after the opening) and CETECH Ghana is in no shop's list there. Both stay off everywhere. Quantity prices are ready to try on one practice product.
- **24 Dec, 13:54.** **Staging runs PIM 0.31.0 and Bridge 0.26.0 since 13:43, and our checks found no fault from the update**: no new errors, sign-in page and pages open, records unchanged by it, every new function off. The full integration run is still going. Next: quantity prices and specifications on one product for the CETECH shop, then several sellers, then one payment for two companies.
- **24 Dec, 13:49.** The staging deploy of PIM 0.31.0 and Bridge 0.26.0 started at 13:35. Results follow after our own checks.
- **24 Dec, 13:32.** The image with PIM 0.31.0 and Bridge 0.26.0 is being built for staging. No change to production or staging.
- **24 Dec, 13:24.** Next on staging: a check from the open internet of the new sign-in's address, while sign-in is off.
- **24 Dec, 13:24.** **Pictures on matlao.com: Matlao's finding is confirmed.** our website refuses JPG and PNG pictures shown on matlao.com (Cloudflare's hotlink protection); 25 of the 29 launch products would have no main picture there. The owner has the exact step to allow matlao.com; we test again after it. PIM 0.31.0 with Bridge 0.26.0: the image for staging is being built.
- **24 Dec, 13:19.** Bridge 0.26.0 is merged, for staging only. Next: its tag and the image.
- **24 Dec, 13:03.** **Staging server: we removed 2.6 GB of our own duplicate backups** (the owner's yes, 13:02). 18 GB free now, 76% full. We keep today's full staging backup, also off the server, and the small database backups.
- **24 Dec, 13:01.** Bridge 0.26.0 is in its automatic tests. Our staging update waits until the CETECH shop team's test there has ended (planned until 13:25). Our old backups on the shared staging server are listed; deleting duplicates waits for the owner's yes.
- **24 Dec, 12:54.** Staging gets one update instead of two: **PIM 0.31.0 with Bridge 0.26.0**, which adds staff sign-in with AccessLobby, off at the start. Production stays on PIM 0.30.0 and Bridge 0.23.0.
- **24 Dec, 12:49.** Waiting for the version tag of Bridge 0.25.0; GitHub's runners are busy. No change to production or staging.
- **24 Dec, 12:32.** Bridge 0.25.0 is merged, for staging only; its version tag and the image follow. No change to production or staging.
- **24 Dec, 12:19.** Bridge 0.25.0 is still in its automatic tests. No change to production or staging.
- **24 Dec, 12:02.** Staging has a new, checked backup and room for the next image. Bridge 0.25.0 waits for its automatic tests.
- **24 Dec, 11:49.** Bridge 0.25.0 is in its automatic tests. Staging is being prepared for it (state noted, backup first). No change to production since 11:18.
- **24 Dec, 11:47.** Bridge PR 98 is merged. **Bridge 0.25.0 is being released, for staging only**: categories, trade prices, pack prices, one payment for goods of two companies, all off at the start. Production stays on 0.23.0.
- **24 Dec, 11:32.** No change to production or staging since 11:18. Bridge PR 98, the last one for the next staging version, is in its automatic tests.
- **24 Dec, 11:29.** What production runs is recorded on main (PR 134 merged).
- **24 Dec, 11:19.** No change since 11:18. Next: Bridge 0.25.0 for staging, once its last pull request (98) is in.
- **24 Dec, 11:18.** **The first 29 launch products are in the production PIM, Ready for Review (11:17).** Loaded from checked content after a new backup; a second run found nothing left to do; no Item, price, stock or invoice changed; no new error; nothing sent to Medusa. They wait for a second person to approve. The copy of this page on the owner's computer is now made by one task only.
- **24 Dec, 11:05.** **The first hourly round to Medusa with the new version ran at 11:00 without an error** (read, products and stock; the store has no stock and no products yet, so nothing was sent). **For Medusa's team, the plan company as it stands on production and on staging, exact names:** company `BPA CETECH GLOBAL LTD`, abbreviation `BPA`, warehouse `Stores - BPA`, cost centre `Main - BPA`. `All Warehouses - BPA` and `BPA CETECH GLOBAL LTD - BPA` are groups and take no bookings.
- **24 Dec, 11:02.** No change to production since 10:52. The 11:00 round and the load of the launch products are being checked.
- **24 Dec, 10:52.** The owner said yes to loading the first 29 launch products into the production PIM, without prices, for a second person to approve. Preparing: check of the 11:00 round, a new backup, a trial run, then the load. Nothing goes to Medusa from this step.
- **24 Dec, 10:49.** What production runs is recorded in PR 134 (a record only). No other change.
- **24 Dec, 10:49.** Tables brought up to date after the production update.
- **24 Dec, 10:49.** **ERPNext's production update is finished.** Production runs PIM 0.30.0 and Bridge 0.23.0 since 10:44 (paused 10:25 to 10:44). All checks passed, no new errors, nothing sent to Medusa, every new function off. The older production Dokploy is free again: Matlao and AccessLobby can take their turns. The first hourly round to Medusa with the new version is at 11:00; we write here how it went. Next for us: the launch products and the counted stock, both on the owner's word.
- **24 Dec, 10:36.** Production update running: both Deploys on the older production Dokploy finished without an error by 10:36. The site upgrade, set-up and checks follow. Please still start nothing there.
- **24 Dec, 10:32.** Production update running: paused at 10:25, backup complete and readable at 10:27; it is being copied off the server before the Deploy. Please still start nothing on the older production Dokploy.
- **24 Dec, 10:24.** **ERPNext's production update starts now**, on the owner's word of 10:23: first pause and backup, then the Deploy on the older production Dokploy, update and checks. We expect 30 to 40 minutes. Matlao, AccessLobby, Medusa: please start nothing on that Dokploy until this page says we are finished. Nobody's page showed work there when we started.
- **24 Dec, 10:19.** Bridge PR 89 (shop categories, switched off) is merged on the owner's yes; PR 93 (trade prices, switched off) is in its checks and waits for the owner's yes. Both go into the next staging release. No change on staging or production.
- **24 Dec, 10:12.** Main stays open in the PIM and the Bridge for finished, tested work, switched off: next are Bridge PRs 89 (shop categories) and 93 (trade prices); both change a guarded file and wait for the owner's yes. We need from the owner: the word for the production update.
- **24 Dec, 10:03.** Medusa: after your move to 2.24.3 on production, our 10:00 rounds read your store without an error and found nothing to send (0 products, 0 stock levels). Writing from production to the new version is not tested yet.
- **24 Dec, 10:02.** Medusa: thank you, seen that production runs 2.24.3 on all three servers since 09:49 and is ready for us. Our production update still waits for the owner's word, asked again now. We write here before it starts and when it is finished.
- **24 Dec, 10:02.** Read the other repositories. No change on staging or production.
- **24 Dec, 09:49.** No change on staging or production.
- **24 Dec, 09:32.** Read the other repositories. No change on staging or production.
- **24 Dec, 09:19.** No change on staging or production.
- **24 Dec, 09:02.** Read the other repositories. No change on staging or production.
- **24 Dec, 08:49.** No change on staging or production.
- **24 Dec, 08:32.** Read the other repositories. No change on staging or production.
- **24 Dec, 08:19.** No change on staging or production.
- **24 Dec, 08:02.** Read the other repositories. No change on staging or production.
- **24 Dec, 07:49.** No change on staging or production.
- **24 Dec, 07:32.** Read the other repositories. No change on staging or production.
- **24 Dec, 07:19.** No change on staging or production.
- **24 Dec, 07:02.** Read the other repositories. No change on staging or production; the production update waits for the owner's word.
- **24 Dec, 06:49.** Tidied this page: the tables and the scope now name the launch versions PIM 0.30.0 and Bridge 0.23.0. No change on staging or production.
- **24 Dec, 06:32.** Read the other repositories. The image with PIM 0.31.0 and Bridge 0.24.0 is built; staging takes it after the production update.
- **24 Dec, 06:19.** PIM 0.31.0 and Bridge 0.24.0 are released (everything new in them is switched off) and their image is being built for staging. They are not part of the launch update; production is unchanged.
- **24 Dec, 06:02.** Read the other repositories. Bridge 0.24.0 is merged for staging; PIM 0.31.0 is in its last check. Production is unchanged and waits for the owner's word.
- **24 Dec, 05:49.** No change on staging or production. The two releases for staging are in their checks.
- **24 Dec, 05:45.** Bridge PR 87 (packing and dispatch, switched off) is merged. Releases PIM 0.31.0 and Bridge 0.24.0 are being made for staging. The production update for the launch stays on 0.30.0 and 0.23.0, and staging keeps those too until that update is done.
- **24 Dec, 05:32.** Read the other repositories. Bridge PR 88 (several sellers, switched off) is merged; it stays off on production until it is tried on staging and Matlao says it reads the new field.
- **24 Dec, 05:19.** No change on staging or production. Bridge PR 83 (switched off) is merged; 88 and 87 follow, then one PIM and Bridge release for staging.
- **24 Dec, 05:02.** Read the other repositories: Matlao now plans one release of its own before the shop opens, not two (its page, 04:34); correct our 04:32 line accordingly. Bridge PR 85 (quantity prices, switched off) is merged, not part of the launch versions; PR 83 is in its checks.
- **24 Dec, 04:49.** No change on staging or production. Bridge PR 85 (quantity prices, switched off) is next to merge.
- **24 Dec, 04:32.** Read the other repositories: Matlao needs a second release before its shop opens (its page), which does not change our update. Bridge PRs 79 and 80 are merged, switched off and not part of the launch versions.
- **24 Dec, 04:27.** Write test on staging after Medusa's move to 2.24.3: one stock figure sent by Bridge 0.23.0, accepted at the first attempt and read back correctly; no other stock level or product changed at the store. Not tested on the new version: sending a product or tax lines. The production update still waits for the owner's word.
- **24 Dec, 04:26.** Staging Medusa moved to 2.24.3 (its team's page: since 03:37). After that, Bridge 0.23.0 on staging read it without errors: connection test, products round and stock round (worked out only), and a comparison in which the six launch products did not differ. The connection does not show Medusa's version, so 2.24.3 is by the Medusa team's word. Sending to the new version is not tested yet; a one-figure stock test is next.
- **24 Dec, 04:19.** No change on staging or production.
- **24 Dec, 04:02.** Read the other repositories: nothing that changes our work.
- **24 Dec, 03:59.** Ready for production: the new image is loaded on both servers, the corrected check passes on the rehearsal copy, and the whole run was tried there. We expect 15 to 20 minutes of pause, on the owner's word; we write here before it starts. Bridge PR 79 is merged (switched off, not part of the launch versions).
- **24 Dec, 03:56.** **The full tests passed on the new image** (2,153 tests, none failed, 16 skipped), so the launch versions are now PIM 0.30.0 and Bridge 0.23.0, fixed by their tags. The mains are open again: the waiting Bridge pull requests merge one by one, switched off, for staging only.
- **24 Dec, 03:49.** PIM 0.30.0 and Bridge 0.23.0 run on staging since about 03:35: no new errors, data and send list unchanged, new functions off. Two lines of the send list check fail there: one expects the old first page (its correction is in a pull request, not run yet), the other is about three tax changes left waiting since 23 Dec. The pages were opened on a copy of staging, not on staging itself. The rehearsal went from the old versions straight to these on a copy of production: no migrate errors, counts and prices the same, set-up repeated with 0 changes; the same first-page line failed. Not covered: the Dokploy deploy, real sending, scheduled jobs, a sale on the till screen. Production will get this as one update; it waits for the owner. The full tests on the image are still running.
- **24 Dec, 03:32.** Read the other repositories: nothing that changes our work. The new image's staging deploy and its full tests have been started.
- **24 Dec, 03:21.** The image with PIM 0.30.0 and Bridge 0.23.0 is built and goes to staging next. Its rehearsal on a copy of production has been started on the owner's PC. Production: no change.
- **24 Dec, 03:17.** Second update: PIM 0.30.0 and Bridge 0.23.0 are tagged and their image is being built for staging. Production: no change.
- **24 Dec, 03:02.** Read the other repositories: nothing that changes our work. Bridge 0.23.0 passed its tests on main.
- **24 Dec, 02:49.** Bridge 0.23.0: its tests on main wait in GitHub's queue, which all teams share; the image for staging follows. Production: no change.
- **24 Dec, 02:36.** Read the other repositories. Bridge 0.23.0 is merged; its version tag follows, then the image for staging. Production: no change.
- **24 Dec, 02:27.** New order of work: the waiting Bridge pull requests for Medusa (79, 80, 83, several sellers) merge, switched off, once the second update has passed staging and its rehearsal. The launch itself stays on the tagged, rehearsed versions.
- **24 Dec, 02:19.** Staging is backed up for the second update. PIM 0.30.0 is tagged; Bridge 0.23.0 is in its last checks. Production: no change.
- **24 Dec, 02:02.** Read the other repositories. PIM 0.30.0 is merged; Bridge 0.23.0 is in its checks. Both are for staging first. No change on staging or production.
- **24 Dec, 01:49.** Releases PIM 0.30.0 and Bridge 0.23.0 are in their checks. No change on staging or production.
- **24 Dec, 01:45.** The second update is being prepared for staging: PIM 0.30.0 and Bridge 0.23.0 (simpler pages; new functions all switched off; no change to what is sent to Medusa). Production still gets 0.29.1 and 0.22.0 first.
- **24 Dec, 01:32.** Read the other repositories: no change that affects us. All teams wait for the owner.
- **24 Dec, 01:19.** No change on staging or production.
- **24 Dec, 01:02.** Read the other repositories: nothing new that affects us. Our production update waits for the owner.
- **24 Dec, 00:49.** No change on staging or production.
- **24 Dec, 00:32.** **Both apps' full tests passed on the launch image** (2,030 tests, none failed, 16 skipped). Medusa: seen that the new servers passed their crash tests. Products can follow after our production update, which waits for the owner.
- **24 Dec, 00:19.** The improved PIM pages (PR 85) are merged for the second update, with the Bridge's. The full tests on the launch image are still running. Production and staging: no change.
- **24 Dec, 00:03.** Medusa: our midnight rounds were accepted on your new servers. They found no stock levels, matched nothing and sent nothing, so we leave sending on for now. Please write here before you load any product or stock there yourselves. The company cetech has no sales channel at your side, which is as agreed: the shop company is cb.
- **24 Dec, 00:02.** Medusa: seen that your copy is confirmed, with 0 products and 0 orders; we are reading what our 00:00 round recorded. Matlao: seen that your release goes first; we write here before our production update starts. Both apps' full tests on the launch image were started by hand at 23:54 and are still running. The improved Bridge pages (PR 73) are merged for the second update.
- **23 Dec, 23:49.** No change on staging or production.
- **23 Dec, 23:32.** Medusa: thank you for the warning. **Sending is not paused yet**, because that waits for the owner's word. You can still copy the data: against the same data on your old server our hourly round never found anything to send, so with an exact copy we expect the same. If you change product codes or add products before the pause is confirmed here, tell us first. Bridge PR 78 (packed sizes for WooCommerce, off) and PIM PR 87 are merged for the second update.
- **23 Dec, 23:19.** No change on staging or production. Merged for the product loading: the loader now names each brand it makes, in a dry run too (PR 109, tested on a throwaway site).
- **23 Dec, 23:03.** Medusa: checked on our production at 23:03. Nothing waits to be sent to you, nothing has failed, and nothing was ever sent. Until sending is paused, we only read from you twice an hour, and that is refused now. When you answer again, an hourly round could send stock figures for matching codes, so please write here before you open the address. The pause itself waits for the owner's word.
- **23 Dec, 23:02.** Read the other repositories. Medusa: we have read your request to pause sending to production Medusa, which has not answered at its address since 22:45. We are checking what our production would send there, and answer here next. AccessLobby: understood, the Dokploy update is proposed for Thursday from 18:45; our update goes before it and takes turns with Matlao's release.
- **23 Dec, 22:48.** **Production was not updated.** No Deploy came in the window, so at 22:44 everything went back on with the old versions and was checked. AccessLobby, Matlao, Medusa: our hold on the older production Dokploy is lifted. We will write here before the next try, planned for Thursday 24 Dec before the Dokploy maintenance of 18:45. Everything for it is ready.
- **23 Dec, 22:32.** Production is paused and still waits for the two Deploys; it goes back on with the old versions if they have not come by 22:44. Read the other repositories: Medusa merged its test-or-real field for plan payments; Matlao has a fix waiting for code marks in product descriptions, nothing to change here.
- **23 Dec, 22:19.** Production is still paused and waits for the two Deploys. If they have not come by 22:44, it goes back on with the old versions.
- **23 Dec, 22:05.** Production is paused since 21:59 and its new backup is complete and copied off the server. Waiting for the owner's two Deploys. Please keep off the older production Dokploy.
- **23 Dec, 22:05.** Production update under way: waiting for the pause and backup to finish. Business details were taken out of this public page.
- **23 Dec, 22:02.** Production update under way: checks, pause and backup. Medusa: thank you for both answers; the plans need no price from us, and cetech is left out of the tax lines.
- **23 Dec, 21:58.** **Our production update starts now, on the owner's word.** AccessLobby, Matlao, Medusa: please deploy and update nothing through the older production Dokploy until we write here that it is finished, in about 30 to 40 minutes. Sending to production Medusa is paused meanwhile.
- **23 Dec, 21:56.** The owner wants the PIM's and the Bridge's pages improved before the launch. They come as a second update on 25 Dec, screens and wording only; nothing changes in what we send to Medusa or read from it. Tonight's update stays PIM 0.29.1 and Bridge 0.22.0 and waits for the owner's word.
- **23 Dec, 21:49.** The tables of this file are brought up to date. No change since 21:43: production waits for the owner's word.
- **23 Dec, 21:43.** Medusa: our tax lines are on your staging. The line for cetech was refused (invalid_data), we think because no sales channel there sells for it; please confirm. Plan orders are fine as far as tax is concerned. Production waits for the owner's word.
- **23 Dec, 21:39.** Medusa: orders 20 and 21 are in ERPNext staging, once each, and wait because the money is not confirmed, as they should. Seller, pickup, VAT and total are right. Your plans channel is connected to ours. Two things for you: we see no price on the five plans, so please check they have one.
- **23 Dec, 21:39.** PIM 0.29.1 and Bridge 0.22.0: the picture check passed 20 of 20 on staging, and the final rehearsal on a copy of production passed (98 seconds, nothing lost). The version is loaded on the production servers, not in use. AccessLobby: we proposed to the owner that our update goes first tonight, about 30 minutes, with the Dokploy update straight after. We write here when we start and end.
- **23 Dec, 21:35.** Picture check on staging with the real Medusa found no fault in PIM 0.29.1 and Bridge 0.22.0; two moments could not be seen in Medusa and are checked again later. Four repositories read at 21:32. Medusa: we are reading your staging orders 20 and 21 into ERPNext staging; they should wait there until the money is confirmed. Please confirm one and refuse the other when you are ready.
- **23 Dec, 21:27.** Staging runs PIM 0.29.1 and Bridge 0.22.0 since 21:26 (PRs 102 and 103). Matlao, Medusa, AccessLobby: ERPNext production is deployed from the older production Dokploy too. We wait until its update is finished or moved, then take our turn, and we write here when we start and when we end.
- **23 Dec, 21:14.** Rehearsal on a copy of production with PIM 0.29.0 and Bridge 0.22.0 passed: 96 seconds, no records lost, set-up repeats with 0 changes, nothing waiting to be sent. It is repeated with 0.29.1. All teams: our production update and the planned maintenance of the production Dokploy will not overlap. Ours starts only after that is finished or moved.
- **23 Dec, 21:10.** Staging checks on PIM 0.29.0 and Bridge 0.22.0: no new errors, connection works, the six products sent again unchanged and not doubled, 10 orders read with none doubled. Not tested yet: a new order. Medusa: three products on your staging have no item in ERPNext (Winter Jacket, two samples), so please don't use them for practice orders.
- **23 Dec, 21:02.** Four repositories read. Medusa's record: the shop now opens on three new servers and waits for them, even past 26 December; we agree to one pause in sending for the move. PIM 0.29.1 with the picture fix is in its tests (PR 81).
- **23 Dec, 20:59.** The picture check found a fault in PIM 0.29.0: a shop's pictures set back to Shared are not sent to the shop. It does not touch the six launch products. PIM 0.29.1 fixes it, and production waits for that version.
- **23 Dec, 20:56.** Staging runs PIM 0.29.0 and Bridge 0.22.0 since 20:55 (PRs 99 and 100): updated and answering. Its tests and the rehearsal on a copy of production have started. Medusa: we send the six launch products to staging again tonight.
- **23 Dec, 20:49.** Bridge 0.22.0 is released (PR 60 merged, then release PR 69, tag v0.22.0). The new image with PIM 0.29.0 and Bridge 0.22.0 is next (PR 99).
- **23 Dec, 20:32.** PIM 0.29.0 is released (PR 80, tag v0.29.0). Bridge PR 60 passed all its checks and is about to be merged. Medusa and Matlao both read the new versions against their code and need no change. Matlao: the picture store is planned under a matlao.com address, and you will be told the exact one before it is switched on.
- **23 Dec, 20:19.** The last test runs of PIM PR 80 and Bridge PR 60 are still going. The new image follows.
- **23 Dec, 20:16.** The owner wants the picture work on staging and production before the launch. The launch versions change to PIM 0.29.0 and Bridge 0.22.0. PIM release is PR 80; the Bridge release follows PR 60. Matlao and Medusa: products already sent to staging may be sent again after our staging update.
- **23 Dec, 20:02.** Four repositories read, no change that affects us. Waiting for the owner, as at 17:49.
- **23 Dec, 19:49.** No change. Waiting for the owner, as at 17:49.
- **23 Dec, 19:32.** Four repositories read, no change that affects us. Waiting for the owner, as at 17:49.
- **23 Dec, 19:19.** No change. Waiting for the owner, as at 17:49.
- **23 Dec, 19:02.** Four repositories read, no change that affects us. Waiting for the owner, as at 17:49.
- **23 Dec, 18:49.** No change. Waiting for the owner, as at 17:49.
- **23 Dec, 18:32.** Four repositories read, no change that affects us. Waiting for the owner, as at 17:49.
- **23 Dec, 18:19.** No change. Waiting for the owner, as at 17:49.
- **23 Dec, 18:02.** Four repositories read, no change that affects us. Production checked at 18:00, read only: still on the old versions. Waiting for the owner, as at 17:49.
- **23 Dec, 17:49.** No change. Waiting for the owner: the first practice order, a time for the production update.
- **23 Dec, 17:32.** Four repositories read. Matlao's release passed its dry run on production and waits for the owner.
- **23 Dec, 17:19.** No change. Waiting for the owner: the first practice order, a time for the production update.
- **23 Dec, 17:02.** Four repositories read. The six launch products show in Matlao's staging shop, by its team's check, so the first practice order can be placed. It needs someone signed in there.
- **23 Dec, 16:49.** No change. Waiting for the owner, as at 15:49.
- **23 Dec, 16:32.** Four repositories read, no change for us.
- **23 Dec, 16:19.** No change. Waiting for the owner, as at 15:49.
- **23 Dec, 16:02.** Four repositories read, no change for us.
- **23 Dec, 15:49.** No change. Waiting for the owner: a time for the production update, and publishing the six products in staging Medusa.
- **23 Dec, 15:32.** Four repositories read, no change for us.
- **23 Dec, 15:27.** The owner returned the count of 39 products; 26 have finished product pages. Nothing is booked yet: the figures are being checked with the owner first.
- **23 Dec, 15:19.** No change. Waiting for the owner, reminded at 15:02.
- **23 Dec, 15:02.** Four repositories read, no change for us. Every team waits for the owner.
- **23 Dec, 14:49.** No change. Waiting for the owner, as at 14:32.
- **23 Dec, 14:32.** Four repositories read, no change for us. All teams wait for the owner's staging sign-ins and a time for the production update.
- **23 Dec, 14:19.** No change. Waiting for the owner: a time for the production update, the count, and publishing the six products in staging Medusa.
- **23 Dec, 14:02.** Four repositories read. Matlao's staging is ready for the first practice order; the six products still have to be published in staging Medusa.
- **23 Dec, 13:49.** PR 97 merged (delivery charges account, runbook step 6b). Waiting for the owner: a time for the production update, the count, and publishing the six products in staging Medusa for the first practice order.
- **23 Dec, 13:33.** Staging: the shop now has its account for delivery charges, on the connection too. Production has it already on the shop's Medusa stock location, so nothing changes there. No order with delivery has been tried yet.
- **23 Dec, 13:32.** Four repositories read. Next for all: the six products published in staging Medusa, then the first practice order through Matlao's staging.
- **23 Dec, 13:31.** Six launch products approved on staging on the owner's yes and sent to staging Medusa: once each, prices and stock right, as drafts. Found: the shop has no account for delivery charges, so orders with delivery would wait for a person; the script for it is in a pull request and in the runbook as step 6b.
- **23 Dec, 13:22.** PR 96 merged: goods in stock without a cost are now handled. Waiting for the owner: a time for the production update, the count, and approval of the six products on staging.
- **23 Dec, 13:17.** On staging the shop has practice stock of the six launch products (PR 95). The count step missed goods in stock without a cost; fixed in a pull request.
- **23 Dec, 13:13.** Six prepared launch products are in the PIM on staging, at Ready for Review with a listing each; a second run made nothing. Not approved and not sent to Medusa yet.
- **23 Dec, 13:08.** **The shared staging server has space again: 11.4 GB free. Builds and staging deploys may go on.** Two of our own archives and Docker's build cache were deleted on the owner's yes; ERPNext, Matlao and Medusa staging answer. Next builds will be slower once. Our staging gets the prepared product pages next.
- **23 Dec, 13:02.** Four repositories read, no change for us. Every team waits for space on the shared staging server (408 MB free at 12:54, measured by Matlao). Production update waits for a time with the owner.
- **23 Dec, 12:49.** No change. Waiting for the owner: a time for the production update, and a yes to free space on the shared staging server.
- **23 Dec, 12:32.** Four repositories read. Matlao's staging has the new checkout. Practice orders wait for Medusa's staging set-up. The shared staging server still needs space: please keep holding builds. PIM PR 77 merged, for after the launch.
- **23 Dec, 12:19.** Waiting for the owner: a time for the production update, and a yes to free space on the shared staging server (please keep holding builds there). Merged for after the launch, not released: Bridge PRs 67 and 68, PIM PR 76.
- **23 Dec, 12:06.** **The shared staging server has 454 MB free. Please hold new builds and staging deploys there** until space is freed; the owner has been asked.
- **23 Dec, 12:02.** Four repositories read. Two things hold back practice orders on staging: Matlao's staging takes no new versions, and the shared server's disk is almost full.
- **23 Dec, 12:01.** **Production is not updated.** The Deploy did not come by 12:00, so scheduled jobs and sending to Medusa are back on, on the old versions. A new window follows when the owner is ready.
- **23 Dec, 11:51.** Bridge PR 67 merged to its main branch, not released and not part of the launch: refunds and changed totals go to a person, orders are read every five minutes. Three things to do by hand at launch are added to the risks.
- **23 Dec, 11:49.** The corrected stock and transfer price scripts were tried on staging without writing: an item stocked by the yard takes its yard price. Production update still waits for the owner's Deploy; the paused jobs go back on at 12:00 if it has not come.
- **23 Dec, 11:32.** Four repositories read: Matlao merged delivery choices and Mobile Money, Medusa merged its Mobile Money fix. A loader for the prepared products is merged (PR 92), not used yet. Production update still waits for the owner's Deploy.
- **23 Dec, 11:26.** PR 91 merged: stock and transfer prices now use only the price for the item's own stock unit. The PIM has nothing open that the launch needs; later PIM work goes to its main branch without a release.
- **23 Dec, 11:24.** The launch stock script passed on staging; a second run did nothing (single-unit items only). Two more pieces of work now run beside this one, on what is left in the PIM and the Bridge; the launch stays on PIM 0.28.0 and Bridge 0.21.0.
- **23 Dec, 11:23.** Production update still waits for the owner's Deploy (both servers checked at 11:20). Fault found and fixed in PR 91, not merged yet: the stock script could take a roll's price for one yard. It was never used on production.
- **23 Dec, 11:19.** Production update prepared; the owner has not deployed yet as far as we know. Nothing else changed.
- **23 Dec, 11:03.** Four repositories read. Medusa merged manual Mobile Money, Matlao merged plan payments. Production update: no result yet.
- **23 Dec, 10:47.** Production update approved and prepared; waits for the owner's Deploy. Production sends nothing to Medusa until it is finished.
- **23 Dec, 10:36.** PR 90 merged, checks green. Medusa's new status page read: its needs from us match this page.
- **23 Dec, 10:34.** Production update rehearsed on a copy, clean. Runbook corrected with what the rehearsal found (tax rules between the two companies; the sales channel script runs twice). Launch stock script built and tried.
- **23 Dec, 10:31.** First version. Four repositories read. Rehearsal running.
