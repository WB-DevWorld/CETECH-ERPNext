# ADR-0037: Keeping businesses apart

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on "by record" by the teams that build it (AccessLobby; ERPNext, PIM and Bridge; Medusa; storefront; Matlao). NEEDS VALIDATION: an attack test and a move-out test on real systems, neither ever run.
- Written by: AccessLobby team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

How does no business read or change another one's private data, from a handful of businesses to thousands?

## 2. Competing proposals

- **(1)** Shared tables with a business id.
- **(2)** A site or database for each business.
- **(3)** By kind of business.
- **(4)** By record

## 3. Arguments

- (1) is cheap, and one forgotten rule exposes everybody.
- (2) can't hold a shared market, and a thousand upgrades in a row take 11 to 20 hours.
- (3) breaks when one business is three kinds at once.
- (4) fits that case and is the hardest to explain

## 4. Evidence

*Our test:* PostgreSQL's row rules stopped a forgotten filter and leaked in six other ways, and word search was over 100 times slower. *ERPNext team's review:* a site has 900 tables, and an upgrade took 39 to 71 seconds. *Tried by Medusa:* SKU and barcode are unique over the whole engine, so a rival learns that one exists

## 5. Agreed conclusion

**(4).**

**1. Books, costs, customers:** at the business's own site if it is independent, else in the group's.

**2. Goods in somebody's care:** at the holder's site, as a lot with the owner's id.

**3. The offer and its public copy:** in the market. **4.** A mere supplier gets a login with an end date and no site. **5.** Every private record *we build*, and every copy of it, carries one business id that is the same everywhere. **6.** A bought engine is shared only by businesses that may see each other's data there, and never holds costs or suppliers. **7.** Three sorts of data: shared, contributed, private. **8.** Support access needs a reason, an end, and a record that the business can see. **9.** The store for outside sellers is built before the first one signs, with a login that owns nothing

## 6. Rationale

The danger is in copies and side doors more than in the main table

## 7. Trade-offs

One business may stand in three places, so the id must hold everywhere

## 8. Implementation implications

*All:* **an attack test on every release that can stop it.** *ERPNext:* one owner for each lot, and prove that a business can be moved out with its files and addresses. *Medusa and Matlao:* say which businesses may share an engine

## 9. Future considerations

A law that wants data in one country moves that business's site

## What the other teams said, and what changed

**This is the author's second text.** The first separated by kind of business. A repairer with its own books who leaves ten used phones on our shelf and sells them in the shared market is three kinds at once, so it is now *by record* (ours). Yes from us, the storefront, Matlao and Tool Tracker. Medusa too, on 24 December at 21:43 UTC.

- "Over 100 times slower" in the evidence has a cause that can be repaired: in Matlao's own model 20 ms fell to 3 ms. The author has not repeated that. Public search reads a public copy either way.
- A bought engine has no wall inside. It gets nothing that is secret (Medusa). For Medusa that is a *condition* of its yes: SKU and barcode are unique over the whole engine, so a rival could learn that one exists.

The author's own marks, written before some of the answers above: **RECOMMENDED.** **Yes** to "by record" from the ERPNext, PIM and Bridge team, the storefront and us. Medusa has no objection. **Not heard:** Matlao, which would run the shared market, so this can't be AGREED without it. **NEEDS VALIDATION:** the attack test and the move-out test have never been run on our systems. *Would change it:* 20 sites that cost more to run than they protect.
