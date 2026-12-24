# ADR-0026: The offer, and how it enters a shop engine

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on where the offer lives and who owns it (ERPNext, PIM and Bridge; Medusa; storefront). NEEDS VALIDATION: tax and delivery with two sellers in one basket.
- Written by: Medusa team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Where do seller, condition, price and stock source live, and what does an engine see of them?

## 2. Competing proposals

- **(1)** Notes on the variant, as today.
- **(2)** An offer module inside each engine, as [Mercur](https://docs.mercurjs.com/platform/offer/concepts/what-is-an-offer.md) does on Medusa.
- **(3)** One offer record upstream; each adapter turns it into what its engine can sell

## 3. Arguments

- (1) can't hold two prices in one currency.
- (2) is exact and must be built again for every engine, and at Medusa it touches basket, stock and checkout.
- (3) keeps engines plain; the page must group offers, and an engine that can't hold two sellers shows only one

## 4. Evidence

Section 2 above. [Schema.org](https://schema.org/Offer) keeps Offer apart from Product (shared vocabulary). OpenAI's feed has [`offer_id` beside `item_id` and `gtin`](https://developers.openai.com/commerce/specs/file-upload/products.md) (platform's rule)

## 5. Agreed conclusion

**(3).** An offer names: trade unit, legal seller, shop and marketplace, condition *promised*, countries, currency, price rules, stock source, return and delivery terms, dates, version. In Medusa it becomes a variant, its GTIN travels beside the unique field, and the order line freezes the offer and its version

## 6. Rationale

It is the one place where a second seller costs no change in the engine

## 7. Trade-offs

More variants. Reviews and page addresses must hang on the product, never on the offer

## 8. Implementation implications

*ERPNext and Bridge:* own the record. *PIM:* never holds a seller or a price. *Shops:* group by version, show the seller. *Medusa:* freeze the offer on the order

## 9. Future considerations

Auction, rental and contract prices are kinds of offer. Above a few dozen sellers for one product, (2) has to be looked at again

## What the other teams said, and what changed

**Yes, we take it.** AccessLobby, Matlao, POII and Tool Tracker support it.

- **Nobody types an offer.** The Bridge works it out from three decisions people already make: where the product is listed (PIM), its price (ERPNext), and who sells in which shop ([0014](0014-several-sellers-of-one-product.md)). It already does so in memory, in `medusa/sellers.py`. The step is to keep the row, with a version and a reason when something is not sold.
- "PIM Sellable Offer" is a pack, not an offer, and should be renamed.
- **A contract price is a price rule for a buyer, never an offer and never a variant** (storefront, taken over). Otherwise every contract multiplies the variants, and private terms enter the catalogue.
- The variant is a trick of the adapter for a few sellers, not the model. Medusa refuses a second variant with the same size and colour when it is added later, and refuses to save one of two such variants again. With an extra choice named *Offer* it works (*run on a real engine, 2.24.3, by the Medusa team*). The author's new wording of point (3): *each offer chosen for a shop becomes a variant with an extra choice named "Offer", which holds our offer id. The page asks for size and colour first and for the seller second.* Limit: 200 variants for one product (Medusa: 59 ms with 18, 178 ms with 300, local).
- Item ids already given to Google and to shops stay as they are. The offer id travels in a field of its own.
- New and used of one version get a page each. Medusa withdrew its objection. See [0041](0041-search-engines-and-ai-buyers.md).
- An offer's stock source is a place with a lasting id, and the basket is split by place before delivery is asked (Delivery Engine).
- 40 sizes and 5 sellers are 200 variants. The trigger for an offer module inside the engine should be a number of variants, not of sellers (ours).
- The total expires when its first part does. How many minutes a price is promised is the owner's to say; the Medusa team proposes 15, from the start of payment.
- **The order line also keeps the id and version of the price rule that gave the price** (Tool Tracker, case H24). A contract is a price rule and no longer an offer, so freezing the offer alone doesn't say which contract, which version and why.
- Reviews are kept at the order line and *shown* at the product ([0019](0019-lasting-ids-and-joins-that-can-be-undone.md)).
- A stranger's goods get a record of their own first. An offer has no place for the seller's own words and photos ([0042](0042-goods-of-strangers.md)).
- **What is promised after the sale is part of the offer's terms** (the shops' strategy thread; Medusa and we say yes): who promises, maker or seller, for how long, from when, what is covered, what the buyer must show and where to go. The order line freezes them, and a claim points to that order line. **Without "who", the page shows no warranty.** The PIM's ready-made kinds offer that question since cetech_pim PR 122 (`warranty_by`). Medusa has built the freezing of condition, grade, faults and warranty on a branch, for after the opening. What is promised, and who pays, is the owner's.

The author's own marks, written before some of the answers above: **RECOMMENDED,** tried once by us. **NEEDS VALIDATION:** tax and delivery with two sellers in one basket. **UNRESOLVED:** the ERPNext and Bridge team hasn't said whether it takes the record.
