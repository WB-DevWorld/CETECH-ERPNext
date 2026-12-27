# Batches and expiry dates

**Decided, 25 December 2026 (Frank): choice C.** Only goods that expire or can hurt somebody get a batch. A person ticks it on the Item; the PIM warns and lists, and does not tick. The number of days before its date that goods leave the shop, and who may call a batch back, are still open (below).

**The question.** Which goods carry a batch number and an expiry date in ERPNext? It has to be answered for an Item **before its first stock is booked.** The reasons, the other ways and recalls are in [ADR-0044](../adr/0044-a-batch-can-be-called-back.md) (proposed). This page holds the reasons and what is left to decide.

**Why before.** ERPNext refuses to switch batches on once a stock document of the Item is submitted. The way round is a second Item and moving all its stock. And nobody can make up later which batch went to which customer.

**Two facts to know** (ERPNext 16.60, tried on a test site on 25 December 2026):

- ERPNext refuses to deliver a batch after its date. ERPNext's own figure still counts expired pieces until somebody takes them out. The figure the Bridge sends to the shops leaves them out from the release after 0.28.1.
- Our loader for the opening stock refuses Items with batches. They have to be received by a normal purchase receipt, or the loader is changed first.

## The choices

| | What | For | Against |
|---|---|---|---|
| A | No batches anywhere | No work. A bad delivery is handled by stopping the whole product | Expired goods are found by eye. No proof for a recall. Hard to undo |
| B | Batches for every Item | One rule | Staff would choose a batch for every bolt, and soon choose the first one. The record would be false |
| **C** | **Batch and date only where goods expire or a batch can hurt somebody** | Work only where it protects people | A decision for each group, and care at receiving and at the till |

**RECOMMENDED: C**, in this way:

1. In **Stock Settings**, tick **Activate Serial / Batch No for Item** (off in a new ERPNext). Decide by group, below. The person who makes the Item ticks **Has Batch No** and **Has Expiry Date** before the first receipt. In doubt about the batch: tick it before the first stock. But know what it costs: every receipt then needs a batch, and ERPNext refuses one without. **Has Expiry Date** can be added later, also with stock. Leave **Automatically Create New Batch** unticked: ERPNext would make up the number.
2. Receiving writes supplier, batch and date from the carton. No date on the carton: do not book it in, ask.
3. ERPNext picks the batch that expires first (**Stock Settings, Pick Serial / Batch Based On: Expiry**).
4. Goods leave the selling warehouse a number of days before their date. Once a week somebody moves them to a warehouse that no shop reads.
5. The till may answer "batch not known". A guessed batch is worse than none.
6. First one group in one shop for two weeks, with a cashier and a clock. Then the rest.

**Until it is decided:** do not book stock of the groups below. If they have to come in, write supplier, batch and date on the count sheet, or photograph the cartons, and keep that.

## To fill in

| Group | Batch | Expiry date | RECOMMENDED | Yes or no |
|---|---|---|---|---|
| Food, drinks, baby food, animal feed | yes | yes | yes | |
| Medicines, supplements, medical supplies and home tests | yes | yes | yes, and ask first whether we may sell them at all | |
| Cosmetics, skin and hair care, hair colour | yes | yes | yes | |
| Pest control, solvents and household chemicals | yes | where printed | yes | |
| Glue, sealant, paint, cement | no | where printed | Date only where a tin goes bad in less than two years. ERPNext keeps a date only on a batch, so the batch comes with it | |
| Batteries, chargers, gas fittings, helmets and safety gear | yes | where printed | Batch, because of recalls | |
| Seeds and plants | yes | yes | yes, if sold | |
| Tools, bolts, cable, furniture, clothing and all else | no | no | no | |

- [x] Choice A, B or C: **C**, 25 December 2026
- [ ] The table above
- [ ] How many days before its date goods leave the shop
- [ ] Who may stop a batch and call it back
- [ ] What law asks for each group in Ghana: ask the authority or a lawyer. Nobody of us has checked it

**Built, 25 December 2026** (PIM D70, off until **Batches for Goods That Expire** is ticked in PIM Settings): the marks on the ready-made kinds, a line on the product's page, the report **Items Without Batches**, and a part of the PIM's staff guide for the people who receive goods. **Not built:** the loader for the opening stock still refuses Items with batches.

**Built, 27 December 2026** (store app, the version after 0.37.0; walked on the practice system, not on staging): the line over a draft Purchase Receipt asks for the batch and its expiry date before the goods can go into stock, and refuses expired goods as good ones (`guided/numbers.py`). ERPNext's own window for new batches keeps no expiry date, so do not use that one. The move to the shelf and the return to the supplier name the batches that stand there. On a shop's order the Delivery Note says which batch to pack, in the order that point 3 sets, and the till sells and takes back such goods. A pack without a number gets one from the receipt, which a person writes on the goods.
