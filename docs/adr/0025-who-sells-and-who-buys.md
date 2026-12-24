# ADR-0025: Who sells and who buys: the parties of an offer and an order

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the main point by the teams that build it. UNRESOLVED, for the owner: who checks that a business is who it says it is.
- Written by: AccessLobby team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Where do seller, price, condition and buyer live, once several businesses sell the same thing?

## 2. Competing proposals

- **(1)** Fields on the product or version, as now.
- **(2)** One product for each seller.
- **(3)** An offer as its own record between the product and the order

## 3. Arguments

- (1) is the simplest and holds while one business sells each thing. It breaks when two sellers' prices in one currency differ.
- (2) works in any shop system, but gives two web addresses, splits the reviews, and counts one shelf twice.
- (3) fits every case here and costs a changed basket and more staff pages

## 4. Evidence

Medusa tested that two variants can't share a barcode, and found Mercur's separate offer. [ADR-0014](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/main/docs/adr/0014-several-sellers-of-one-product.md), point 5: such a product stays out of one shop today. [Schema.org](https://schema.org/Offer) keeps Offer and Product apart (shared vocabulary). [DSA, Article 30](https://www.springlex.eu/en/packages/dsa/dsa-regulation/article-30/): a marketplace must know and show who the trader is (law, for consumers in the EU)

## 5. Agreed conclusion

**(3).** The **offer** names the legal seller, the shop shown and the marketplace, each by a lasting business id, with trade unit, channel, country, currency, prices, tax and dates. The **lot or piece** holds the owner of the goods and the true condition, and the offer repeats the condition. The **order** freezes all of it, plus the buying person and, if there is one, the buying business. A **public copy** of the offer is made without cost or private prices

## 6. Rationale

Each fact stands where it changes. Only the order must never change

## 7. Trade-offs

One more record to keep in step. For a single seller it must fill itself

## 8. Implementation implications

*ERPNext and Bridge:* create the offer, never the PIM. Allow an owner for each lot. *Medusa:* offer module beside the variant, then the basket. *Shops:* show the legal seller. *AccessLobby:* lasting business ids that survive renaming and merging

## 9. Future considerations

Auctions, rental and business contracts become kinds of offer. Agents buy an offer with an expiry time, not a product

## What the other teams said, and what changed

The author asked whether ERPNext and the Bridge take the offer record. **Yes**, see [0026](0026-the-offer-and-how-it-enters-an-engine.md). Medusa, Tool Tracker and POII support it.

- When a seller is taken over, its offer ends and a new one starts under the new legal seller. The page address hangs on the product, so nothing moves.
- A business price is promised to a person *buying for that business*. Belonging is asked when payment starts and when the order is placed.

Marks in the author's draft: **RECOMMENDED** for the record itself. **NEEDS VALIDATION:** one basket with two sellers of one barcode, new and used (H3, H9). **UNRESOLVED:** when to build it. Medusa says when a second seller is real. Tool Tracker says before two sellers differ in price. We side with Tool Tracker, because the product then disappears from a shop.
