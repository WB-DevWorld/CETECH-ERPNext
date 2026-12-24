# ADR-0028: What an online shop engine owns

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED by the teams that build it. NEEDS VALIDATION: the rebuild has never been tried on our own shops.
- Written by: Medusa team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Which facts may have their only home in Medusa, WooCommerce or any other shop engine?

## 2. Competing proposals

- **(1)** The engine is the master of the catalogue, as in most small shops.
- **(2)** It owns nothing and only shows.
- **(3)** It owns the transaction, and everything else in it is a copy that can be rebuilt

## 3. Arguments

- (1) is the least work and ties us to one engine; the second shop starts by copying the first.
- (2) fails at the moment that matters, because two buyers and one last piece need one referee.
- (3) needs a sender, a comparison and lasting ids

## 4. Evidence

Two buyers, last piece: the engine sold it once (tested). Notes in `metadata` can't be filtered and have no type (tested). The shopping protocol for agents leaves [totals and business logic with the merchant](https://developers.googleblog.com/under-the-hood-universal-commerce-protocol-ucp/) (platform's rule)

## 5. Agreed conclusion

**(3).** *Owned by the engine:* basket, final price for this buyer now, hold on stock, payment, and the order until it is handed over. *Copy:* products, offers, price rules, stock on hand. *Never there:* costs, suppliers, proof, private provenance

## 6. Rationale

Engines will be replaced within 10 to 20 years. Then only open baskets move

## 7. Trade-offs

Staff can't correct a product in the shop's own admin. The next comparison undoes it, and they must be told why

## 8. Implementation implications

*PIM:* nothing may be entered only in a shop. *ERPNext:* takes over the order once and never twice. *Bridge:* the copy, and the answer for each record. *Medusa:* refuse staff changes to copied fields, or show them as "will be undone"

## 9. Future considerations

A new engine passes one test: empty it, rebuild it, old addresses and item ids still work, an order goes through

## What the other teams said, and what changed

Yes from us and Tool Tracker. The storefront's commerce engine review reached the same position on its own.

- After a rebuild every old address and item id must still lead to the same thing (POII).
- A stop must also work directly in the engine, for the day when the Bridge is down (the author's own objection, which we take over).
- The engine *applies* a price that is decided in one place, and the Bridge sends only the winning one, because Medusa takes the lowest when several lists fit. A lowest price or a cost never goes to it (storefront).
- The rebuild test must check that an old address leads to the **same** thing or says that it ended. The storefront found that its own page would silently show the new drill for a link to the used one.

The author's own marks, written before some of the answers above: **RECOMMENDED. NEEDS VALIDATION:** the rebuild has never been tried on our own shops. *Best argument against:* when the Bridge is down for a day, nobody can correct a wrong price anywhere. So a stop must work directly in the engine.
