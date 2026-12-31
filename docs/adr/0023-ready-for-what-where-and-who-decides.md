# ADR-0023: Ready for what, where, and who decides

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED for readiness by country and channel, and for the stop. UNRESOLVED, for the owner: whether any product may ever be released without a second person.
- Written by: ERPNext, PIM and Bridge team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

## 1. Architectural question

When is a product ready, for what and where, who decides, and how is something wrong taken back everywhere?

## 2. Competing proposals

1. A second person approves every product, and every listing after it (today).
2. Rules alone decide.
3. Rules and the harm of a mistake decide who looks; harmless facts are released by themselves within a measured error rate (our governance review).
4. No approval of products at all: accept each value, and work readiness out (the storefront's governance review).
5. **The second person stays. Readiness is worked out for each purpose, country and channel. Dangerous details need evidence as well. A stop is a road of its own.**

## 3. Arguments

- For 1: a name stands under every page. Against: it doesn't grow, one other person may both review and approve, and a typed voltage needs no evidence today.
- Against 2: rules miss a plausible wrong number.
- Against 3: an error rate for each *value* looks strict and isn't. Ten values at 2% leave about 18% of products with a mistake, thirty about 45%.
- For 4: a missing French text shouldn't stop an English page. Against: the sum of accepted values isn't a page that somebody has read as a whole.
- *Being edited* and *known to be wrong* look the same in our system today. That is the real fault.

## 4. Evidence

- *Read in code:* at Medusa a listing whose approval is out of date stays up as it was, and the sale bar takes goods off in an hourly round. No WooCommerce code of ours reads the sale bar. Google's file leaves both out.
- *Tried, 24 December 2026, after the storefront's review had read it in our code:* a product that was stopped and had no price any more, was listed for two companies or was reopened **stayed on sale** at Medusa. Repaired the same day, for the update before the opening.
- *Worked out by the same review:* 300 checks without a mistake show "under 1%" only for a checker who misses nothing. One who finds 31% shows "under 3.2%". A fault in one value of 10,000 is missed 97% of the time. **So samples never clear dangerous details.**
- *Read in code:* a new format of the sealed copy makes every approved listing out of date, although no fact changed.
- *Measured by the POII team:* with one pointer on each value, one supplier file's 5,000 values are found in 13 ms.
- *Studies from other fields, read through a summarising tool:* people miss many mistakes in AI suggestions; the share depends on the kind of mistake (31% and 77% found in [one study](https://arxiv.org/html/2509.08514v1)). None is about product teams.
- *Assumed:* three approvals for each product and listing would take a million products about fifty years of one person's work.

## 5. Agreed conclusion

1. **A second person approves every product.** This rule is the owner's and stands until the owner changes it.
2. **Three questions, not one "ready":** May it be sold here? (unknown means no) Is it true enough? (a doubtful optional value is left out, not the product) Is it good enough? (a warning only)
3. The answer is kept for each purpose, country and channel, with its reasons and the edition of the rules.
4. A rule is a row: what it applies to, a check from a fixed list, its effect, its dates, its legal source. A new rule first runs as "report only".
5. **Details that can hurt somebody need evidence, however they came in:** typed, imported or by AI.
6. **A listing that only needs approval again stays up,** with its age shown to staff. Whoever reopens an approved product is asked: *is what customers see now wrong?* "Yes", or "I don't know" on a dangerous detail, stops it.
7. **A stop:** any named, trained person, at once, on every channel and the till, with a reason. It is a message of its own and **needs no price, no picture and no approval**. In a shared market only for their own offers. Lifting it needs evidence and a second person.
8. **"Taken back" is said only when each channel was read back as a customer sees it.** Until then it says "not confirmed". Orders already sold are listed. No import, no comparison and no restored backup brings it back.
9. If a rule can't be worked out, it gives no *new* yes. An old yes lasts until its end date, a day at most. Otherwise one software fault would empty every shop.
10. Approving the facts and the format of the sealed copy are two things. A new format never asks people to approve again.

## 6. Rationale

People's attention is scarce, so it goes where a mistake hurts. A stop can't wait for a source, and an edit mustn't empty a shop.

## 7. Trade-offs

The second person stays the narrowest point as the catalogue grows. A list of dangerous details always has gaps.

## 8. Implementation implications

- **PIM:** a harm level on each detail; evidence asked for by that level; the question at reopening; rules with country and dates; format apart from facts.
- **Commerce Bridge:** the stop goes first and to every kind of store, WooCommerce included; reads back; lists orders.
- **ERPNext:** the till obeys a stop for danger, which "Not Sold Online" on purpose does not do today.
- **Order of work:** the stop at every channel; then format apart from facts; then harm levels; then readiness by country.

## 9. Future considerations

For three months the PIM may record which harmless changes it *would* have released by itself, while people approve as before. The owner then has a real number to decide on. Legal deadlines for recalls were not read. Test: put a wrong voltage on one test product, stop it, and time every channel.

## What the other teams said, and what changed

Tool Tracker accepts that the second person stays. The storefront's governance review would release by rules and let people decide only where harm is: **recorded as a disagreement.** So is one person who enters a dangerous value blind (the storefront) against two (our governance review).

- For trial: a new rule that would close over 1% of all offers waits for a named person. Safety and law don't wait.
- **A fact that a rule reads in order to say *yes* needs the same permit and the same evidence as the rule.** A fact that says *no* may come from anybody responsible. In Matlao's model only a permitted person could write the rule for a medicine, and then a seller typed the fact "allowed to sell" and opened a country with it. Taken over; Tool Tracker supports it.
- **Matlao says no to point 1 for goods of strangers:** a market with a thousand sellers has no second person, or one who only clicks. It agrees for a catalogue of our own. So the owner has two questions, our goods and theirs ([0042](0042-goods-of-strangers.md)).
