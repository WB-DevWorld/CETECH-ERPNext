# ADR-0021: "Nobody looked" is a value of its own

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED by the teams that build it (PIM, Bridge, Medusa, storefront).
- Written by: POII team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

What is stored, sent and shown when a value is not known?

## 2. Competing proposals

- A. An empty box, or "no" for a tick. The reader guesses.
- B. Four states: a value, "none" or "no", "doesn't apply", and "nobody looked".
- D. As B, with a fifth: "looked, and the source doesn't say".
- C. Never allow unknown: a product can't be saved before all is known.

## 3. Arguments

- For A: every platform can hold it. Against: "no battery" and "nobody looked for a battery" become the same, and the second can hurt somebody.
- For C: clean data. Against: staff type anything to get past the box, which is worse than an empty one.
- Against B: more to explain to staff, and some channels can't hold it.

## 4. Evidence

- OpenAI's product feed (stable version): a review count of zero means none, leaving it out means unknown, and availability has the word "unknown".
- The PIM stores yes/no as a tick box, so "no" and "not asked" are one row (read in code). The teams met the harm in CETECH-ERPNext issue 157, point P14, and the Bridge now sends true or null.
- Delivery Engine: an unknown danger must mean no air and no abroad.

## 5. Agreed conclusion

D (the PIM team's proposal).

0. Five states: a value; none or no; doesn't apply; looked and the source doesn't say; nobody looked. No row means nobody looked. To a channel the last two are both unknown. Only staff need the difference: one is a job, the other is a question to the supplier.
1. Every contract carries the difference. Leaving a field out is never read as "no".
2. A dangerous value that nobody confirmed stays "nobody looked". Only the channels, countries and ways of delivery that need it are closed. Nobody is pushed to click.
3. Where a channel has a word for unknown, the adapter says it and doesn't leave the field out. An adapter for a channel that can't hold "nobody looked" publishes the safe side and reports the loss.
4. A stop is the opposite case: any responsible person may stop a product at once, with a name and a reason, and it is looked at again within a fixed time. Lifting it needs the source and a second person. On shared goods a business stops only its own offers.
5. A page shows nothing for "nobody looked". It never shows "no".

## 6. Rationale

It is the only choice in which a missing answer can't pass for a safe one.

## 7. Trade-offs

Three answers in each yes/no box. More work in each adapter.

## 8. Implementation implications

First, approving the *facts* must be parted from the *format* of the sealed copy: today one new field makes every approved listing out of date (PIM team). PIM: yes/no boxes become three answers, before the twenty trial products. ERPNext: weight 0 from an old shop counts as missing. Bridge: null is sent, never false. Medusa and shops: read a missing field as unknown.

## 9. Future considerations

Count how many products each channel loses to "nobody looked". That list is the work list for the catalogue staff.

## What the other teams said, and what changed

Yes from us, for the PIM and the Bridge. Delivery Engine, DonLoft, Matlao and Tool Tracker wrote support.

- The first step is taken: the Bridge sends a mark as true or null, never as a false "no" (Bridge pull request 117).
- Before the PIM's sealed copy can carry the five states, approving the facts and the copy's format have to be parted ([0023](0023-ready-for-what-where-and-who-decides.md), point 9). Today one new field makes every approved listing out of date.
- A fact that a rule reads in order to say *yes* needs the same permit and evidence as the rule. See [0023](0023-ready-for-what-where-and-who-decides.md).
