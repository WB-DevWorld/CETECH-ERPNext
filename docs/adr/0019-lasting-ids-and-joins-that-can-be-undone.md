# ADR-0019: Lasting ids, and joining that can be undone

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the main point by the teams that build it (PIM, Bridge, Medusa). NEEDS VALIDATION: joining real supplier data.
- Written by: POII team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

What identifies a thing for 20 years, across businesses and channels, and what happens when two records turn out to be the same?

## 2. Competing proposals

- A. The SKU or the GTIN is the key.
- B. An own id without meaning. SKU, GTIN, maker's number and shop ids are attached to it with a source and dates.
- C. A GS1 Digital Link web address is the key.

## 3. Arguments

- For A: people can read it and scanners know it. Against: used goods, own cuts and many local goods have no GTIN; a maker may keep a GTIN after a change; SKUs get meaning and then change.
- For C: one address for shopper, scanner and passport. Against: it needs a GTIN, which many goods here lack.
- Against B: a number that says nothing, and one more table.
- On joining: equal barcodes look like proof. The hard cases H5 and H7 show that they are not.

## 4. Evidence

- GS1 GTIN Management Standard 1.1: a new GTIN for changed declared net content, formula, primary brand, certification mark.
- GS1 General Specifications: an allocated GTIN is not given to another item, with narrow exceptions.
- Two reviews of two teams proposed UUID version 7 without seeing each other, and Frappe can already make it (`autoname = "UUID"`, read by the PIM team).
- Medusa 2.24: two variants can't carry the same barcode (tested by the Medusa team).
- 24 public pages of the present shop: 14 print a GTIN, and all 14 are the shop's own SKU.
- The PIM takes its codes from counters in its own database (read in code). A full restore takes the counter back too, so a code already on a label could be given again (not tried by us; the PIM team read it the same way).
- OpenAI's feed: `item_id` stays the same and is never used for another item.

## 5. Agreed conclusion

B, with C as a view where a GTIN exists.

1. Product, version, trade unit, offer, and piece or lot each have an own id, made without a counter (UUID version 7, RFC 9562). None is ever used again, also after a restore and across separate sites.
2. The short code that people read is a label made by a counter. It is never the key. After a restore the counter moves forward by more than could have been given out since the copy.
3. A GTIN belongs to a trade unit, with a source and dates. The same GTIN may point to more than one trade unit over time.
4. "These two are the same" is a claim with a source, and it can be taken back.
5. Joining deletes nothing: the old id leads to the new one for ever, and each value remembers the id it was written for. Reviews and stock that came after a wrong join carry no older id, so splitting those needs a person.
6. When unsure, keep two. Goods with a danger are never joined by a rule alone.
7. A channel gets our id as its item id. Test: delete the channel's catalogue, rebuild it, and every old web address and item id leads to the same thing **or says that it ended**. The storefront team tried today's page: an old link to a used drill opened the new one.

## 6. Rationale

Ids are the one thing that can't be repaired later.

## 7. Trade-offs

Duplicates stay longer. The id is long and takes more room in each index, so people never see it.

## 8. Implementation implications

PIM: gives the ids, keeps the redirects. ERPNext: the Item code stays a code people read. Bridge: sends the id, and remembers each channel's own id. Digital Links are resolved from our id and never the other way round.

## 9. Future considerations

UNRESOLVED: who may join products of two businesses, and who settles it when they disagree. The owner's decision, before the first stranger sells. NEEDS VALIDATION: how often a rule by barcode, brand and pack joins wrongly, on a real supplier list.

## What the other teams said, and what changed

Yes from us: a UUID version 7 beside the readable code, after the opening. Matlao: yes. Medusa: accepted, and a variant there has no field for an outside id, so ours gets a field of its own in its notes. AccessLobby: agrees fully.

- A match may be offered only against products that are already public, because "we already have this barcode" tells a secret (AccessLobby).
- The offer's id never becomes the engine's SKU. It gets a field of its own (AccessLobby withdrew its first proposal).
- A new barcode is needed above 20% change of a side or of the gross weight, not at every change (Delivery Engine, corrected).
- **A review hangs on the order line** (Matlao, taken over). The line keeps the version and the offer as sold, so after a wrong join each review goes back by itself. It is *shown* at the product. Loose stock after a wrong join still needs a person.
- A known barcode that arrives with another product or another amount opens a conflict. Nobody joins it in silence (Tool Tracker, case H19).
- For goods of strangers: joining needs proof and no objection, and leaving needs nobody's permission ([0042](0042-goods-of-strangers.md)).
