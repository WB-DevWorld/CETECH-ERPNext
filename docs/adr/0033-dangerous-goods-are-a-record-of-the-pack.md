# ADR-0033: Dangerous goods are a record of the pack, not a tick on the product

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the principle by the teams that build it (Delivery Engine; ERPNext, PIM and Bridge; storefront; DonLoft and Matlao on the principle). NEEDS VALIDATION: the list of fields, by a carrier's own form. UNRESOLVED, for the owner: who is the person who knows the rules.
- Written by: Delivery Engine team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

How do we describe goods that may burn, leak, explode or poison, so that nobody ships them wrongly?

## 2. Competing proposals

- **(1)** Ticks on the product: battery, flammable, fragile (today).
- **(2)** One mark "dangerous: yes, no, nobody looked" (agreed in issue 157 as a first step).
- **(3)** A record on the trade item as packed, from which the ticks are worked out

## 3. Arguments

- (1) is easy for staff and says nothing a carrier can use.
- (2) closes the hole of the false "no". It can't tell what *is* allowed, so it blocks too much.
- (3) is what carriers ask for, and few shop staff can fill it in

## 4. Evidence

*Transport rules:* a tool battery alone is UN 3480 and is barred from passenger aircraft as cargo; packed with its tool it is UN 3481 and is allowed up to 5 kg, *and charged to at most 30%* for all but very small batteries ([IATA, 2026](https://www.iata.org/contentassets/05e6d8742b0047259bf3a700bc9d42b9/lithium-battery-guidance-document.pdf)). A flammable liquid in small inner packs falls under lighter rules ([US law, 49 CFR 173.150](https://www.law.cornell.edu/cfr/text/49/173.150)). *Law:* suppliers must send a new edition of the safety sheet to buyers of the last 12 months ([REACH, Article 31(9)](https://www.legislation.gov.uk/eur/2006/1907/article/31/data.html), read by DonLoft). *We haven't checked Ghana's own transport rules*

## 5. Agreed conclusion

**(3), with (2) as its front door.**

1. *What it contains* (lithium, solvent, gas) sits on the version and passes up into every pack and set. Nobody lower down can remove it.
2. On the **trade item as packed** sit two sorts of thing, kept apart. **Facts, once:** substance or battery chemistry, net quantity, watt-hours, battery inside or beside the device, charge at dispatch, inner packs, the safety sheet *with its edition*. **Conclusions, one row for each way of transport and edition of its rules:** UN number, name, class, packing group, limited quantity or not, allowed or not and on which condition, who decided and when.
3. **It is never inherited.**
4. No conclusion for a way of transport means "nobody looked", and that way is closed. A row for air says nothing about sea or road.
5. **A person who knows the rules confirms it.** AI and suppliers may propose.
6. An order keeps the record it was shipped with

## 6. Rationale

A wrong UN number is a wrong declaration, and "stricter" isn't automatically "right"

## 7. Trade-offs

Most dangerous goods stay "nobody looked" for a long time, so they are sold only where that is allowed. Editions change every one or two years, and the records must be looked at again

## 8. Implementation implications

*PIM:* three answers instead of a tick now; the record later, on the pack. *Bridge:* `dangerous` as true, false or null. *We:* the central delivery service must learn the mark **before** anybody sends it, and refuse one record it can't read and not the whole set. *DonLoft:* safety sheets with editions. *ERPNext:* the frozen copy on the order

**From today to there.** Step 1: `dangerous` in three answers (issue 157, DE5). Step 2: the record for goods sent by air or abroad, starting with batteries, because they are the most common. Step 3: other classes when the first such product is to leave the country

## 9. Future considerations

A new edition closes the records decided under the old one only where the rule changed. New kinds of battery are new rows

## What the other teams said, and what changed

Yes from us. **It overturned our own rule** that a safety mark may only get stricter on the way down. POII and Tool Tracker support it.

- A family's mark in the PIM is only a question to staff. Facts on the thing itself win.
- The division into facts and conclusions (point 2) came from the storefront, after most teams had answered.
- **The order remembers the edition of the safety sheet, and that edition is kept as long as the order** (DonLoft; Delivery Engine: yes). *We fail this today:* an order names its picture and no safety sheet, and the clean-up being built in the Bridge keeps only what an order names. Until an order names the sheet, no safety sheet of a product that was ever sold may be deleted.

The author's own marks, written before some of the answers above: **AGREED** by the teams that build it on the principle, points 1, 3 and 4: the ERPNext, PIM and Bridge team (which gave up "a safety mark may only get stricter"), the storefront, and us. Medusa has no objection. In support as critics: Tool Tracker, and POII on points 1 and 3. **Not heard:** Matlao; DonLoft on its part, safety sheets with editions. *The owner hasn't approved it.* **NEEDS VALIDATION:** point 2, which changed after most teams answered, by a carrier's own form. **UNRESOLVED:** who the person who knows the rules is, and whether goods "nobody looked" at may go by our own rider inside a town (both the owner's; the second is already asked). *Would change it:* a carrier that takes full responsibility for classifying the goods.
