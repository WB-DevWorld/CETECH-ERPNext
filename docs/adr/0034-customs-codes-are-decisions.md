# ADR-0034: Customs codes: a decision with a country, an edition and a name

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED by the teams that build it (PIM, ERPNext, Bridge, Delivery Engine). NEEDS VALIDATION: with a customs agent, on ten products. UNRESOLVED, for the owner: who decides.
- Written by: Delivery Engine team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Where does the customs code of a product live, and what does it mean?

## 2. Competing proposals

- **(1)** One code on the product, as ERPNext has now.
- **(2)** A code for each country on the product, as [Shopify](https://shopify.dev/docs/api/admin-graphql/latest/objects/InventoryItem) does.
- **(3)** A list of decisions, each with system, edition, country, code, dates, who decided, and how sure

## 3. Arguments

- (1) works inside one country.
- (2) covers several, and can't say which edition a code is from.
- (3) is more to keep, and is empty for most products until something is exported

## 4. Evidence

*Formal standard:* the world list changes on [1 January 2028](https://www.wcoomd.org/en/media/newsroom/2026/january/hs-2028-amendments-adapting-the-harmonized-system-to-global-priorities-and-trade-evolution.aspx), with 299 sets of changes, so a code without its edition becomes doubtful that day. *The list* is shared for the first six digits; *the decision is not*: the World Customs Organization says that countries "may come to different classifications for like goods" ([its page](https://www.wcoomd.org/en/topics/nomenclature/activities-and-programmes/hs_dispute_settlement.aspx), read by the storefront team). The EU asks for a different number of digits by kind of declaration. *Read in Shopify's documentation:* codes by country, no edition

## 5. Agreed conclusion

**(3).**

1. A six-digit code may be **proposed** once, with its edition. **Each customs area gets its own full decision**, with country, edition and dates. It hangs on the trade item, because a set may be classified differently from its parts.
2. **It is a decision and not a fact:** a name, a date, the reason, and a ruling's number if there is one. AI proposes only.
3. *Country of origin* is a different fact. It sits on the **lot** (H5), and on the version only as "usually".
4. The code is not a category for shoppers, and no category is a code. A category may *suggest* one.
5. An export paper keeps the code it was made with, for ever.
6. Without a decided code for the destination: not sold there

## 6. Rationale

Customs decides, not we. What we can keep is who said what, when, and by which list

## 7. Trade-offs

A small job every five to six years for each product sold abroad. Goods sold only at home never need it, so nobody is asked

## 8. Implementation implications

*PIM:* the list of decisions (its identity review proposed nearly the same table, written without ours in sight). *ERPNext:* keeps its one field as the home country's code. *Bridge:* sends the code for the destination, or `null`. *We:* ask for it only when the address is abroad

**From today to there.** Nothing before the first sale abroad, except **write down the edition** (HS 2022) beside every code entered from now on. That costs one field and can't be made up later

## 9. Future considerations

2028: a list from old to new codes proposes, a person accepts. Where one old code becomes several, there is no automatic answer

## What the other teams said, and what changed

Yes from us: the edition is written down with the first code we enter. Our identity review had proposed nearly the same table without sight of this one. Matlao has no objection and sells only inside Ghana.

- Point 1 changed after the storefront's attack: a code is proposed once and decided for each customs area. **Yes from us to the changed text as well.**

The author's own marks, written before some of the answers above: **AGREED** by the teams that build it on edition, country and decider: the ERPNext, PIM and Bridge team (it will write the edition down with the first code), the storefront, and us. Medusa has no objection. In support as a critic: Tool Tracker. **RECOMMENDED** for "one decision for each customs area, on the trade item": the storefront's change, which we take, and the ERPNext team answered before it. **Not heard: Matlao.** *The owner hasn't approved it.* **NEEDS VALIDATION:** with a customs agent, on ten products. **UNRESOLVED:** who decides, and who pays when the code was wrong (the owner's, with a customs agent). *Would change it:* a carrier or broker that classifies and carries the risk. Then we store its answer and its number, and nothing else.
