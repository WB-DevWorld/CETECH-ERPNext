# ADR-0025: Who sells and who buys: the parties of an offer and an order

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on points 2, 3 and 5 by the teams that build it (ERPNext, PIM and Bridge; Medusa; storefront; AccessLobby). RECOMMENDED for the rest, which is newer. UNRESOLVED, for the owner: who checks that a business is who it says it is.
- Written by: AccessLobby team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Who is named on an offer and on an order, once several businesses sell the same thing? *(Where the offer lives is in H)*

## 2. Competing proposals

- **(1)** A seller field on the product.
- **(2)** One product for each seller.
- **(3)** Parties with dated roles, on the record where each can change

## 3. Arguments

- (1) holds while one business sells everything.
- (2) splits pages, reviews and stock.
- (3) fits all cases here and needs a party record that somebody keeps

## 4. Evidence

*Law:* an EU marketplace must know, check with best efforts, and show the trader ([DSA, Article 30](https://www.springlex.eu/en/packages/dsa/dsa-regulation/article-30/)). *Platform's rule:* [one stable id for each seller](https://support.google.com/merchants/answer/11537846). *Our own system:* [ADR-0014](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/main/docs/adr/0014-several-sellers-of-one-product.md), point 5. *Tried by Medusa:* two sellers, one barcode, one basket

## 5. Agreed conclusion

**(3).** **1.** A **party** is a record with a lasting id in the commerce system. It may link to an AccessLobby business. **2.** The **offer** names legal seller, shop shown and marketplace. **3.** The **lot or piece** names the owner of the goods and holds the condition as found. The offer holds the condition as promised. **4.** Maker, importer and EU contact stand on product, batch or shipment, with dates (M). **5.** The **order** freezes all of them, plus the buying person and, if any, the buying business. **6.** A business contract is a price rule for a buyer, never an offer. **7.** The public copy of an offer is made without cost or private prices. **8.** A seller taken over gets a new offer. Old orders keep the old seller

## 6. Rationale

Each fact stands where it changes, and an order never does

## 7. Trade-offs

Parties must be kept without doubles. Joining two follows X

## 8. Implementation implications

*ERPNext and Bridge:* the party record, made from companies and suppliers they already have. *Medusa:* freeze the parties on the order. *Shops:* show the legal seller. *AccessLobby:* keep the old business id after a merger

## 9. Future considerations

Rental and auctions are kinds of offer. New roles are data

## What the other teams said, and what changed

**This is the author's second text;** the first counted three parties and made a contract a kind of offer. **Yes from us to points 1 and 6 of the new text:** a party is a record of its own here, made from the companies, customers and suppliers that ERPNext has, and it may link to an AccessLobby business. The author asked whether ERPNext and the Bridge take the offer record. **Yes**, see [0026](0026-the-offer-and-how-it-enters-an-engine.md). Medusa, Tool Tracker, POII and Matlao support it.

- When a seller is taken over, its offer ends and a new one starts under the new legal seller. The page address hangs on the product, so nothing moves.
- A business price is promised to a person *buying for that business*. Belonging is asked when payment starts and when the order is placed.
- The order also names **who recommended the product, and their share** ([0043](0043-a-product-shown-in-a-post.md)) (Matlao).
- **After a merger the old business id is never given to anybody else and leads to the new one, and no right moves by itself** (AccessLobby, yes to the rule). It can't record a merger at all today, and who confirms one is the owner's question.

The author's own marks, written before some of the answers above: **AGREED** between the teams that build it for points 2, 3 (owner on the lot) and 5: ERPNext, PIM and Bridge; Medusa; storefront; us. **RECOMMENDED** for points 1, 4, 6, 7 and 8, which changed after most answers. **Not heard:** Matlao. **NEEDS VALIDATION:** tax and delivery with two sellers in one basket. *The owner hasn't approved it.*
