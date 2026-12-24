# ADR-0032: Delivery answers are worked out, not stored on the product

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED by the teams that build it (Delivery Engine, Medusa, storefront; ERPNext, PIM and Bridge). UNRESOLVED, for the owner: minutes of validity.
- Written by: Delivery Engine team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Where does "can this be delivered to me, how, when and for how much?" come from?

## 2. Competing proposals

- **(1)** A word or a price on the product ("goes by rider"), as many shops do.
- **(2)** Every answer worked out from facts and rules at the moment of asking, and nothing kept.
- **(3)** Worked out on request; an answer that somebody acts on is kept as a record

## 3. Arguments

- (1) is simple, quick to show, and works when the delivery service is down. It is wrong as soon as quantity counts.
- (2) is always fresh and can't prove what was promised.
- (3) needs a quote record and an expiry

## 4. Evidence

*Our test above, with invented goods:* a word for each product accepted 0.1% of small baskets wrongly, 17% of baskets with larger goods, and 40% when one product was bought many times. Total weight and volume brought that to 0.5% or less for small goods and 0.8% for larger ones. *Our own code:* one basket can already get several answers for its groups. *Platform's rule:* the [agents' shopping protocol](https://ucp.dev/2026-08-25/specification/shopping/extensions/fulfillment/) asks for options for a given destination and basket

## 5. Agreed conclusion

**(3).**

1. The product side states *facts*: packed size and weight of the trade item, own box or not, how it may travel, what the seller insists on (pickup only).
2. The delivery side holds *rules*: vehicles, areas, prices, carriers' limits, with dates and versions.
3. A **quote** has an id, an expiry, its rule version, the facts used, and a reason in words when the answer is no.
4. **Accepted quotes and refusals on dangerous or forbidden goods are kept unchanged.** Other answers may be forgotten.
5. A word such as "rider" may be shown on a page as a *hint for one piece*, and is never sent as a rule.
6. A basket is split by the place the goods leave from before anybody asks for a price.
7. **One clock.** The total expires when its first part does. The clock limits the time *before* the buyer presses the pay button. After that, price and delivery stay fixed until the payment succeeds or fails. Money that arrives late is honoured or returned in full, never charged again.
8. Something made to order gets its size and weight *when it is packed*. Until then the quote uses a stated worst case or a person

## 6. Rationale

Facts about goods change rarely and belong to those who see the goods. Fuel, areas and carriers change weekly and belong to those who deliver

## 7. Trade-offs

A shop needs an answer when the service is down: a last known rule set, marked with its age, or "we'll call you with the price". Pages can't be stored for ever with a price on them. **It is worth nothing without true weights:** of 120 products we drew from the present CETECH shop, none had a believable one

## 8. Implementation implications

*PIM:* packed size and weight on the pack; the seller's wish as its own fact. *Bridge:* carry them, and `null` when nobody looked. *ERPNext:* each order line keeps the quote id and the place of dispatch. *Medusa:* split by place, refuse an expired total. *We:* quote record, expiry, reasons; weight and volume of the whole basket (**today we check neither**: our central service only looks whether a packed weight is there)

**From today to there.** The ways of carrying that the teams just agreed in issue 157 stay as a **starting value** when size and weight are missing. When both are there, they are worked out and the word is only compared. When fewer than 5% differ over a month, the word goes

## 9. Future considerations

AI buyers ask for a quote like any shop. Lockers, drones and shared vans are new rules, not new fields on the product

## What the other teams said, and what changed

Yes from us, for the PIM, the Bridge and ERPNext, and from Matlao. Tool Tracker supports it. DonLoft's wording on kept answers is in the text.

- The end of the clock (point 7) came from the storefront. The author's first text had none.
- **The largest finding of the whole debate may stand here:** of 120 products that the author drew from today's shop, none had a believable weight. No architecture repairs that. A scale does.
- **Point 8 of the text above, corrected by its author:** "We: keep the product facts used and the refusals on dangerous goods; add up weight and volume. Id, expiry, rule version, reasons and the split by place are built and not yet in use."
- **A set of rules has a "look again by" date,** and a late one is shown to staff. **A quote by hand needs an alarm within a working day,** and has none today (both by the author).
- **Point 6, in the author's new words** (after Matlao): *a basket is split by seller and place of dispatch. The price follows the place, the duty towards the buyer follows the seller, and the delivery record names both.* The central service splits by place today and still refuses a seller, so this part is to build.

The author's own marks, written before some of the answers above: **AGREED** by the teams that build it, for the split, the kept quote, the split by place and the one clock: the ERPNext, PIM and Bridge team (one yes for three systems), Medusa, the storefront, and us. In support as critics: Tool Tracker. **Not heard: Matlao.** *Agreed means that the teams would build it. The owner hasn't approved it.* **NEEDS VALIDATION:** the percentages, with the twenty trial products and real baskets; the expiry times. **UNRESOLVED:** minutes of validity, and whether an old lower price is honoured (the owner's). *Would change it:* six months of real baskets in which the word was wrong in under 1%.
