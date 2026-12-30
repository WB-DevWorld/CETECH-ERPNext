# Launch readiness: what of ERPNext, the PIM and the Bridge is proven, and how

**Checked 25 December 2026, up to 23:58 Ghana time (UTC).** Asked for by the owner that evening. This page is about our three repositories. The list of all teams is [the storefront team's](https://github.com/WB-DevWorld/Complicated-Storefront/blob/claude/project-thread-y0ladg/docs/status/READINESS.md). What changes from hour to hour is in the [launch status](LAUNCH_STATUS.md).

**The answer: the opening version works from end to end on a practice system, with the rules for staff below. It is not yet launch-ready, because it has not run on staging, and no order has gone through on production.**

**How it was checked.** "Walked" means: done on 25 December on a practice system with PIM 0.34.0 and Bridge 0.28.1, a real Medusa 2.24.3 and a pretend Paystack, and followed into the books. The walks can be repeated: [Journeys](../../sites/journeys/README.md). They now run with the repairs of [Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139): 64 of 64 checks as they should be.

**The words:** Not started, In progress, Implemented, Integrated, Testing, Passed, Blocked, Deferred. Passed is kept for production, or for staging where production comes later. So nothing walked says more than Testing.

## P0: needed on the opening day

| Part | Status | Proof | Open, and the next step | Who |
|---|---|---|---|---|
| Opening version on production | **Blocked** | 2,604 tests, none failed; rehearsed on a copy of production | Staging cannot be reached; then production on Sunday, on the owner's word | Owner, then us |
| Goods: counted, costed, approved | **Blocked** | 29 products wait for review on production | Real costs; a second person approves | Owner, shop staff |
| Product to the shops, prices, tax lines, stock | **Testing** | Walked, two shops, Not Sold On too | Same on staging, then the 29 products | Us |
| Paystack order to the books | **Testing** | Walked to a paid invoice. One order on staging on 24 December, with an earlier version | One order on staging and one on production | Us, Medusa |
| Mobile Money by hand | **Testing** | Walked: confirmed and refused. No draft before staff confirm | One of each on staging | Medusa, us |
| Paid twice, told twice, read twice | **Testing** | Walked: one order, one draft, one payment | None for the opening | Us |
| Refund, cancelled order | **Testing** | Walked in six ways. A person is told each time; nothing is booked by itself | One real refund on the opening day | Shop staff |
| Till: sale, return, closing | **Testing** | Walked, on the real screen too, with a cashier's rights as on production | The shift of November has to be closed. No sale since the update of 24 December | Shop staff |
| The last piece | **Testing** | Walked: two kept back protect the shops; the till can still sell what a web order waits for | A named person looks through the drafts | Owner |
| Who is called when something breaks | **Not started** | None | Names for the day | Owner |

## P1: needed to run the business

| Part | Status | Proof | Open, and the next step | Who |
|---|---|---|---|---|
| Order sent in parts | **Testing** | Fault found and repaired: each part's invoice took the whole tax and fee | Until the release: one invoice for each order | Us |
| Messages from Medusa as they happen | **Testing** | Fault found and repaired: every one was refused. Orders are read on a timer all the time | Staging with a secret, after the release | Us |
| Two companies in one basket | **Testing** | Walked: two drafts after a person's word | One payment for both stays off | Us |
| Matlao plans | **Testing** | Walked: right company, no VAT, own account | One on staging | Medusa, us |
| Wholesale: quotation, credit, 30 days | **Testing** | Walked by staff in ERPNext | Lists at the shop wait for Medusa ([issue 64](https://github.com/WB-DevWorld/CETECH_Medusa/issues/64)) | Us, Medusa |
| Quantity prices at Medusa | **Testing** | Walked: ten at the lower price | On staging | Us |
| Companies kept apart | **Testing** | Walked: 11 kinds of record and report | Again with the real roles when more staff get a login | Us |
| Stock moved, stock counted | **Testing** | Walked: the shop's figure follows | None | Us |
| Customer brings goods back | **Testing** | Walked: quarantine, credit note, shelf, money back | Correct tax and fee by hand on a part, until the release | Us |
| Store down, answer lost | **Testing** | Walked: waits and arrives; never fulfilled twice | None | Us |
| Buying: request, quotation, order, receipt, units, landed cost | **Testing** | Walked on 26 December on the practice system, as a buyer, a storekeeper and an accounts person: five journeys, 47 checks, with the rule that a bill needs an order and a receipt. The set-up ([`erpnext/buying`](../../erpnext/buying/README.md)) has run there and nowhere else. Later that day it gave "Goods Received, To Check" the Warehouse Type Receiving (run twice there: three changes, then none), and the journey reads it | The set-up on staging. The store app refusing a warehouse of that type as a shop's shelf: being added to the Bridge, and on 26 December it still took one. The owner's word on who gets which role, which goods are inspected on arrival, and whether a bill includes damaged pieces | Owner, us |
| A customer asks for goods we do not have | **Testing** | Walked on 26 December on the practice system, with the PIM and the Bridge as they stood that morning, unreleased, as a sales person, a buyer, a storekeeper and a cashier: one journey, 16 checks. Two customers' pieces on one draft Material Request, a closed request takes its pieces off, a broken piece does not count as arrived, and the customer is told once all of hers are on the shop's shelf | Goods on a Material Request that were then bought at the market for cash stay counted as coming until the buyer stops the request: a repair in the Bridge, or a line for the buyers. The note under the bell, which needs a worker. Staging | Us |
| A product new to us: from a customer's request to the till, then to the web shop | **Testing** | Walked the same day as one product through five journeys, 46 checks, each step by the login whose work it is: the same product offered instead of a second one, the stock item made by the PIM, General details and the company SKU, sold at the till while no online shop has it, the pack's text checked by a person with the AI off, words and ten search phrases for one shop only, the product held until the shop's delivery set-up is checked, then ordered, paid and handed over. The delivery choices were read from a real Medusa 2.24.3 | Nothing an AI provider does was walked. The search phrases reach Medusa only with Send Each Shop's Own Words ticked (four rows down). "Pick-up only" reaches Medusa one round after the product. Staging, with real staff | Us |
| The shops' door for what customers ask | **Testing** | Walked the same day over HTTP with a shop's own login: 12 checks, all as they should be since the store app's repair that day (11 before it). A login without the role is refused, a request is written down once, a number another shop used is refused | A Medusa shop that is paid for several companies could not be given its Company for Orders, so its door had nowhere to put a request: repaired in the Bridge (its pull request 147) and walked again. A real storefront at the door; the shops' teams build against `docs/CUSTOMER_REQUESTS.md` in the Bridge. Staging | Us, the shops' teams |
| A shop's line for several customers, without names; erasing a customer | **Testing** | Walked on 26 December in the second walk, with the Bridge as it stood in its folder by then, unreleased, over HTTP with a shop's own login and as a buyer, a storekeeper and a System Manager: one journey, 10 checks. A line for three customers keeps no name, phone or email; a fourth joins and the draft Material Request follows; after the buyer's submit the numbers stay and the shop is told why; once the goods are on the shelf the line says that the shop tells its customers, and the shop says that it has. A customer who gave her name is erased: her request names nobody, her neighbour's is untouched | Walked again after the repair by the Medusa shop's own door. A line taken back by its shop (quantity 0) is built and has its tests, and was not walked. Staging | Us |
| An order the customer collects | **Testing** | Walked the same day as a sales person, a PIM Manager and a System Manager: one journey, 16 checks, all as they should be since the store app's repair that day (15 before it). Ready to Collect is offered only for a submitted order that is collected, a PIM Manager is refused, and the last day stands on the order and on the store app's first page. A real Medusa 2.24.3 took the fulfilment with the mark and the last day in its `metadata` (HTTP 200) and kept both. The Delivery Note made no second fulfilment and was not stopped. What a shopper can buy was right after every step | Medusa refuses the store app's key the mark that the order was collected (HTTP 403, `not_allowed`), so staff mark it in Medusa by hand. Since 28 December Medusa's staging gives the key that right (issue 204); nobody has tried it there yet. The line that tells staff so ended "then say It arrived", which a refused change neither offers nor takes: repaired in the Bridge (its pull request 147), and walked: marked in Medusa by hand, then Try again now, and nothing is sent twice. An order past its last day, a WooCommerce shop and the Delivery Engine were not walked. Staging | Us, Medusa's team |
| A paid order that submits itself | **Testing** | Walked the same day: one journey, 9 checks. A PIM Manager may not tick the box; a System Manager does. An order paid through the payment service is submitted within five minutes, and its payment stays a draft for a person. Money taken by hand, an order that is not paid, an order from before the tick and one that ERPNext refuses are left for a person, each with one plain comment, and are not tried again | ERPNext takes a Sales Order for goods that are not on the shelf, so the store app now looks at the shelf first: a paid order whose goods the till sold meanwhile is left for a person, with the warehouse, the Item and both numbers (walked after the repair). The other reasons an order is left for a person, a WooCommerce shop, and the round by the clock were not walked. Staging | Us |
| Each shop's own words, and where wholesale begins, at Medusa | **Testing** | Walked the same day with the lantern of the product cycle, read back from the real Medusa each time: one journey, 7 checks. With Send Each Shop's Own Words ticked, Medusa holds the Matlao shop's title, words and ten search phrases under that shop's sales channel alone. Quantity prices arrive as steps; with Say Where Wholesale Begins ticked the last step has no end and the variant says that wholesale begins at 31. Unticked, the shop is as it was | The company's own SKU beside each seller (`sku` in `cetech_sellers`) was not walked: the practice shop has one company selling each product. The storefronts read what is sent. Staging | Us, Medusa's team |
| Pictures of a selling unit (PIM D77) | **Testing** | Walked the same day as an Editor, with the PIM as it stood in its folder, unreleased: one journey, 5 checks. A brush sold by the piece and by the carton: the page advises a picture of the carton, a sales person may not mark one, a way the product is not sold is refused, and after the Editor's mark other apps are given that picture for the carton | The store app does not read the marks yet, so no shop shows them. Pictures refined by AI (PIM D78) cannot be walked on the practice system, which has no AI provider. Staging, with real staff | Us |
| Restore from the real store of copies | **Not started** | Tried on test copies only | A read-only key and a day ([R-16](../knowledge/RECOMMENDATIONS.md)) | Owner, us |
| Seven businesses with tills of their own | **In progress** | Scripts, rehearsed | Cut-over on 1 January | Owner, us |

## P2: after the opening

| Part | Status | Note |
|---|---|---|
| Dispatch board, riders | **Implemented** | Off. Never on staging. Not to be switched on before the version after 0.37: until then ERPNext refuses the cash a rider writes down, and a failed delivery has no way on |
| Dollar orders, day's rate | **Implemented** | Off. How they are paid is the owner's decision |
| Shared picture store | **Implemented** | Off. Waits for the storage |
| Services and bookings in ERPNext | **Not started** | Matlao holds bookings. No record of them reaches ERPNext, and nobody has asked for it yet |
| Loyalty, memberships, rewards | **Not started** | One design with the storefront team first |

## What staff must do until the repairs are out

What the [rules for the people at the shop](../runbooks/OPENING_DAY_2026-12-28.md) name after *Older version* (rules 3, 4, 11 and 12 above all), while a site runs an older version; and its rule 10 in every version.

## Risks we carry into the opening

1. The version meets staging for the first time a day before production. The rehearsal on a copy lowers this.
2. A cashier sells a piece that an online customer has paid for. Two pieces are kept back; rule 5.
3. A part of an order is invoiced by itself. Rule 11; repaired in store app 0.30.0.
4. Real Paystack has not been used with real money.
