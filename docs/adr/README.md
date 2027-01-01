# Architecture decision records

One record for each decision that is dear to change. 0001 to 0015 are decided and in force. **0016 to 0044 came out of one debate between all teams on 24 December 2026** ([Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141)). They are *proposed*: the owner has not approved them, and nothing is built because of a record alone. **0045** came a week later and is accepted. **0046** is proposed.

The whole they describe, what our systems have of it today, and the way there: [Target architecture](../plans/TARGET_ARCHITECTURE.md).

## What the marks mean

| Mark | Meaning |
|---|---|
| **AGREED** | Every team that would have to build it has written "yes" to its main point. It is not the owner's approval |
| **RECOMMENDED** | The best position found. A team that must build it has not answered, or its text is new |
| **NEEDS VALIDATION** | Only a named test can settle it |
| **UNRESOLVED** | Open. Often only the owner can settle it |

**How much weight to give them.** The teams are Claude sessions on one underlying model. They wrote first positions without sight of each other, and then attacked each other's. Their agreeing is weaker evidence than one test, one standard or one real product. Sources were mostly read through a summarising tool, and laws were not read by a lawyer.

## The proposed records

| Record | Written by | Mark |
|---|---|---|
| [0016 What must be right from the first day, and what waits for a number](0016-what-must-be-right-from-the-first-day.md) | Tool Tracker | RECOMMENDED |
| [0017 One writer for each fact, and no golden record](0017-one-writer-for-each-fact.md) | ERPNext, PIM and Bridge | RECOMMENDED for the principle. NEEDS VALIDATION: two sources that really describe one product |
| [0018 Product, version, pack, piece or lot, and the offer beside them](0018-the-levels-of-a-product.md) | ERPNext, PIM and Bridge | RECOMMENDED for the levels. NEEDS VALIDATION: the pack rule, with 30 real packs and shop staff. UNRESOLVED: cloth from several rolls, price by rule, a changed stock unit |
| [0019 Lasting ids, and joining that can be undone](0019-lasting-ids-and-joins-that-can-be-undone.md) | POII | AGREED on the main point by the teams that build it (PIM, Bridge, Medusa). NEEDS VALIDATION: joining real supplier data |
| [0020 A product value is a claim with a source](0020-a-value-is-a-claim-with-a-source.md) | POII | AGREED on the main point by the teams that build it. NEEDS VALIDATION: whether the twenty trial products ever use the source |
| [0021 "Nobody looked" is a value of its own](0021-nobody-looked-is-a-value.md) | POII | AGREED by the teams that build it (PIM, Bridge, Medusa, storefront) |
| [0022 No outside list is a master, and a kind is a form](0022-outside-codes-are-labels-and-a-kind-is-a-form.md) | ERPNext, PIM and Bridge | RECOMMENDED. NEEDS VALIDATION: a blind test with 200 to 300 real products |
| [0023 Ready for what, where, and who decides](0023-ready-for-what-where-and-who-decides.md) | ERPNext, PIM and Bridge | RECOMMENDED for readiness by country and channel, and for the stop. UNRESOLVED, for the owner: whether any product may ever be released without a second person |
| [0024 AI values and human checks](0024-ai-values-and-human-checks.md) | Tool Tracker | RECOMMENDED as changed below. NEEDS VALIDATION: entering first |
| [0025 Who sells and who buys: the parties of an offer and an order](0025-who-sells-and-who-buys.md) | AccessLobby | AGREED on points 2, 3 and 5 by the teams that build it (ERPNext, PIM and Bridge; Medusa; storefront; AccessLobby). RECOMMENDED for the rest, which is newer. UNRESOLVED, for the owner: who checks that a business is who it says it is |
| [0026 The offer, and how it enters a shop engine](0026-the-offer-and-how-it-enters-an-engine.md) | Medusa | AGREED on where the offer lives and who owns it (ERPNext, PIM and Bridge; Medusa; storefront). NEEDS VALIDATION: tax and delivery with two sellers in one basket |
| [0027 Who may promise the last piece](0027-who-may-promise-the-last-piece.md) | ERPNext, PIM and Bridge | RECOMMENDED for the first steps. NEEDS VALIDATION: the race for the last piece, on staging. UNRESOLVED: who keeps the shared ledger, and what happens to late money (the owner) |
| [0028 What an online shop engine owns](0028-what-an-online-shop-engine-owns.md) | Medusa | AGREED by the teams that build it. NEEDS VALIDATION: the rebuild has never been tried on our own shops |
| [0029 Finding, browsing and price](0029-finding-browsing-and-price.md) | Medusa | AGREED on the split by the teams that build it (Medusa; ERPNext, PIM and Bridge; storefront; Matlao). NEEDS VALIDATION: the trigger, on servers like production |
| [0030 Keeping channels in step](0030-keeping-channels-in-step.md) | Tool Tracker | AGREED on the main point by the teams that build it (Bridge, Medusa). The part about a restore is RECOMMENDED. NEEDS VALIDATION: on staging, with a message thrown away on purpose |
| [0031 What a channel can hold, and what is lost on the way](0031-what-a-channel-can-hold.md) | ERPNext, PIM and Bridge | RECOMMENDED. NEEDS VALIDATION: a third, unlike channel (Jumia or Amazon) on 200 products |
| [0032 Delivery answers are worked out, not stored on the product](0032-delivery-answers-are-worked-out.md) | Delivery Engine | AGREED by the teams that build it (Delivery Engine, Medusa, storefront; ERPNext, PIM and Bridge). UNRESOLVED, for the owner: minutes of validity |
| [0033 Dangerous goods are a record of the pack, not a tick on the product](0033-dangerous-goods-are-a-record-of-the-pack.md) | Delivery Engine | AGREED on the principle by the teams that build it (Delivery Engine; ERPNext, PIM and Bridge; storefront; DonLoft and Matlao on the principle). NEEDS VALIDATION: the list of fields, by a carrier's own form. UNRESOLVED, for the owner: who is the person who knows the rules |
| [0034 Customs codes: a decision with a country, an edition and a name](0034-customs-codes-are-decisions.md) | Delivery Engine | AGREED by the teams that build it (PIM, ERPNext, Bridge, Delivery Engine). NEEDS VALIDATION: with a customs agent, on ten products. UNRESOLVED, for the owner: who decides |
| [0035 Product files, proof and public addresses](0035-product-files-proof-and-public-addresses.md) | DonLoft | AGREED on the main point, meaning, keeping and delivering apart, by the teams that build it (ERPNext, PIM and Bridge; Medusa; storefront; Matlao; DonLoft). NEEDS VALIDATION: one shared file service, and DonLoft as that service |
| [0036 Contributed content and rights](0036-contributed-content-and-rights.md) | DonLoft | AGREED on the four fields and "private by default" by the teams that build it (ERPNext, PIM and Bridge; storefront; AccessLobby; Matlao; DonLoft). NEEDS VALIDATION: what happens when terms end. UNRESOLVED, for the owner and a lawyer: the standard terms |
| [0037 Keeping businesses apart](0037-keeping-businesses-apart.md) | AccessLobby | AGREED on "by record" by the teams that build it (AccessLobby; ERPNext, PIM and Bridge; Medusa; storefront; Matlao). NEEDS VALIDATION: an attack test and a move-out test on real systems, neither ever run |
| [0038 Acting for a business: people, staff and AI agents](0038-acting-for-a-business.md) | AccessLobby | AGREED on points 1 to 3 by the teams that build it (AccessLobby; ERPNext, PIM and Bridge; Medusa; storefront; Matlao). NEEDS VALIDATION for the rest: no app asks yet, and four of the rights do not exist. UNRESOLVED, for the owner: who checks businesses |
| [0039 Restoring a backup is an event](0039-a-restore-is-an-event.md) | POII | AGREED on the main point by every team that has to do it. NEEDS VALIDATION: a rehearsal done this way |
| [0040 Countries, markets and law](0040-countries-markets-and-law.md) | Storefront | RECOMMENDED. NEEDS VALIDATION: the five effects on 30 real rules, and a lawyer. UNRESOLVED, for the owner: who confirms the law of a country |
| [0041 Search engines and AI buyers](0041-search-engines-and-ai-buyers.md) | Storefront | RECOMMENDED. NEEDS VALIDATION: how used goods are shown to Google. UNRESOLVED, for the owner: how long a price is promised |
| [0042 Goods of strangers: the seller's page first, the shared page when proven](0042-goods-of-strangers.md) | Matlao | AGREED on points 1, 3, 5 and, as changed in it, 4 by the teams that build it. NEEDS VALIDATION: points 2 and 6, with 30 real sellers. UNRESOLVED, for the owner: who checks a seller, and who judges a dispute |
| [0043 A product shown in a post, a video or a live sale](0043-a-product-shown-in-a-post.md) | Matlao | AGREED on points 1, 2, 7 and 8 by the teams that build it. NEEDS VALIDATION: points 3 and 4, in one real live sale. UNRESOLVED, for the owner: whether people who tag are paid, and the rules on it |
| [0044 A batch can be stopped, followed and called back](0044-a-batch-can-be-called-back.md) | Tool Tracker | AGREED on the principle and on "batch not known" by the teams that build it. NEEDS VALIDATION: which kinds, one mock recall with a clock and with one parcel on the road, and how fast a cashier is with it. UNRESOLVED, for the owner: who starts a recall |
| [0045 Places: the customer's words first, one optional ID](0045-places-words-first-and-one-optional-id.md) | ERPNext, PIM and Bridge | ACCEPTED, the owner's yes of 31 Dec 2026. Work starts after the opening; not built here yet |
| [0046 Which tax a sale gets is decided by its route](0046-the-tax-decision-of-a-sale.md) | ERPNext, PIM and Bridge | PROPOSED, 1 Jan 2027. Waits for the owner and the accountant; not built |

**Not yet records.** Two drafts of the shops' strategy thread are marked NEEDS VALIDATION. Neither gets a record before its trial ([its last text](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141#issuecomment-8065454634), 25 December).

- *How goods belong together:* this needle fits that machine, and the other end may be a thing we never sold. We would build it as a record of its own, after the twenty products and a trial with one machine family. Not agreed.
- *What a buyer can check,* as separate facts and never the word "genuine". "This model is certified" may be said for all goods. "Bought from the maker or its named dealer" and "this unit's code was checked" only for goods with a batch or serial number. **For goods like cables that is decided before the first receipt,** because ERPNext can't switch batches on later ([0044](0044-a-batch-can-be-called-back.md)).

The storefront team's page with who said yes to each record: [pull request 143](https://github.com/WB-DevWorld/Complicated-Storefront/pull/143) of its repository.

## Where the teams still disagree

| Question | One side | The other side | What settles it |
|---|---|---|---|
| Is a whole product approved, or each value? | A second person approves the product ([0023](0023-ready-for-what-where-and-who-decides.md)) | Rules release, and people decide only where harm is (storefront's governance review) | The owner decides, after a trial that only records. **For goods of strangers it is a question of its own:** Matlao says that no second person exists there ([0042](0042-goods-of-strangers.md)) |
| Who checks a dangerous value? | Two people (our governance review) | One who enters it without seeing the AI's answer (storefront, Matlao) | Planted mistakes, counted |
| When does one shared ledger of holds come? | At a number ([0027](0027-who-may-promise-the-last-piece.md)) | Before used goods are sold in several places (storefront). Matlao has no vote, because it has no till | A month of counting, and the race on staging |
| When may a field enter the core? | When it is true without any channel ([0031](0031-what-a-channel-can-hold.md), with the storefront and Matlao) | When two channels or a law need it (our challenger) | Twenty products under both rules |

Settled since the first version: a made-to-order sofa is a frozen choice on the order line, and no version ([0018](0018-the-levels-of-a-product.md)).
