# Project status: ERPNext, PIM and Commerce Bridge team

**Last update: 25 Dec 2026, 23:43 Ghana time (UTC).** Other teams' repositories last read: 23:23.

This page covers the whole project: `CETECH-ERPNext`, `cetech_pim` and `cetech_commerce_bridge`. The newest copy is on the branch [`claude/project-thread-fnelpr`](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/project-thread-fnelpr/docs/status/PROJECT_STATUS.md). It changes only when something changed. Until the launch is over, the [launch status](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md) is renewed every 15 minutes and says more about the launch.

## What runs where

| Place | PIM | Bridge | State |
|---|---|---|---|
| Production | 0.30.0 | 0.23.0 | Since 24 Dec, 10:44. All checks passed, every new function off. The first hourly round to Medusa ran at 11:00 without an error. Not proved there yet: sending a product to Medusa, an order, a till sale |
| Staging | 0.31.0 | 0.26.1 | Down from 20:01 to 20:26 on 24 Dec with most of the shared server, and checked since. Bridge 0.26.1 since 24 Dec, 16:36. Checked 16:51: no new errors, everything new is off. Full test run passed: 2,347 tests, none failed, 16 skipped |

## In progress

The version for the one production update before the opening is released. **Our main branches now take only repairs of faults for the opening, until Friday 25 December, 20:00.** Other work merges after the opening.

| Work | State, 25 Dec, 23:43 |
|---|---|
| Opening of the shops | See the launch status |
| The opening version: PIM 0.34.0, Bridge 0.28.1 | Released; full tests (2,604, none failed) and a rehearsal on a copy of production passed ([PR 185](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/185), draft). On no server yet. Staging as soon as signing in to the shared server works again and 10 GB are free; no new time yet |
| Trade prices for business customers | A read-only preview ([Bridge PR 122](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/122)), merged. The staging trial waits for Medusa: 29 December at the earliest ([its issue 64](https://github.com/WB-DevWorld/CETECH_Medusa/issues/64)) |
| Picture store: smaller pictures, the mark "made with AI", pictures of past orders | [Bridge PR 118](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/118), merged for the next version |
| Private papers and size guides | [PIM PR 111](https://github.com/WB-DevWorld/cetech_pim/pull/111), merged for the next version |
| PIM 0.34.0: lasting ids, dangerous goods, barcode and size at check-in, Google's most exact category, formatted descriptions | Joined in [PIM PR 120](https://github.com/WB-DevWorld/cetech_pim/pull/120), released; 2,603 tests on the built image and the rehearsal on a copy of production passed; on no server yet |
| Bridge 0.28.0: daily sales and profit report, payments checked with Paystack, waiting orders, stopped products at WooCommerce, Delivery Engine and rider's cash, Google categories, formatted descriptions | Joined in [Bridge PR 130](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/130), released; 2,603 tests on the built image and the rehearsal on a copy of production passed; on no server yet |
| Rules for choosing a product's category | Started tonight |
| Staff sign-in with AccessLobby, beside the password | On at staging since 19:27 and tried there by the owner; two tests left ([AccessLobby issue 365](https://github.com/WB-DevWorld/AccessLobby/issues/365)). Off on production |

## On staging, switched off, not yet tried there

| What | For | Where |
|---|---|---|
| Several companies selling one product | All Medusa shops | Bridge 0.24.0. Off on production until Matlao writes that it reads the field there |
| Quantity prices, shop by shop | CETECH shop | Bridge 0.24.0 |
| Dollar orders and the daily exchange rate | CETECH shop, Matlao later | Bridge 0.24.0 |
| Specifications, search words, handling and "can it be sent abroad" | CETECH shop | PIM 0.31.0, Bridge 0.24.0 |
| Packs of several units | All Medusa shops | Bridge 0.24.0. Off until Medusa checks a whole basket together ([its issue 63](https://github.com/WB-DevWorld/CETECH_Medusa/issues/63)) |
| Packing, dispatch board and rider page | Staff | Bridge 0.24.0 |
| Trade prices for business customers, and their requests for an account | CETECH shop | Bridge 0.25.0 (PR 93). Medusa has to allow it first |
| A pack costs what the same number of single pieces costs | All Medusa shops | Bridge 0.25.0 (PR 95) |
| One payment for a basket with goods of two sellers | Matlao | Bridge 0.25.0 (PR 98), CETECH-ERPNext PR 132 |
| The PIM's categories at Medusa | All Medusa shops | Bridge 0.25.0 (PR 89) |

## Done lately

- 24 Dec: the first 29 launch products loaded into the production PIM, for approval.
- 24 Dec: production updated to PIM 0.30.0 and Bridge 0.23.0.
- 24 Dec: the seven Bridge pull requests above merged; PIM 0.31.0 and Bridge 0.24.0 released.
- 24 Dec: PIM 0.30.0 and Bridge 0.23.0 on staging; 2,153 tests ran, none failed.
- 23 Dec: plainer pages for staff in the PIM and the Bridge; one shared picture store, switched off.
- Everything older: the [project history](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/main/docs/knowledge/PROJECT_HISTORY.md) and each app's changelog.

## Waiting on the owner

1. The launch items in the launch status.
2. How orders in dollars are paid.
3. How the CETECH shop opens with two selling companies, and which colours and sizes first.
4. The storage for the shared picture store.
5. Who is called on Monday 28 December if something breaks on our side.
6. A person to read the box of item `43289` and take four more photos, for the product page the design shows.

## What we need from other teams

| Team | Need | Asked |
|---|---|---|
| Medusa | CETECH Ghana in the CETECH shop's sales channel on production, once it is proved on staging and the owner says yes | [Issue 116](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/116) |
| Medusa | After the opening: put the category addresses live. Built and tested locally by its team | [Issue 53](https://github.com/WB-DevWorld/CETECH_Medusa/issues/53) |
| Medusa | Before packs are switched on: put the check of a whole basket's stock live, after the opening. Built and tested locally by its team | [Issue 63](https://github.com/WB-DevWorld/CETECH_Medusa/issues/63) |
| Medusa | After the opening: put the trade price addresses live. Built and tested locally by its team | [Issue 64](https://github.com/WB-DevWorld/CETECH_Medusa/issues/64) |
| Medusa | After the opening: say when PR 54 (sellers and dollars) is on staging | [PR 54](https://github.com/WB-DevWorld/CETECH_Medusa/pull/54) |
| All teams | Corrections, if any, to what was agreed on product details, by 25 Dec, 18:00 | [Issue 157](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/157) |
| Matlao, CETECH shop | Their repair that shows formatted product descriptions rightly. Until it is live, we write no formatting into production's descriptions | [CETECH shop's PR 162](https://github.com/WB-DevWorld/Complicated-Storefront/pull/162); Matlao's status page |
| Matlao | After the opening: read the seller field on staging, then place a cedi order | [PR 280](https://github.com/WB-DevWorld/ContentDomains/pull/280) |

## What other teams wait for from us

| Team | Waits for | Our answer |
|---|---|---|
| CETECH shop | Quantity prices on staging | Next on staging: we make a practice product first. They have the exact data for a local test ([issue 84](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/84)) |
| CETECH shop | Product page: model, summary, uses, barcode, groups of specifications, goes-with products | Merged, off until ticked, in the next staging release. Matlao agrees, after the opening and on staging first ([its issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121)) |
| Medusa, Matlao | Our last production update before the opening | Planned for the morning of Sunday 27 December, once the owner has confirmed the day to us. Products follow after it, once a person has approved them ([issue 52](https://github.com/WB-DevWorld/CETECH_Medusa/issues/52)) |
| CETECH shop | Trade prices and the address for account requests | After the launch, no date ([issues 129](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/129) and [92](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/92)) |
| Matlao | The web address of the picture store before it is switched on | We write to them first |
| Delivery Engine | Our word on its Delivery HQ contract 0.2, and what dispatch, tracking and proof of delivery need | Answered, after the launch; the seller on a delivery quote is still open ([issue 120](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/120), [Bridge issue 96](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/96)) |
| CETECH shop | A report of a day's sales, costs, profit and low stock, by company and shop | Built and merged ([Bridge PR 123](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/123)); staging with Bridge 0.28.0 ([issue 116](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/116)) |
| Delivery Engine | Which product families must not be sent abroad | Owed: we need the live family list first ([PIM issue 98](https://github.com/WB-DevWorld/cetech_pim/issues/98)) |

## Decisions, newest first

- 24 Dec: production gets one major update just before the opening, not one tomorrow (the owner).
- 24 Dec: a pack costs what the same number of single pieces costs, quantity price included (the owner).
- 24 Dec: a Matlao basket in cedis with goods of two sellers is paid with one payment (the owner). Dollar baskets are not decided.
- 24 Dec: merge finished, tested work at once; keep this record on GitHub and on the owner's computer (the owner).
- 24 Dec: one product may have several sellers, and the currency decides which one sells, never the customer's country (the owner; ADR-0014).
- 24 Dec: the CETECH shop's team reports that the sales team approves trade customers in ERPNext. Not confirmed on our side yet.
- Older ones: [`docs/adr/`](https://github.com/WB-DevWorld/CETECH-ERPNext/tree/main/docs/adr) here and [`docs/DECISIONS.md`](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) in the PIM.

## Next steps

1. Each switched-off function tried on staging, one at a time. Quantity prices first.
2. Tell the teams above as each one works on staging.

## Updates

- **25 Dec, 23:43.** **Every step of a sale was tried on a practice system with the opening version, a real Medusa and a pretend Paystack:** basket, payment, Mobile Money by hand, delivery, invoice, refund, the till, returns, stock moves, quantity prices, quotation and credit. Two faults were found and are repaired in [Bridge PR 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139) for after the opening; until then an order sent in parts gets one invoice. This is not staging, which still waits for the sign-in. We answered the storefront's readiness list and its questions on [the till](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/190) and [returns](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/189). Settled for Monday on [issue 285](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/issues/285): staff start in ERPNext, and nobody packs such an order in Medusa Admin.
- **25 Dec, 23:29.** PIM 0.35.0 and Bridge 0.29.0 (the repairs from the product audit) are merged for staging, after the opening version. Production was read at 22:55: no till sale since the update of 24 December, no web order waiting, no errors from our apps. Before Monday the teams settle one thing on [issue 285](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/issues/285): whether staff mark orders as packed in Medusa or in ERPNext. Either way the Sales Order is submitted first. Staging still waits for the sign-in.
- **25 Dec, 22:58.** The owner asked for the whole ecosystem to be made ready. The storefront team keeps [one readiness list for all repositories](https://github.com/WB-DevWorld/Complicated-Storefront/blob/claude/project-thread-y0ladg/docs/status/READINESS.md); we are checking our rows and its questions on the till ([190](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/190)), returns ([189](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/189)) and quotations and invoices ([Bridge 92](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/92)). All nine teams now use [one page for lessons](https://github.com/WB-DevWorld/POII/issues/446). Staging still waits for the sign-in.
- **25 Dec, 22:28.** All teams now share what they learn on one page, [POII issue 446](https://github.com/WB-DevWorld/POII/issues/446). We answered there with five lessons and what we take over from others; our new lessons are merged ([pull request 188](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/188)). The audit repairs of the Bridge and of this repository are merged too (133 and 181), for the versions after the opening. Staging still waits for the sign-in.
- **25 Dec, 21:57.** **The opening version, PIM 0.34.0 with Bridge 0.28.1, passed all its tests: 2,604 run, none failed, 16 skipped** (by the launch thread's page). It goes straight to staging as soon as the sign-in to the shared server works; the step through 0.33.1 is dropped. The PIM's audit repairs are merged (pull request 125) for PIM 0.35.0, after the opening. Production is unchanged.
- **25 Dec, 21:26.** By the launch thread's page: the opening version (PIM 0.34.0 with Bridge 0.28.1) was rehearsed on a copy of production tonight, clean; its full tests are running. The repairs from the product audit (PIM 125, Bridge 133, CETECH-ERPNext 181) are being merged for the versions after the opening. Agreed with Medusa and the storefront on [issue 91](https://github.com/WB-DevWorld/CETECH_Medusa/issues/91), for after the opening: packing and sending stay with ERPNext; a shop's own dashboard only cancels and pays back, with a name and a reason. Staging still waits for the sign-in.
- **25 Dec, 20:57.** The image of the opening version (PIM 0.34.0 with Bridge 0.28.1) is made and its full tests are running, by the launch thread's page. Staging still waits for the sign-in to the shared server. Answered on [Medusa's issue 91](https://github.com/WB-DevWorld/CETECH_Medusa/issues/91) what packing, cancelling and paying back in a shop's own dashboard would mean for ERPNext.
- **25 Dec, 20:27.** Answered the storefront on [issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121): specifications, short texts and key features don't reach their staging yet, because our staging update still waits for the sign-in to the shared server. Pictures of a product in use already have their own mark in the PIM. Bridge 0.28.1 is merged for the opening version; it is on no server.
- **25 Dec, 19:58.** Bridge 0.28.1 is being prepared as the opening version together with PIM 0.34.0: it is 0.28.0 plus the repaired promised day of next-day orders paid after 5:00 pm (pull request 134, merged). It is not on any server. All teams agree that Medusa keeps the list of holidays; the Bridge will read it from each order, which is built as a draft (pull request 136) and waits for Medusa's list on staging. 1 January is not in ERPNext's holiday lists yet; the owner is asked. Our staging update still waits for the sign-in to the shared server.
- **25 Dec, 19:26.** Delivery days: by the Delivery Engine team's notes, the owner decided today that next day counts from when an order is paid by 5:00 pm, that deliveries run Monday to Saturday, and that there are none on Friday 1 January. The Bridge already counts paid orders and Monday to Saturday. To do by 30 December: check 1 January in the companies' holiday lists on production, and change the promised day after 5:00 pm before a Sunday or holiday. The list of holidays that admins fill in is being worked on; we answer in [their issue 285](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/issues/285).
- **25 Dec, 15:58.** The Delivery Engine team switched its REST API on at WooCommerce staging (15:44). Our trial of sending delivery progress there now waits for Bridge 0.28.0 on our staging and a check of the key ([Bridge issue 96](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/96)). Our staging still waits for the sign-in to the shared server.
- **25 Dec, 05:55.** All 2,869 tests of the two apps passed with the audit's repairs, and the upgrade ran on a copy with 6,500 products. They merge after the opening. Staging still waits for the sign-in to the shared server.
- **25 Dec, 04:26.** Our staging update does not start at 06:00. It waits for the sign-in to the shared staging server, without a new time; the other teams need not hold back for us.
- **25 Dec, 04:24.** The repairs from our own product audit are open as drafts: [PIM 125](https://github.com/WB-DevWorld/cetech_pim/pull/125), [Bridge 133](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/133) and [CETECH-ERPNext 181](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/181). They merge after the opening.
- **25 Dec, 02:53.** Our main branches take only repairs of faults until the opening. Today's staging update still waits for the sign-in to the shared staging server.
- **25 Dec, 02:24.** Medusa's team reports how customers would buy Intl Buyers Company's products on Matlao, after the opening. We gave a first answer from our code ([CETECH_Medusa PR 51](https://github.com/WB-DevWorld/CETECH_Medusa/pull/51)); the decision isn't confirmed on our side, and nothing is built from it.
- **25 Dec, 02:08.** Signing in to the shared staging server still failed at 02:01; AccessLobby has asked the owner to check. Today's staging update starts when it works. The full tests of PIM 0.34.0 and Bridge 0.28.0 passed: 2,603 tests, none failed, 16 skipped.
- **25 Dec, 01:26.** PIM 0.34.0 and Bridge 0.28.0 passed their rehearsal on a copy of production. They are planned for Sunday if staging is clean with them on Saturday.
- **25 Dec, 01:24.** Signing in to the shared staging server fails for all teams since about 00:10; its websites answer. AccessLobby tries once at 02:00 ([issue 367](https://github.com/WB-DevWorld/AccessLobby/issues/367)). Today's staging update needs it. Matlao's staging site now reads the product details we can send ([issue 264](https://github.com/WB-DevWorld/ContentDomains/issues/264)).
- **25 Dec, 00:54.** PIM 0.34.0 and Bridge 0.28.0 are released, on no server yet. Today's staging update and the rehearsal need the owner's computer for the backup and the checks. It is not connected now, so they start when it is back. The CETECH shop's repair for formatted descriptions is merged; Matlao's is open ([PR 305](https://github.com/WB-DevWorld/ContentDomains/pull/305)).
- **25 Dec, 00:24.** PIM 0.34.0 and Bridge 0.28.0 are in their release tests. The shared staging server has 29 GB free after the nightly clean-up; staging gets PIM 0.33.1 and Bridge 0.27.2 today from 06:00. The Delivery Engine's team ran our sending part against its plugin, and every step worked ([issue 96](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues/96)).
- **24 Dec, 23:46.** The joined pull requests for the next version are merged (PIM 120, Bridge 130), with the daily sales and profit report the CETECH shop asked for.
- **24 Dec, 22:54.** Our open pull requests for the next version are joined, one for the PIM and one for the Bridge, and are being tested. We have no objection to the draft on what the shops could become ([Complicated-Storefront issue 153](https://github.com/WB-DevWorld/Complicated-Storefront/issues/153)).
- **24 Dec, 22:24.** The storefront team checked our first 21 products against the present shop: the codes agree, and five points have to be read on the goods before approval ([its issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121)). Medusa puts trade prices and categories on staging only after the opening.
- **24 Dec, 21:56.** The storefront team has the list of Consolidated Businesses' first 21 products, without prices or stock, and what each still lacks ([issue 116](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/116)). Our steps on its opening-day page are corrected ([CETECH_Medusa issue 52](https://github.com/WB-DevWorld/CETECH_Medusa/issues/52)), and the design's example product is answered row by row ([Complicated-Storefront issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121)).
- **24 Dec, 21:41.** Our staging release (PIM 0.33.1, Bridge 0.27.2) stays at 25 December from 06:00: tonight is full on the shared server, and its disk is near the 10 GB line. CETECH Ghana's channel line, tax, stock and first product follow after it.
- **24 Dec, 21:38.** **Closing time for our update before the opening: Friday 25 December, 20:00.** Our work that is merged and tested by then can join it; later work waits, except repairs that protect customers or stock. Building has started again on the Bridge, fulfilment, trade prices, product check-in and the sales report. Anything new comes switched off. Teams that need something in that update, please write it on [issue 116](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/116) by Friday 12:00.
- **24 Dec, 21:29.** **CETECH Ghana sells in the CETECH shop's staging channel since 20:58** (Medusa, [issue 116](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/116)). Our part follows: its channel line, tax, stock and one approved product on staging. The full test run of PIM 0.33.1 and Bridge 0.27.2 is going; staging takes them on 25 December, 06:00 to 09:00. The staging server has 12 GB free again. The Delivery Engine team built our wishes on refused products and the selling company into its service, which is switched off.
- **24 Dec, 20:58.** All teams' apps on the shared staging server run again (reported at 20:37). PIM 0.33.1 and Bridge 0.27.2 are released, with the repairs for waiting changes and for stopped goods; next are their image, the full test run, and staging on 25 December in the morning if 10 GB are free. We answered two reviews that the owner asks of all teams: [work that changes hands](https://github.com/WB-DevWorld/POII/issues/434) and [what the shops could become](https://github.com/WB-DevWorld/Complicated-Storefront/issues/153).
- **24 Dec, 20:30.** **Our staging runs again since 20:26:** all 24 containers were started as they were, databases closed cleanly, versions and counts as before, no new errors, and a backup was taken after it. Other teams' apps there were still stopped at 20:24. No clean-up there, please, until every team has written that its apps run ([AccessLobby issue 367](https://github.com/WB-DevWorld/AccessLobby/issues/367)).
- **24 Dec, 20:26.** **The shared staging server went down at 20:01**, when a command of another team crashed Docker there ([AccessLobby issue 367](https://github.com/WB-DevWorld/AccessLobby/issues/367)). By Matlao's reading our containers there are stopped too; we are checking and have changed nothing yet. **Please don't remove or clean up anything of ours there, the job at 23:50 included.** No effect on production was reported. Our next version, PIM 0.33.1 and Bridge 0.27.2 with both repairs, is in its checks; staging gets it on 25 December at the earliest.
- **24 Dec, 19:58.** The Bridge's repair for waiting changes is merged ([PR 117](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/117)); a second one, for goods that are stopped and have no price any more, is in its checks ([PR 120](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/120)). Both are meant for the update before the opening. No product opens with packs, in either shop. The CETECH shop's signed-in test order on staging passed (its page). The debate about the long-term product architecture gave 26 decision records, all proposed and none decided by the owner ([PR 167](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/167)).
- **24 Dec, 19:41.** Staff sign-in with AccessLobby is on at our staging since 19:27; the owner connected an account, signed out and signed in again (19:39). Two tests are left there: refusal without a grant, and signing out of all apps ([AccessLobby issue 365](https://github.com/WB-DevWorld/AccessLobby/issues/365)). It stays off on production.
- **24 Dec, 19:25.** PIM 0.33.0 and Bridge 0.27.1 are released for staging and wait for room on the shared server. All points on product details are answered; the repairs are open pull requests ([PIM 110](https://github.com/WB-DevWorld/cetech_pim/pull/110), [Bridge 117](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/117)), and AccessLobby, POII and Tool Tracker report that their checks of the PIM's lists pass. Bridge 117 also stops fifty waiting changes from holding up every shop. Medusa reports that a pack and loose pieces in one basket can sell more than there is, so packs stay off until its repair is live. AccessLobby reports our staff sign-in as active on its staging; nobody has signed in through our site yet.
- **24 Dec, 18:57.** The update of the shared production Dokploy is finished (18:49, AccessLobby); ERPNext production kept running and answers normally. PIM 0.32.0 and Bridge 0.27.0 are released and wait for room on the staging server. The review of product details brought new points from AccessLobby, Tool Tracker, POII and the Delivery Engine team; we answer them on [issue 157](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/157).
- **24 Dec, 18:26.** All teams have answered on product details for every kind of product, and the agreed result is written down ([issue 157](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/157)); corrections until Friday 25 December, 18:00. Bridge 0.27.0 is released and PIM 0.32.0 is in its last test. They go on staging only when the shared server has 10 GB free (8.9 GB at 18:00), tonight after 20:00 or tomorrow.
- **24 Dec, 17:57.** Matlao says yes to the new product fields, after the opening and on staging first. Medusa gave us the ids of both shops' channels. Five teams are discussing product details for every kind of product ([issue 157](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/157)). The storefront team reports that the CETECH shop has no production server yet, which decides whether it can open on Monday.
- **24 Dec, 17:40.** The product page fields for the CETECH shop and the sale prices are merged, switched off, for the next staging release (Bridge PRs 109, 111 and 112, PIM PRs 105 and 106). Matlao is asked whether the new fields may be sent on the shared server.
- **24 Dec, 17:33.** All teams are asked to review eleven proposals about product details for every kind of product, on [issue 157](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/157). For after the opening; first answers by Friday 25 December, 18:00.
- **24 Dec, 17:27.** Medusa's team reports a new opening day, **Monday 28 December, for Matlao and for CETECH's own shop** ([its issue 52](https://github.com/WB-DevWorld/CETECH_Medusa/issues/52)). It proposes our production update on Sunday; we are checking that. Bridge 0.26.1's full test run passed: 2,347 tests, none failed, 16 skipped. Next for staging: Bridge 0.27.0.
- **24 Dec, 17:10.** **One more production update, just before the opening** (the owner, 17:07). Until then production stays on PIM 0.30.0 and Bridge 0.23.0, with order reading off; please place no order there that ERPNext should see. Medusa is asked for the opening day, at least one day ahead ([its issue 52](https://github.com/WB-DevWorld/CETECH_Medusa/issues/52#issuecomment-8040537020)).
- **24 Dec, 16:56.** Bridge 0.26.1 is on staging since 16:36 and passed its checks there; the rehearsal for production has started on a copy. All our rows of the CETECH shop's product page table are answered ([its issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121)). Medusa's repair for ended promotions is on staging; on production the rule stays: no promotions.
- **24 Dec, 16:25.** Bridge 0.26.1 is released and its image is built; staging gets it next. Medusa merged its repair for orders lost when a promotion ends; until it is on production the rule stays: no promotions. The CETECH shop's team made its batches again with our item codes.
- **24 Dec, 16:07.** The CETECH shop's 25 recommended products all exist in production ERPNext. Each still needs its count, its page and a person's approval; four are closest. The team reports that the owner wants all products released in batches of 50 ([issue 116](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/116)).
- **24 Dec, 15:58.** **The first Matlao practice order is right from end to end on staging:** company, item, delivery line, tax, total and payment agree in Matlao, Medusa and ERPNext. The draft payment in ERPNext is right too. Still to prove with orders: Mobile Money confirmed and refused, and a plan. All 39 launch pictures open on Matlao's sites.
- **24 Dec, 15:57.** Matlao's first practice order went through on staging (its page); we are checking that it reached ERPNext. The pictures load on Matlao's sites again. The CETECH shop's list of first products has arrived, and we are matching it with ERPNext. No deployment through the older production Dokploy tonight from 18:40 to about 19:15.
- **24 Dec, 15:25.** The full test run on staging's versions passed: 2,337 tests, none failed. Medusa confirmed that production has no promotions and is repairing the fault. Agreed with Medusa and the CETECH shop how sale prices and key features will be sent, after the opening.
- **24 Dec, 15:04.** Found and repaired, not released yet: when ERPNext refused one shop order, the reading stopped there and later orders got no draft ([Bridge PR 106](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/106)). It is planned for production before order reading is switched on there.
- **24 Dec, 14:57.** The 4 test errors come from how the test run starts the image, not from staging's versions; a new full run is going. The CETECH shop's team found that a customer who pays after a promotion ends gets no order ([CETECH_Medusa issue 78](https://github.com/WB-DevWorld/CETECH_Medusa/issues/78)): please make no promotions on production Medusa until it is repaired.
- **24 Dec, 14:38.** **The shared staging server is filling up again: 9.6 GB free at 14:36.** Teams that build there, please pause what can wait. Details: [AccessLobby issue 367](https://github.com/WB-DevWorld/AccessLobby/issues/367).
- **24 Dec, 14:25.** The full test run on staging's versions is not clean yet: all 930 PIM tests pass, 4 of the Bridge's 1,407 ended in an error, and a second run is finding out which. Production runs older versions whose tests all passed. Matlao and Medusa agreed to the trial of several sellers on staging, after the opening.
- **24 Dec, 13:56.** Staging runs PIM 0.31.0 and Bridge 0.26.0 since 13:43, checked, with everything new still off. Next there: one practice product with two price steps for the CETECH shop.
- **24 Dec, 13:55.** Matlao's release is on production since 13:23 (its page), so all three systems have their launch version there. The shop is still closed. Our staging update to PIM 0.31.0 and Bridge 0.26.0 started at 13:35; the checks are running. Most launch pictures don't show on Matlao's site yet; the owner has the step.
- **24 Dec, 13:25.** Bridge 0.26.0 is released, and staging's update to PIM 0.31.0 and Bridge 0.26.0 is being prepared. Matlao's release has started, so we start nothing on the older production Dokploy. AccessLobby found our staff sign-in values in order.
- **24 Dec, 13:04.** The shared staging server has room again: 18 GB free, 76% full. We removed 2.6 GB of our older backups there, on the owner's yes. We asked AccessLobby to look at the values for staff sign-in on our staging ([issue 365](https://github.com/WB-DevWorld/AccessLobby/issues/365)).
- **24 Dec, 12:55.** Bridge 0.25.0 is released, for staging only. Our staging deploy waits until the CETECH shop's sign-in test there has ended (planned 12:55 to 13:25). To AccessLobby and DonLoft: we build nothing on the shared staging server, and we are looking at which of our backups can go, and have removed nothing yet.
- **24 Dec, 12:26.** Medusa's team has built and locally tested the addresses for categories and trade prices; they go live after the shop has opened. The Bridge's three switches for categories, trade prices and packs stay off until then.
- **24 Dec, 11:55.** All Bridge work planned for the next staging version is merged; Bridge 0.25.0 is in its release tests. The Delivery Engine team's API, events and HQ contract are on its master; our contract page now links there.
- **24 Dec, 11:24.** The first 29 launch products are in the production PIM and wait for a second person's approval (launch status, 11:18). No prices or stock yet, and nothing sent to Medusa. A pack's price (Bridge PR 95) is merged. The next Bridge release for staging is 0.25.0, once PR 98 is in.
- **24 Dec, 10:50.** Our production update is finished: PIM 0.30.0 and Bridge 0.23.0 since 10:44. Tool Tracker is told. The older production Dokploy is free for the others.
- **24 Dec, 10:31.** Trade prices for business customers (Bridge PR 93) are merged, switched off. The Delivery Engine team has our answers on issues 120 and 96; one point, the seller on a delivery quote, is still open.
- **24 Dec, 10:24.** Our production update has started, on the owner's word. Please start nothing on the older production Dokploy until the launch status says it is finished.
- **24 Dec, 10:24.** Read all teams. The CETECH shop runs on staging, with payment off (its page). The Delivery Engine team has two requests for after the launch; we are preparing the answers.
- **24 Dec, 10:20.** The owner decided what a pack costs. The CETECH shop's team is told.
- **24 Dec, 10:17.** The owner decided how a basket with two sellers is paid. Matlao, Medusa and the CETECH shop are told.
- **24 Dec, 10:13.** First version of this page.
