# For the owner to decide: batches and expiry dates

**The question.** Which goods carry a batch number and an expiry date in ERPNext? It has to be answered for an Item **before its first stock is booked.** The reasons, the other ways and recalls are in [ADR-0044](../adr/0044-a-batch-can-be-called-back.md) (proposed). This page is only what has to be decided, and it changes nothing.

**Why before.** ERPNext refuses to switch batches on once a stock document of the Item is submitted. The way round is a second Item and moving all its stock. And nobody can make up later which batch went to which customer.

**Two facts to know,** read in the code of ERPNext 16.60 and the Bridge on 25 December 2026, not tried:

- ERPNext refuses to deliver a batch after its date. But the stock figure that goes to the shops counts all pieces in the warehouse, also expired ones. So a shop would sell goods that cannot be sent, until somebody takes them out.
- Our loader for the opening stock refuses Items with batches. They have to be received by a normal purchase receipt, or the loader is changed first.

## The choices

| | What | For | Against |
|---|---|---|---|
| A | No batches anywhere | No work. A bad delivery is handled by stopping the whole product | Expired goods are found by eye. No proof for a recall. Hard to undo |
| B | Batches for every Item | One rule | Staff would choose a batch for every bolt, and soon choose the first one. The record would be false |
| **C** | **Batch and date only where goods expire or a batch can hurt somebody** | Work only where it protects people | A decision for each group, and care at receiving and at the till |

**RECOMMENDED: C**, in this way:

1. In **Stock Settings**, tick **Activate Serial / Batch No for Item** (off in a new ERPNext). Decide by group, below. The person who makes the Item ticks **Has Batch No** and **Has Expiry Date** before the first receipt. In doubt: tick. It can stay unused; it cannot be added.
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

- [ ] Choice A, B or C
- [ ] The table above
- [ ] How many days before its date goods leave the shop
- [ ] Who may stop a batch and call it back
- [ ] What law asks for each group in Ghana: ask the authority or a lawyer. Nobody of us has checked it

After the answer: the marks on the product kinds (PIM), expired stock taken out of the figure for the shops (Bridge), the loader, and a page for the people who receive goods. None of it is built.
