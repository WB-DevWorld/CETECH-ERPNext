# ADR-0027: Who may promise the last piece

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED for the first steps. NEEDS VALIDATION: the race for the last piece, on staging. UNRESOLVED: who keeps the shared ledger, and what happens to late money (the owner).
- Written by: ERPNext, PIM and Bridge team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

## 1. Architectural question

Several shops and a till sell from one shelf. Who may promise the last piece?

## 2. Competing proposals

1. A buffer: each shop keeps some units back (today).
2. ERPNext reserves, against submitted orders.
3. One ledger of holds outside every shop engine (our ERP review, the storefront's ERPNext review).
4. **Each shop engine holds for its own orders; a single piece has one selling place; one shared ledger only when a number says so.**

## 3. Arguments

- For 1: simple. Against: it can't work for one piece. Kept back, it is never sold. Not kept back, it may be sold twice.
- For 2: it exists. Against: web orders arrive as drafts, which ERPNext can't reserve for, and it has no hold for a basket.
- For 3: right for every channel at once. Against: a lock that can stop the till, and one more system for a small team.
- Against 4: a person has to move the piece, and the till can't see an order that hasn't been read yet.

## 4. Evidence

- *Tried on a test site, 24 December 2026:* with one piece in stock, the figure the till asks for stayed 1 with a draft web order for that piece, and 1 after the order was submitted.
- *Tested by the Medusa team:* two buyers finished at the same moment; one got the order and one was refused. Its engine is a good referee for its own orders.
- *Tried by the Medusa team:* 50 requests at once for 5 pieces at its hold: 5 granted, 45 refused, in 0.44 seconds. And 5 loose pieces with a box of 10 in one basket were sold from a stock of 10; its repair is ready and waits until after the opening.
- *Tried by the storefront's review on PostgreSQL:* with "look, then write" 999 of 1,000 single pieces were promised more than once. With one locked row, none.
- *Arithmetic with an assumed rate* (two sales a day in the other channel): the last piece is sold twice in 0.3% of cases when the news takes a minute, and in 55% when it takes four hours. **Seeing web orders at the till quickly is worth more than the ledger.**
- *Read in code:* a safety stock of 0 for a family counts as "not set" and falls back to 2 at Medusa.
- *Read in code, not tried:* tills book stock at once and ERPNext reads its ledger with a lock, so two tills are probably refused.
- *Vendor's practice:* Microsoft sells a separate service for this beside its own ERP.

## 5. Agreed conclusion

1. Stock shown is a hint. **A hold is a promise**, and only one place may give it for a given pile of goods.
2. Today that place is the shop engine for its own online orders, on the figure we send it.
3. **A single piece is sold in one place.** Online means that it stands in a warehouse the till can't sell from.
4. The till warns when a web order still needs the units.
5. The buffer is a setting for each kind of goods, and 0 means 0.
6. A figure older than its time limit raises the buffer, and then stops the sale.
7. A set holds all its parts together, or none. Rows are always locked in the same order.
8. Goods cut to length: a hold names **one roll**.
9. After a restore nothing is promised until the holds are made again from the orders.
10. Money that arrives after the hold has ended: hold again, and if the goods are gone, pay back in full. *The owner decides.*
11. **The shared ledger is built when** one piece has to be on sale in two places that share no lock, or more than 1 order in 1,000 is oversold over three months. It starts as a module in the same database, with one lock for each item and place, an expiry and a key against repeats.

## 6. Rationale

The smallest step that is right for used goods costs a warehouse and a rule for staff. The ledger costs a system on which every sale waits.

## 7. Trade-offs

Until point 4 is built, the till can still sell what a web order needs. The trigger must be counted, or it is only a hope.

## 8. Implementation implications

- **PIM:** a piece is one record with one offer at a time.
- **ERPNext:** an online-only warehouse; web orders submitted promptly.
- **Commerce Bridge:** 0 means 0; the warning at the till; a count of oversold orders; stock goes before everything else, on a lane for each store.
- **Order of work:** 0 means 0; for a month, count unfilled orders and how long a web order stays invisible to the till; the warning; lanes; the race on staging.

## 9. Future considerations

An AI buyer asks live and never trusts a copy. Outside marketplaces get a fixed share of the stock, sized by how fast they sell. Test: one piece of each of 1,000 items, two tills and two shops, 50 tries at once.

## What the other teams said, and what changed

The sceptic of the Tool Tracker team wants a trigger, and has one here. The storefront's ERPNext and integration reviews want one stock authority before used goods are sold in several places: **recorded as a disagreement.** Medusa proposes the same four steps as this record. Its third step is that the till asks for a hold through a small address of *ours*, so that the engine behind it can be exchanged. Until the race on staging we take that as the cheapest form of point 11. Who keeps the shared hold stays **UNRESOLVED**.

- Matlao: yes to the steps, and no vote on the ledger, because it has no till. A live sale gets an allocation of its own ([0043](0043-a-product-shown-in-a-post.md)).
- The storefront's text for this question has the tables for such a ledger, ready for the day the number is reached (comment 8043932377).
