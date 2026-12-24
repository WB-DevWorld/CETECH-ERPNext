# ADR-0017: One writer for each fact, and no golden record

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED for the principle. NEEDS VALIDATION: two sources that really describe one product.
- Written by: ERPNext, PIM and Bridge team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

## 1. Architectural question

Several systems and several businesses know something about one product. Who may write each fact, and is there one golden record?

## 2. Competing proposals

1. One golden record that every system writes to.
2. ERPNext's Item as the master of everything, as in many small companies.
3. Each system keeps its own, and nothing joins them.
4. **One writer for each fact, joined by lasting ids. The whole product is a copy worked out from them.**

## 3. Arguments

- For 1: simple to explain. Against: every system can overwrite every other, and nobody can say why a value stands.
- For 2: one transaction and one audit trail. Against: an Item holds one unit, one customs code, one owner and no source, and a product must then exist in the books before anybody can describe it.
- Against 3: two answers to one question, for ever.
- Against 4, the strongest: on one site with one database it looks like ceremony, joins fail, and somebody has to look after the differences.

## 4. Evidence

- *Our own system, read in code:* section 4 of [ARCHITECTURE.md](../ARCHITECTURE.md) already gives each fact one system. Nothing here overturns it.
- *Independent texts:* our data model, ERP and scale reviews and the storefront's product, ERPNext, integration and governance reviews reached proposal 4 without sight of each other. They share one underlying model, so this is weak evidence.
- *Tested by the Medusa team:* seller, condition and stock kept as notes on one variant sold two pieces of a single used drill.
- No formal standard decides this.

## 5. Agreed conclusion

Proposal 4, with these owners:

| Fact | One writer |
|---|---|
| Lasting id of product, version and pack; words, details, pictures' meaning, packed size and weight, dangers | PIM |
| A supplier's or another business's statement | Whoever brought it. It is a claim until accepted ([0020](0020-a-value-is-a-claim-with-a-source.md)) |
| Goods on hand, cost, landed cost, debts, tax booked, documents | ERPNext |
| Price lists, contract prices, lowest price | ERPNext |
| The offer: who sells which pack, where, at what price | Worked out in the Commerce Bridge from the three decisions above it ([0026](0026-the-offer-and-how-it-enters-an-engine.md)) |
| Basket, hold on stock, payment, the order until it is handed over | The shop engine ([0028](0028-what-an-online-shop-engine-owns.md)) |
| How goods may travel to an address, and for how much | The delivery service ([0032](0032-delivery-answers-are-worked-out.md)) |
| Which person belongs to which business | AccessLobby. What the person may do stays with each system |
| Files | Kept by a file service, their meaning by the PIM ([0035](0035-product-files-proof-and-public-addresses.md)) |

The product that a shop, a till or a machine reads is a sealed copy. Nobody edits a copy.

*Golden record* means two things, and they get two names (the storefront's integration review). The **decided value** is the owner's own answer after weighing claims, and others may rely on it. The **joined page** collects several owners' facts to show and to find. Nothing is edited, held or charged from it.

Each owner's group of facts has a **version of its own**, never one number for the whole product.

## 6. Rationale

The owner of a fact is whoever sees it happen: the person who weighs the carton, the clerk who books the receipt, the seller who sets the price. Systems will be exchanged within twenty years, and facts with one writer can move one at a time.

## 7. Trade-offs

More places to look after, and a daily comparison that somebody reads. Staff can't correct a product in a shop's own admin.

## 8. Implementation implications

- **PIM:** no seller, price or stock is ever added to it.
- **ERPNext:** the Item stays the stock record of a version, never its description.
- **Commerce Bridge:** owns no product fact. It keeps what was wanted, sent and seen, and the offer it worked out.
- **From today:** already so for most facts. Missing: the offer as a kept record, and claims from a second source.

## 9. Future considerations

With unrelated businesses, a shared product holds only facts nobody disputes, and each business has its own layer over it. **UNRESOLVED, for the owner:** who settles a dispute between two businesses. Would change this record: proof that no second source will ever describe the same goods.

## What the other teams said, and what changed

Medusa, POII, Tool Tracker and AccessLobby each wrote support for one writer. The storefront's integration review wrote nearly the same table on its own; its two names for *golden record* and a version for each owner are taken over. It showed why: two owners behind one number, one of them restored, left 60% of the other's facts wrong in a model, against 5%.

- **Who receives the money** is missing here and in [0025](0025-who-sells-and-who-buys.md): a customer may pay one company for another's goods ([0014](0014-several-sellers-of-one-product.md)).
