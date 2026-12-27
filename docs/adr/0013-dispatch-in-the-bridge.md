# ADR-0013: Fulfilment routing, the dispatch board and the rider page live in the Commerce Bridge

- Status: Accepted (24 Dec 2026). Frank, 24 Dec 2026, asked that ordinary technical decisions be made without him; where these pages live is one (open since the 17 Dec list of remaining work, item 6, and question Q9 of the fulfilment blueprint of 20 Dec 2026). Not part of the 26 December launch.
- Date: 2026-12-24

## Context
After ADR-0011 the shop company (Consolidated Businesses) sells, packs and delivers every customer order. Three pieces of work were planned and had no home yet:

- the **fulfilment router**: for each paid order line, whether it leaves from the shop's shelf, is supplied for that order by the business that owns it, is shipped direct by a supplier, or needs a person;
- the **dispatch board**: packed orders (submitted Delivery Notes) put into a rider's run;
- the **rider page**: what a rider sees on a phone for a run, where a delivery is marked done, with the customer's delivery code and any cash collected.

The options were a new Frappe app (`cetech_dispatch`) or folders in the Commerce Bridge.

## Decision
1. They live in the Commerce Bridge, in one folder, `cetech_commerce_bridge/dispatch/`, with its own settings page, **Bridge Dispatch Settings**, every switch off at first.
2. ERPNext's own documents carry the work: Sales Order, Delivery Note, Delivery Trip (one run), Delivery Stop (one drop, Visited), Driver, Vehicle, Payment Entry. The Bridge adds only the router's plan, the run's link and delivery codes, and the rider page.
3. Decisions that are Frank's are settings, so building does not wait: who packs orders, whether riders collect cash, and the most cash one rider may hold in a day. Whether VAT is charged on the delivery fee stays with the accountant and is not touched here.
4. A rider opens a run by a link that works for a set number of hours and only for that run; the link's secret is stored only as a hash. Riders need no ERPNext login.

## Why
- The router has to run where orders come in, and orders come in through the Bridge (ADR-0009, fulfilment blueprint). Putting it elsewhere would mean two apps reading the same order.
- Marking a stop Visited is what tells Medusa the order arrived (`medusa/shipping_news.py`), so the rider page and that message belong together.
- A new app means a new repository, CI, release tag, manifest line and image change: weeks of release work for a few files. It can still be split out later; the folder has no imports from the rest of the Bridge other than its settings, hooks and `medusa/shipping_news.py` through ERPNext's own documents.

## Consequences
- The Bridge's tests guard that, with Bridge Dispatch Settings off, no order, Delivery Note or trip changes.
- Couriers (Yango first, Bolt backup, Uber; Frank, 5 Dec 2026) are a later slice in the same folder; a courier booking becomes a Shipment.
- Delivery prices stay with Delivery HQ (ADR-0012); the router never prices.

## Since then
- 27 December 2026: walked on the screens for the first time and rewritten on the same decision. The board and a run are pages of Orders and Shops; a delivery that failed is kept on the run and the order goes out again; the most cash is what a rider holds, not what they took in a day; accounts count and book it in one press. The draft Payment Entry of cash at a door is the one record written without the presser's own rights, because a rider has no login; it stays a draft until accounts have counted. Page: `docs/DISPATCH.md` in the Bridge.
