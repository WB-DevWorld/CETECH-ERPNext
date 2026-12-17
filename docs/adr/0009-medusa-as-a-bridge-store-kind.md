# ADR-0009: Medusa is a store kind of the Commerce Bridge

- Status: Accepted (Frank, 17 Dec 2026, answers to the handover questions: Medusa orders as draft Sales Orders; Medusa's stock with its own orders added back and 2 units per item held; PR 22 may be rebased and finished, tested on staging with sending off).
- Date: 2026-12-17

## Context
Frank chose (14 Dec 2026) a Medusa commerce core for online selling, with ERPNext and the PIM setting up master data and the Bridge moving data between them. Bridge draft PR 22 (`medusa/`) reads a Medusa admin API, sends stock and makes draft Sales Orders from paid Medusa orders. Until now ARCHITECTURE.md named only WooCommerce.

## Problem
A second kind of store must fit the same rules: one writer per kind of information, every outgoing change through the send list, nothing sent without Frank's switch, the PIM only through `cetech_pim/api.py`.

## Options considered
(a) A separate app for Medusa. (b) Medusa reading ERPNext directly. (c) A store kind inside the Bridge (`medusa/`, beside `woocommerce/`).

## Decision
(c). The Bridge owns everything about the Medusa connection, as it does for WooCommerce. The Medusa store itself (its code, its shops, its marketplace) is built elsewhere and is not part of this suite.

Ownership (one writer each, ARCHITECTURE.md §4):
- Products, content, pictures, CT codes: PIM. Items, prices, price lists, customer groups, stock, warehouses, costs, invoices, fulfilment: ERPNext. Medusa receives copies through the Bridge and is never a place where they are entered.
- Carts, checkout holds, online coupons, the order as placed and the start of a return: Medusa.
- Paid Medusa orders become **draft** Sales Orders, one per company, carrying the company, warehouse and cost centre of the Medusa stock location (placeholder names until Frank gives the real ones). Idempotent by Medusa order id.
- Stock sent to Medusa = the Bridge's figure (on hand, less reserved, less what is sold but not booked) **with Medusa's own open orders added back**, because Medusa already holds a reservation for them, **less a buffer of 2 units per item**. Never below nought.
- Payment outcome: a draft Payment Entry in ERPNext for a paid order (ADR-0010).

## Reasons
The Bridge already has the send list, retries, the store-id table through the PIM and the order intake. A separate app would duplicate them; direct reads would bypass the rules of §5.

## Consequences
A row in `docs/CONNECTIONS.md` (Off). PR 22 is rebased onto the current Bridge, imports the PIM only through `cetech_pim.api`, uses the stock rule above, and later gains signed Medusa webhooks and fulfilment back. Sending stays off until Frank switches a connection on.

## Alternatives rejected
(a) duplicates the engine underneath; (b) puts writers outside the Bridge's send list.
