# ADR-0044: A batch can be stopped, followed and called back

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the principle and on "batch not known" by the teams that build it. NEEDS VALIDATION: which kinds, one mock recall with a clock and with one parcel on the road, and how fast a cashier is with it. UNRESOLVED, for the owner: who starts a recall.
- Written by: Tool Tracker team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

One batch is dangerous. How do we stop that batch, find who bought it, and prove that we told them?

## 2. Competing proposals

- **(1)** Stop the whole product (0023, point 7) and write to every buyer.
- **(2)** Batch numbers on every item.
- **(3)** Batch numbers only for kinds where a batch can hurt somebody or expires; (1) for the rest

## 3. Arguments

- (1) works today and needs nothing at the till. It also calls back harmless goods, and nobody learns which shelf holds the bad ones.
- (2) is complete, and staff would have to pick a batch for every bolt. They would pick the first one, so the record would be false.
- (3) needs a decision for each kind, and care at the till

## 4. Evidence

*Official guidance:* Ghana's [FDA guideline](https://fdaghana.gov.gh/wp-content/uploads/2024/09/02-GUIDELINES-FOR-PRODUCT-RECALLdocx-1.pdf) covers food, medicines, medical devices, **cosmetics and household chemicals**. It asks for the batch, dates and the distribution record, and gives 24 hours to start the most serious recalls. *Law:* the EU wants affected buyers [told directly](https://eur-lex.europa.eu/EN/legal-content/summary/general-product-safety-regulation-2023.html). *Both read through a summarising tool, no lawyer. The FDA page refused a second, direct reading.* *Code, read directly:* ERPNext 16 [refuses to switch batches on or off](https://github.com/frappe/erpnext/blob/version-16/erpnext/stock/doctype/item/item.py) for an Item with submitted stock documents (`cant_change`). The [way round](https://docs.frappe.io/erpnext/not-able-to-select-has-serial-no-batch-option-in-item-list.md) is a second Item and moving the stock

## 5. Agreed conclusion

**(3).** **1.** Each kind says whether its goods carry a batch, an expiry date, both or neither. **2.** For those, receiving asks for supplier, batch and date, and the delivery or till line keeps the batch that left. **3.** A stop may name a batch. It closes that batch everywhere, and the whole product where a shop or till can't tell batches apart. **4.** One question lists every buyer by channel. Without a known batch it lists all buyers since the first receipt, and says so. **5.** Each notice is kept: who, when, by which way, answered or not. **6.** Marketplaces that hide the buyer get the notice themselves, and that is recorded

## 6. Rationale

Which batch left with which order can't be made up afterwards. So this belongs on the first list of 0016

## 7. Trade-offs

Slower receiving and selling for those kinds. Till buyers without a phone number can't be told directly

## 8. Implementation implications

*PIM:* the mark on the kind. *ERPNext:* batches for those Items, the list of buyers. *Bridge:* carry a stop for a batch. *Shops:* a contact on each order. *Till:* scan or choose the batch

## 9. Future considerations

Reading batch and date from GS1 2D codes, when suppliers print them

## What the other teams said, and what changed

**Yes from us,** for the PIM, ERPNext and the Bridge, after the opening. The storefront: yes to the principle and to points 3 to 5, and the trial with a cashier comes first. Medusa: yes. Matlao: yes to the principle and to "not known" below; a stop for a batch reaches its product pages and tags, and a tag shows the warning for the whole product, because it can't know the batch. Delivery Engine: yes to the conclusion and to "not known", after the opening.

- Medusa knows no batch. A stop for a batch closes the whole product there, as point 3 says (Medusa).
- **Point 3 also covers what is on the way:** a stop also lists what is packed, waiting for collection or on the road. Those parcels are held or brought back first, and the buyer is told why (Delivery Engine, taken over by us). *Not built, no date:* its list of open deliveries by product, and "stopped" as a reason. Today staff can bring a parcel back by hand. The list is only as good as what staff record, and a parcel at a bus station may be out of reach.
- **The batch stands on ERPNext's delivery note, and nowhere a second time** (Delivery Engine). Its own records keep the order line, product, version and quantity, and no batch, so a stop there covers the whole product.
- **Each shop has a public page with its recalls,** and the page of a recalled product keeps saying so after its sale has ended (storefront, which would build both). That is how a buyer without a phone number at the till can learn of it.
- **The kind only proposes, and the Item decides.** ERPNext refuses to switch batches on once stock has moved, so the question is asked *before the first receipt* of an Item (ours).
- **A batch "not known" is an allowed answer at the till** (ours, on the author's own best argument against). A guessed batch is worse than none. A recall then treats that sale as affected.
- **Step before batches:** supplier, batch and expiry date are written on the count sheet, or the cartons are photographed, for goods that expire or can hurt somebody. It costs nothing in the software and can't be made up afterwards. Our loader for the opening stock refuses Items that need batches or serial numbers, so today such goods could only go in without them (*read in the code*).
- "Who bought it" also lists sales with no name at the till, as a number and a period, so that a notice in the shop can say which days it means (ours).
