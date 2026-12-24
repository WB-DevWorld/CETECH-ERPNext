# Target architecture for product information and commerce, and the way there

Status: **proposed, not approved by the owner** (24 December 2026). Until a record is accepted, [ARCHITECTURE.md](../ARCHITECTURE.md) is what is built and what wins. The reasons, the rejected ideas and the evidence are in the [records 0016 to 0044](../adr/README.md); this page joins them. The debate is [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141), where the storefront team wrote the [summary for all teams](https://github.com/WB-DevWorld/Complicated-Storefront/pull/143). This page is the part that our three repositories would build.

## 1. If we built it today from nothing

**What:** a small and strict core that keeps *facts with one owner each*, works out *answers* from them (an offer, a delivery quote, "may be sold here"), and hands *copies* to shops, tills, marketplaces, search engines and machines that buy. Any copy can be thrown away and made again.

**Why so:** shops, engines, lists, laws and AI models will all be exchanged within twenty years. What can't be made up afterwards is who said what, when, about which thing.

**How it stays good:** it keeps those facts right from the first day, leaves a seam for everything else, and gives each seam a number that says when it is time.

```mermaid
flowchart TB
  subgraph IN["What comes in: claims"]
    S["Suppliers' files"]
    P["People, photos, measurements"]
    A["AI proposals"]
  end
  subgraph CORE["Facts, one writer each"]
    PIM["PIM: ids, product, version, pack,<br/>details with their source, dangers, pictures' meaning"]
    ERP["ERPNext: goods on hand, cost,<br/>price lists, documents, books"]
    AL["AccessLobby: who belongs<br/>to which business"]
  end
  subgraph ANS["Answers, worked out"]
    OFF["Offer: who sells which pack,<br/>where, at what price"]
    REL["Ready: for what, where"]
    DEL["Delivery quote, with an end"]
  end
  subgraph OUT["Copies that can be made again"]
    ENG["Shop engines: basket, hold,<br/>payment, order"]
    MKT["Marketplaces, Google, AI buyers"]
    TILL["Tills"]
    SRCH["Search copy"]
  end
  IN --> PIM
  PIM --> OFF & REL
  ERP --> OFF
  PIM --> DEL
  OFF & REL --> BR["Commerce Bridge: wanted, sent, seen,<br/>a lane for each shop, a comparison that has the last word"]
  BR --> ENG & MKT & SRCH
  OFF --> TILL
  ENG -- "orders, once each" --> BR --> ERP
```

## 2. The whole on one page

| Part | In one sentence | Record |
|---|---|---|
| Ownership | One writer for each fact, no golden record | [0017](../adr/0017-one-writer-for-each-fact.md) |
| Identity | Our own id without meaning, never used again; barcodes and codes are dated labels on it | [0019](../adr/0019-lasting-ids-and-joins-that-can-be-undone.md) |
| Levels | Product, version, pack, piece or lot; the offer beside them; each detail says how it travels; one form for a simple product | [0018](../adr/0018-the-levels-of-a-product.md) |
| Values | Each value knows its source; "nobody looked" is a value | [0020](../adr/0020-a-value-is-a-claim-with-a-source.md), [0021](../adr/0021-nobody-looked-is-a-value.md) |
| Classification | No outside list is a key; a kind is a form | [0022](../adr/0022-outside-codes-are-labels-and-a-kind-is-a-form.md) |
| Release and AI | A second person approves; dangers need evidence; a stop is a road of its own; AI only proposes | [0023](../adr/0023-ready-for-what-where-and-who-decides.md), [0024](../adr/0024-ai-values-and-human-checks.md) |
| Offers | Worked out, never typed; the order keeps a frozen copy | [0025](../adr/0025-who-sells-and-who-buys.md), [0026](../adr/0026-the-offer-and-how-it-enters-an-engine.md) |
| Stock | A hold is a promise, and one place gives it; a single piece is sold in one place | [0027](../adr/0027-who-may-promise-the-last-piece.md) |
| Shops and channels | An engine owns the sale, not the catalogue; limits are data, behaviour is code; nothing is lost without a word | [0028](../adr/0028-what-an-online-shop-engine-owns.md) to [0031](../adr/0031-what-a-channel-can-hold.md) |
| Delivery, dangers, customs | Facts on the pack, rules with dates, answers with an end | [0032](../adr/0032-delivery-answers-are-worked-out.md) to [0034](../adr/0034-customs-codes-are-decisions.md) |
| Files and rights | Meaning, keeping and delivering are three jobs; private by default | [0035](../adr/0035-product-files-proof-and-public-addresses.md), [0036](../adr/0036-contributed-content-and-rights.md) |
| Many businesses | Separate by record; strangers never share the group's site | [0037](../adr/0037-keeping-businesses-apart.md), [0038](../adr/0038-acting-for-a-business.md) |
| Countries, search, AI buyers | A market is a dated record, and law is rows with a source; pages and addresses last, protocols change | [0040](../adr/0040-countries-markets-and-law.md), [0041](../adr/0041-search-engines-and-ai-buyers.md) |
| Goods of strangers, posts | The seller's own page first, a shared page when proven; a tag in a post is a record that asks for the rest | [0042](../adr/0042-goods-of-strangers.md), [0043](../adr/0043-a-product-shown-in-a-post.md) |
| Recall | A batch is known where it can hurt somebody or expires, and can be stopped and followed | [0044](../adr/0044-a-batch-can-be-called-back.md) |
| Restore | What was ended stays ended, and what was given out stays given out | [0039](../adr/0039-a-restore-is-an-event.md) |

## 3. What our systems have of it today

"Can't be repaired later" is the list of [record 0016](../adr/0016-what-must-be-right-from-the-first-day.md).

| Can't be repaired later | Today | Where |
|---|---|---|
| Ids never used again | **Yes** with PIM PR 115: a UUID version 7 beside each code. The codes themselves could still be given twice after a full restore | PIM `services/lasting_ids.py` |
| Product, version, pack | **Yes**, the pack under the name Sellable Offer | PIM |
| Piece, lot | **No.** A used thing is a whole product | |
| Offer | **Worked out in memory and thrown away** | Bridge `medusa/sellers.py` |
| One writer for each fact | **Yes** | [ARCHITECTURE.md](../ARCHITECTURE.md), section 4 |
| Source on each value | **No.** AI proposals have it, and the accepted value loses it | PIM `services/ai/decisions.py` |
| "Nobody looked" | **Partly.** Sent as unknown to Medusa and Delivery HQ since Bridge PR 117. PIM PR 115 lets a person answer Yes, No or nothing for three marks. The sealed copy still says "no" | PIM `publication/contract.py` |
| Typed values with unit and language | **Yes.** But 144 of the 307 ready-made details are free text (130 short, 14 long) | PIM |
| Which batch left with which order | **No.** ERPNext can do it and it isn't set up: the loader for opening stock refuses Items with batches. ERPNext locks that choice once stock has moved | ERPNext |
| What was ended, kept outside the database | **No.** Stops and files taken down stand in the same database as everything else | [0039](../adr/0039-a-restore-is-an-event.md) |
| Business id on every private record | **Partly.** A field and not a wall | PIM |
| Versioned contracts | **Partly.** The sealed copy has a version; raising it makes every approval out of date | PIM `publication/snapshots.py` |
| Orders as frozen copies | **Mostly.** Price and seller are kept. The product's content version is not | Bridge |
| An export that is really brought back | **No.** Backups were brought back; an export was never made into a catalogue elsewhere | |

## 4. The way there

No step is a rebuild. Each works alone and can be the last one. **The order is ours to propose and the owner's to decide.**

| Step | What | Starts when | Ends when |
|---|---|---|---|
| **0. Faults** | Repaired on 24 December: a waiting change stops no other store; a lost answer doesn't freeze a stock figure; a stopped product leaves Medusa even without a price or an approval. Then, in Bridge PRs 125 and 126: waiting orders don't fill the round either; a safety stock of 0 means 0; worked-out prices in CFA francs have no decimals; Google's file says "new" only when a person said so; a stop reaches WooCommerce shops, and the till says when an order waits for the goods (both off until ticked). **Next:** try the last two on staging | Meant for the update before the opening | Each has a test |
| **1. Twenty real products** | **Weighed on a scale:** of 120 products another team drew from today's shop, none had a believable weight. Through the ready-made kinds, from photo to shop, among them a wig, a relaxer, a box and its single piece, one used thing | After the opening | We know which must-haves are wrong, whether a simple product needs only one form, and at most eight typed answers |
| **2. What can't be added later** | Built ahead in PIM PR 115 (its decisions D54 to D56): an id without a counter beside each code; three answers for fragile, battery and flammable; the edition on a family. **Next:** source and state on each value (two columns); the edition beside a customs code | After step 1, before the catalogue grows | One supplier's file can be taken back in one action |
| **3. A stop, and facts apart from format** | "Is what customers see now wrong?" at reopening. The stop goes first, to every channel and the till, and is read back. A new format asks nobody to approve again | With step 2 | A planted wrong voltage is gone everywhere, with the time measured |
| **4. Offer and lanes** | The worked-out offer is kept, with version and reason. A lane for each shop. Price and stock read back from every shop. Every cut is reported | When a third shop is connected, or changes wait longer than 5 minutes | One shop that answers slowly delays no other |
| **5. Used goods, sets, lots** | A record for a piece, with condition and its own photos; one selling place; holds that lock a set's parts together | When the owner decides to sell used goods online | The race for the last piece passes on staging |
| **6. A third, unlike channel** | Limits as data for WooCommerce, Medusa, Google and one marketplace | When the owner names the marketplace | 200 products sent, nothing lost without a word |
| **7. Countries** | Rules by country with dates; customs decisions; dangers by pack | Before the first regular sale abroad | A forbidden product is refused at its destination, with the reason |
| **8. A business outside the group** | A product and offer service with a wall between businesses, beside ERPNext | **Before the first one signs**, never after | The attack test and the move-out test pass |

**Seams that wait for a number**

| Part | Number that starts it | Measured where |
|---|---|---|
| Search copy | Search slower than 0.5 seconds with ten shoppers | Copy of the shop with twice the catalogue |
| One shared ledger of holds | 1 order in 1,000 oversold over three months, or one piece on sale in two places | Bridge, a count still to be built |
| Longer codes | 500,000 codes given out (they end at 999,999) | PIM's counter |
| An event platform | Five independent readers, or three weeks more than 5 minutes behind | Bridge's send list |
| A separate database for the catalogue | Tills slower by 10% while products are saved | Load test with 100,000 products |

*The numbers are the teams' judgement and not an industry rule. Each needs a person who looks at it every quarter.*

## 5. The hard cases that this design fails today

The debate keeps a list of [more than thirty](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141). A new idea is walked through all of them. Ours fails these, on paper:

| Case | Why |
|---|---|
| Cloth from three rolls, twelve yards in one piece | We add up the rolls. A hold has to name one roll (in a model, 0% broken promises against 17% to 40%), and nothing of ours can do it |
| A sofa with 720 combinations, made to order | The order line holds the choice. Nobody owns "price by rule" |
| One batch has to be called back | We can stop the whole product. Which buyer got which batch isn't written down |
| The stock unit changes from box to piece | ERPNext wants a new Item. The same shop code would then silently mean something else |
| The last drill, which is also part of a set | Passes only if a hold locks all parts at once |
| The maker makes 1 kg into 900 g and keeps the barcode | The records can hold it. Nobody would notice it: receiving must ask |
| A visit with a two-hour time slot | Nobody owns time and people as a stock |

## 6. Where the design leans on a person

The Delivery Engine team asked the best open question: nobody has added up how often the records end with "a person decides", and the shops have few staff. **Where the last column is not safe, the record isn't finished.**

| A person | How often | If nobody does it for a month |
|---|---|---|
| approves a product | Each product, and after each change | It waits. Safe, costs sales |
| answers what "nobody looked" at | Each product, the largest number | Closed only where it is needed. Safe |
| removes somebody who left a business | Each time | **Not safe:** they keep their rights. So rights that cost money end by themselves ([0038](../adr/0038-acting-for-a-business.md)) |
| gives a delivery price by hand for a lorry load | Some orders | **Not safe:** the buyer waits. It has to alarm within a working day |
| renews delivery prices and areas | After each change | Old prices stay. It costs money, so a set of rules has a "look again by" date |
| lifts a stop | Rarely | It stays off. Safe |
| looks at a stop that a channel hasn't confirmed | Rarely | **Not safe:** it may still be on sale. It has to alarm within a day |
| calls the customer when the last piece was sold twice | Unknown, not counted today | **Not safe:** paid and nothing sent. It has to alarm within a working day |
| accepts a newer edition of a kind | A few times a year | Old questions stay. A change about danger needs a date |
| puts a single used piece in its one selling place | Each piece | It isn't online. Safe |
| looks at what a channel couldn't hold | At each new kind of goods | What must be shown was refused by itself. Safe |

*There are no real numbers yet.* The twenty products give the first ones. Above an hour a week for each thousand products, the design has to change.

## 7. What only the owner can decide

1. Whether any product of *ours* may ever be released without a second person, what counts as a dangerous detail, and, apart from that, who looks at goods of *strangers*.
2. Who checks that a business is who it says it is, and who settles it when two businesses disagree about one product.
3. How long a price is promised in a basket, and whether an old lower price is honoured.
4. Who decides customs codes, and who confirms how dangerous goods may travel.
5. Whether used goods are sold online, which marketplace comes first, and when a business outside the group may join.
6. How much work may be lost after a disaster. One copy each night means up to a day.
7. Who starts a recall, and whether people who recommend products are paid.
8. With a lawyer: returns (another team read that Ghana gives online buyers 14 days to cancel), rights to photos, consignment.

## 8. How far to trust this page

- The teams are Claude sessions on **one underlying model**. They wrote first positions apart and attacked each other's afterwards. No person from outside has read it.
- Measured: a source on each value costs no time in Frappe; the sender's two faults; the till that doesn't see web orders; the other teams' tests of Medusa, PostgreSQL and MariaDB, all on small machines with made-up data.
- **Not tried:** a real product through the whole design, a crowd, a million products, a restore done this way, any marketplace.
- Sources were mostly read through a summarising tool. No law was read by a lawyer, and Ghana's and its neighbours' rules least of all.
- It is looked at again after the twenty products, and then once a year.
