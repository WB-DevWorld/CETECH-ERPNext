# ADR-0018: Product, version, pack, piece or lot, and the offer beside them

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED for the levels. NEEDS VALIDATION: the pack rule, with 30 real packs and shop staff. UNRESOLVED: cloth from several rolls, price by rule, a changed stock unit.
- Written by: ERPNext, PIM and Bridge team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

## 1. Architectural question

Which levels does a product have, what belongs on each, and how is it decided which details are asked?

## 2. Competing proposals

1. Product and version only, as Shopify does. A box of ten is a bundle, a used one another product.
2. Product, version and seller's offer, with the pack as part of the offer.
3. **Product, version, pack (trade unit), piece or lot; and the offer beside them.**
4. No ladder at all: items, groups and relations (the storefront's product review).

For the details: one family for each product; or small sets of questions (facets) added together.

## 3. Arguments

- For 1: millions of shops live with it, and staff understand it at once. Against: packed weight, dangers and the pack's own barcode have no home.
- Against 2: two sellers of one carton would each type its weight, and the two will differ (Delivery Engine team).
- For 4: the most honest model, since a pack *is* an item that contains items. Against: any-to-any relations are hard to check and to show. We take its rule that a set is a list of parts with quantities.
- Against 3, the strongest: five levels for a T-shirt, and staff will hate it.
- Facets: 45 of our 153 ready-made kinds repeat the mains voltage. Against facets: a must-have is right or wrong for the whole kind, and nobody has tried them (since then the storefront's review has, see the evidence).

## 4. Evidence

- *Formal standard:* a changed case quantity needs a new GTIN ([GS1](https://ref.gs1.org/standards/gtin-management)), so the pack is an identified thing.
- *Read in ERPNext 16.60:* a unit name can stand once on an Item, so boxes of 50 and of 100 need two unit names; a price can name a batch and not a serial number; the stock unit can't change after goods have moved.
- *Our own attack:* one reviewer was told to defeat the pack as a level and could not.
- *Counted:* 21 of our 153 kinds list the pack quantity as a version, while the PIM also has packs. No rule says which to use.
- *Read in the PIM:* "PIM Sellable Offer" has a quantity and a unit, and no seller or price. It is the pack under a wrong name.
- *Counted by the storefront's review in our kinds:* 105 of 296 details are a must in one kind and only recommended in another. So a small set can't carry its own must-haves, and sets would save about a fifth of the lines.
- *Simulated by the same review, made-up orders for cloth:* promising from the total broke a promise on 17% to 40% of days. Holding one named roll broke none and sold 1 to 4 points fewer metres.

## 5. Agreed conclusion

1. **Product:** what the maker designed. **Version:** what the customer chooses, one stockable thing. **Pack:** a version times a quantity, or a set of parts. **Piece or lot:** one used thing, one serial number, one batch.
2. **The rule between version and pack:** if staff open it and sell the contents one by one, it is a pack. If not (a blister of ten screws, a 1 kg bag), it is a version.
3. A pack's quantity never changes. A new quantity is a new pack. The PIM owns it, and ERPNext's unit row is a copy.
4. **Each detail says how it travels between levels:** *shared* (voltage, colour: passed down), *counted* (what is inside a pack: worked out), or *own* (packed weight, UN number, what is in a used box: never passed on). Dangerous contents go up into every pack and set and stay ([0033](0033-dangerous-goods-are-a-record-of-the-pack.md)).
5. What a buyer *chooses* is not the same as what *differs* between versions. Both may stand on a version.
6. **Condition is two facts.** Condition *found* belongs to the piece or lot, written by whoever inspected it. Condition *promised* belongs to the offer. A piece may never fill an offer that promises more than it is, checked when goods are set aside and again when packed.
7. Goods cut to length have a unit and a smallest step, never a pack for each length.
8. A simple product is entered on **one form**. The other records make themselves.
9. A family (kind) stays the staff's form, as a saved recipe of questions. It records which edition of the ready-made kind it came from. The kind decides the must-haves. Shared small sets may hold the questions.
10. An offer points to exactly one of: a pack, a piece, or a set of choices with rules (made to order).

## 6. Rationale

Each level is there because something real hangs on it: a weight, a danger, a fault, a date. Levels nobody fills stay invisible.

## 7. Trade-offs

Quantity is written in two systems. The rule in point 2 needs judgement. Made-to-order goods have no pack before somebody orders.

## 8. Implementation implications

- **PIM:** call the pack a pack; any detail on a version; the edition on the family; later a piece record for used goods.
- **ERPNext:** new and used stay separate Items until setting goods aside can respect condition. A version needs an Item only once it is bought, stocked or sold (today it is needed from the start).
- **Commerce Bridge:** Google's file must stop saying "new" when nobody filled in the condition.
- **Order of work:** name and edition; details on versions; used pieces; an Item only when needed.

## 9. Future considerations

**Cases that this record fails today, and which stay open:**
- Cloth from three rolls: ten yards on each show as thirty, and twelve in one piece can't be cut. The answer is known (a hold names one roll) and nothing of ours can do it.
- A sofa with 720 combinations: the order line holds a frozen choice, see below. Nobody owns "price by rule" yet.
- The stock unit changes from box to piece: ERPNext wants a new Item. A dated link from version to Item, with a factor, would solve it.

Would change this record: twenty real products of which the simple ones need more than one form.

## What the other teams said, and what changed

Delivery Engine and Medusa propose the same levels. The storefront's product review attacked "the nearest level wins" with a bottle of 0.5 litres in a pack of twelve, and it was right: point 4 is new. It withdrew sets of questions that carry their own must-haves after counting. **Settled since:** what is ordered of a made-to-order sofa is a frozen choice on the order line, and the piece gets an id of its own when it is *made*, so that a repair a year later has something to hang on (the storefront, Delivery Engine, and Matlao, which tried it with 720 combinations in a model). Our data model review had wanted a version, and we give that up. Nobody owns "price by rule" yet. Delivery Engine and the storefront said yes to *shared, counted, own*.
