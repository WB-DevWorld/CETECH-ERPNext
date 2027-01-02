# Project status: ERPNext, PIM and Commerce Bridge team

**Last update: 2 Jan 2027, 16:40 Ghana time (UTC).** Other teams' repositories last read: 2 Jan, 16:23.

This page covers the whole project: `CETECH-ERPNext`, `cetech_pim` and `cetech_commerce_bridge`. The newest copy is on the branch [`claude/project-thread-fnelpr`](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/project-thread-fnelpr/docs/status/PROJECT_STATUS.md). It changes only when something changed.

## What runs where

| Place | PIM | Bridge (store app) | State |
|---|---|---|---|
| Production | 0.45.0 | 0.40.0 | Since 2 Jan, 14:15; checks passed. It reads the CETECH shop's orders and sends nothing to that shop |
| Staging | 0.45.0 | 0.40.1 | Since 2 Jan, 16:09; being tested. 0.40.0 passed at 12:52 |
| Next version | not cut yet | not cut yet | After the opening |

## The shops

| Shop | State, 2 Jan, 16:40 |
|---|---|
| CETECH Ghana (WooCommerce) | First products on sale since 31 Dec. **Nobody can pay yet: the owner switches payments on for customers on Tuesday, 5 January, if cards work too.** Four sizes show sold out since 2 Jan, 01:57 |
| FLAIROC (WooCommerce) | **Not ready,** closed to customers. Its prices and currencies are being tried on its staging copy |
| FLAIROC (Next.js, on the shared Medusa) | New, asked by the owner on 2 Jan; staging first, Ghana first. Everybody's part is in [issue 352](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/352). Our part is built and passed on a practice system ([353](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/353)); it isn't on staging |
| The new CETECH shop (Next.js) | Opens in January 2028 (the storefront team's word) |
| Matlao | Free in four countries, sales in Ghana first (Matlao's word, 1 Jan) |

## Next, in this order

| When (UTC) | What | Where it is agreed |
|---|---|---|
| 2 Jan, this evening | The stored pages of the changed products are refreshed, then our look at the live CETECH shop as a guest | [413](https://github.com/WB-DevWorld/AccessLobby/issues/413), [Medusa 95](https://github.com/WB-DevWorld/CETECH_Medusa/issues/95) |
| 4 Jan, 08:00 to about 09:30 | The Delivery Engine's update on the live CETECH shop, then the last payment tests until 14:00 (hours confirmed by the owner). A first try on Sunday 3 January, 14:30 to 17:00, only if our update and prices are finished today | [413](https://github.com/WB-DevWorld/AccessLobby/issues/413) |
| 5 Jan, from 05:00 | AccessLobby refills the stored pages; then the owner switches payments on | [413](https://github.com/WB-DevWorld/AccessLobby/issues/413) |
| 7 Jan, 10:00 | Practice order with the storefront on staging | [206](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/206) |

Turns on the shared staging server: [AccessLobby 367](https://github.com/WB-DevWorld/AccessLobby/issues/367).

## After the opening

| What | Where |
|---|---|
| One shared place ID on orders and addresses | [ADR-0045](../adr/0045-places-words-first-and-one-optional-id.md) |
| Several companies selling one product, each company's SKU, packs, trade prices, categories at Medusa: tried on staging, one at a time | [204](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/204), [129](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/129), [Medusa 95](https://github.com/WB-DevWorld/CETECH_Medusa/issues/95) |
| Delivery HQ contract 0.2 | [120](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/120) |
| Matlao's six questions about links | [299](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/299) |
| One shared way to take software updates: we wait for Matlao's first merges | [345](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/345) |

## What we wait for from other teams

| Team | What | Where |
|---|---|---|
| Storefront, Medusa | FLAIROC's shop: a day, once the owner has said yes in their own projects | [352](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/352) |
| DonLoft | A word on FLAIROC's shop, if anything stands in the way | [352](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/352) |
| AccessLobby | The new currency file for FLAIROC, tried with three currencies | [413](https://github.com/WB-DevWorld/AccessLobby/issues/413) |

## What other teams wait for from us

| Team | What | Our answer |
|---|---|---|
| Medusa | FLAIROC's names in staging ERPNext | All confirmed on 2 Jan ([352](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/352)) |
| Delivery Engine, AccessLobby, Medusa | The new hour of our production update and the price step | At least one hour before |

## Decisions and history

- Decisions: [`docs/business/`](https://github.com/WB-DevWorld/CETECH-ERPNext/tree/main/docs/business), [`docs/adr/`](https://github.com/WB-DevWorld/CETECH-ERPNext/tree/main/docs/adr) and the PIM's [`docs/DECISIONS.md`](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md).
- What was done: [project history](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/main/docs/knowledge/PROJECT_HISTORY.md). Updates of this page before 31 Dec, 20:24: [its last long version](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/1cf06fd/docs/status/PROJECT_STATUS.md).

## Updates

- **2 Jan, 16:40.** Our prices are on the live CETECH shop since 16:40, every one read back right. AccessLobby now refreshes the stored pages once, then we walk the shop as a guest.
- **2 Jan, 16:11.** Our staging ERPNext runs store app 0.40.1 since 16:09, a small version with repairs. Prices go to the live CETECH shop today, the first product at about 16:35.
- **2 Jan, 14:15.** Our production ERPNext runs PIM 0.45.0 and store app 0.40.0 since 14:15; the checks passed and nothing was sent to a shop. The live CETECH shop is being read, and the word on the prices follows at about 15:30.
- **2 Jan, 13:05.** All names for FLAIROC's shop on the shared Medusa are confirmed in our staging ERPNext; Medusa's three steps no longer wait for us (issue 352).
- **2 Jan, 12:53.** Our new version (PIM 0.45.0, store app 0.40.0) passed on staging at 12:52. Production is updated today at 14:00; the prices on the live CETECH shop follow from about 16:30, one product first. The CETECH staging shop is with the Delivery Engine for its Mobile Money version.
- **2 Jan, 11:55.** The card test on the CETECH staging shop has passed: both test orders were paid, one of them with the browser closed, and our staging ERPNext read both right. Monday's hours for the last payment tests on the live shop are confirmed by the owner (4 January, 09:30 to 14:00); a first try on Sunday afternoon is possible if our update and prices are finished today. Our proof of the new version on staging is running; the word on today's production update comes by 15:00.
- **2 Jan, 11:12.** Our staging ERPNext runs PIM 0.45.0 and store app 0.40.0 since 11:10. If its test passes by about 15:00, production follows today at 15:30 and the prices on the live CETECH shop from 17:00; otherwise Sunday 3 January from 10:00. The owner has decided that the CETECH shop opens only with working cards; the card test on the staging shop is being prepared now.
- **2 Jan, 09:54.** The Delivery Engine's small plugin for unused accounts is on the live CETECH shop since 09:48; our products there can still be bought (looked at from outside). FLAIROC's second shop: the storefront team and Matlao have answered on issue 352; the storefront and Medusa wait for the owner's word in their own projects.
- **2 Jan, 05:00.** Our update of production and the price step on the live CETECH shop do not run this morning: the new version hasn't been tested on staging yet. New hour: this afternoon at the earliest, otherwise Sunday 3 January from 10:00 UTC.
- **2 Jan, 02:58.** This page is rewritten: its table of versions was two days old. FLAIROC gets a second shop on the shared Medusa; Medusa, the Delivery Engine and AccessLobby have answered on issue 352. On the live CETECH shop four sizes show sold out since 01:57, checked from outside. AccessLobby repairs its currency file for FLAIROC.
- **1 Jan, 13:23.** AccessLobby and the Delivery Engine team both agree to keep the live CETECH shop on Monday 4 January, 09:30 to 14:00 UTC, for the last payment tests (AccessLobby issue 413); the owner's yes to the hours is still to come. Saturday from 11:15 UTC belongs to our price corrections on the live shop, one product first, and the stored pages of the changed products are refreshed afterwards.
- **1 Jan, 11:30.** The live ERPNext stays on PIM 0.44.0 and store app 0.39.0 today. The next version (PIM 0.45.0, store app 0.40.0) goes live on Saturday 2 January, 10:00 UTC at the earliest, because it isn't on staging yet and must pass there first. We have asked to keep the live CETECH shop for the last payment tests on Monday 4 January, after the Delivery Engine's update; AccessLobby agrees (its issue 413). Payments for customers stay off until Tuesday 5 January.
- **1 Jan, 01:24.** The opening stock is booked in the live ERPNext, dated 1 January, and read back right; the staff's corrected products are booked too. The rehearsal of Friday's version (PIM 0.45.0, store app 0.40.0) on a private copy was clean. On the shared staging server this version is not installed yet: our update there didn't start tonight, and the next place is Friday 11:00 UTC at the latest. The live update on Friday 16:00 UTC waits for staging's verdict; its reserve is Saturday 10:00. The Delivery Engine's next version comes to the live shop on Monday 4 January, 08:00 to about 09:30 UTC.
- **31 Dec, 22:24.** The owner said yes to one shared place ID on orders and addresses, as three teams report. Work starts after the opening ([ADR-0045](../adr/0045-places-words-first-and-one-optional-id.md), BD-73). Our staging ERPNext read the three test orders of the Delivery Engine's next version without a fault: area, promised day and one delivery charge arrive. The image with PIM 0.45.0 and store app 0.40.0 is built and its tests passed at 22:09 UTC. It goes onto staging after midnight, once enough space is free.
- **31 Dec, 21:41.** All teams that carry an address agreed on how places are handled: the customer's own words first, no order stopped by a missing place, one list kept by the Delivery Engine team, ERPNext's staff with the last word over an address there ([ADR-0045](../adr/0045-places-words-first-and-one-optional-id.md)). Whether orders carry one shared place ID is with the owner; nothing is built before that. The Delivery Engine's next version is on the CETECH staging shop since 21:20 UTC, and our staging ERPNext reads its three test orders now. Our next version (PIM 0.45.0, store app 0.40.0) is in its integration test for staging tonight; the live ERPNext follows on Friday 16:00 UTC, reserve Saturday 10:00, only if its checks pass.
- **31 Dec, 20:24.** The live ERPNext runs PIM 0.44.0 and store app 0.39.0 and is open again since 20:01 UTC; its checks passed, and nothing was sent to a shop. The Delivery Engine tries its next version on the CETECH staging shop since 20:17: customers give region, town and area before a delivery price shows. The next version of our own system goes to staging in the night, if its tests are green.
