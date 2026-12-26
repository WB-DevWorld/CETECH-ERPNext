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
| Buying: request, quotation, order, receipt, units, landed cost | **Testing** | Walked on 26 December on the practice system, as a buyer, a storekeeper and an accounts person: five journeys, 47 checks, with the rule that a bill needs an order and a receipt. The set-up ([`erpnext/buying`](../../erpnext/buying/README.md)) has run there and nowhere else | The set-up on staging. The owner's word on who gets which role, which goods are inspected on arrival, and whether a bill includes damaged pieces | Owner, us |
| A customer asks for goods we do not have | **Testing** | Walked on 26 December on the practice system, with the PIM and the Bridge as they stood that morning, unreleased, as a sales person, a buyer, a storekeeper and a cashier: one journey, 16 checks. Two customers' pieces on one draft Material Request, a closed request takes its pieces off, a broken piece does not count as arrived, and the customer is told once all of hers are on the shop's shelf | Goods on a Material Request that were then bought at the market for cash stay counted as coming until the buyer stops the request: a repair in the Bridge, or a line for the buyers. The note under the bell, which needs a worker. Staging | Us |
| A product new to us: from a customer's request to the till, then to the web shop | **Testing** | Walked the same day as one product through five journeys, 46 checks, each step by the login whose work it is: the same product offered instead of a second one, the stock item made by the PIM, General details and the company SKU, sold at the till while no online shop has it, the pack's text checked by a person with the AI off, words and ten search phrases for one shop only, the product held until the shop's delivery set-up is checked, then ordered, paid and handed over. The delivery choices were read from a real Medusa 2.24.3 | Nothing an AI provider does was walked. The search phrases do not reach Medusa yet. "Pick-up only" reaches Medusa one round after the product. Staging, with real staff | Us |
| The shops' door for what customers ask | **Blocked** | Walked the same day over HTTP with a shop's own login: 12 checks, 11 as they should be. A login without the role is refused, a request is written down once, a number another shop used is refused | A Medusa shop that is paid for several companies cannot be given its Company for Orders ("The account ... belongs to another company"), so its door has nowhere to put a request. A repair in the Bridge, then that shop's door again | Us |
| Restore from the real store of copies | **Not started** | Tried on test copies only | A read-only key and a day ([R-16](../knowledge/RECOMMENDATIONS.md)) | Owner, us |
| Seven businesses with tills of their own | **In progress** | Scripts, rehearsed | Cut-over on 1 January | Owner, us |

## P2: after the opening

| Part | Status | Note |
|---|---|---|
| Dispatch board, riders | **Implemented** | Off. Never on staging |
| Dollar orders, day's rate | **Implemented** | Off. How they are paid is the owner's decision |
| Shared picture store | **Implemented** | Off. Waits for the storage |
| Services and bookings in ERPNext | **Not started** | Matlao holds bookings. No record of them reaches ERPNext, and nobody has asked for it yet |
| Loyalty, memberships, rewards | **Not started** | One design with the storefront team first |

## What staff must do until the repairs are out

Rules 3, 4, 9 and 10 of the [opening day page](../runbooks/OPENING_DAY_2026-12-28.md).

## Risks we carry into the opening

1. The version meets staging for the first time a day before production. The rehearsal on a copy lowers this.
2. A cashier sells a piece that an online customer has paid for. Two pieces are kept back; rule 4.
3. A part of an order is invoiced by itself. Rule 9.
4. Real Paystack has not been used with real money.
