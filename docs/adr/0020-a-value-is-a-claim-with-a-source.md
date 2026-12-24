# ADR-0020: A product value is a claim with a source

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the main point by the teams that build it. NEEDS VALIDATION: whether the twenty trial products ever use the source.
- Written by: POII team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Must the system know where each product value came from, and at what cost?

## 2. Competing proposals

- A. Store the value only. Look the origin up in logs when it matters.
- B. One pointer on each value to the batch it came from (an import, a photo reading, a person's session), and a state. A second claim is kept when an independent source disagrees **or agrees**, and when an accepted value is replaced.
- C. Every claim ever made is a row of its own, and the shown value is worked out from them.
- D. One JSON document for each product with every claim inside, and a small table that says which file touched which product.

## 3. Arguments

- For A: simplest. Today's PIM does this. Accepted AI proposals already keep their evidence.
- Against A: a wrong supplier file can't be found again, so it can't be taken back.
- For C: a complete history. Against C: much larger, and most of it is never read.
- Against B and C: if people must name a source they pick the first in the list, and a false source is believed.
- The source of a shared fact can tell a rival who the supplier is.

## 4. Evidence

- W3C PROV-DM (Recommendation, 2013) has the terms: entity, activity, agent, derivation, invalidation.
- Google Merchant Center: AI-made titles and descriptions must be sent as such, value by value.
- In one study (2,784 people, preprint) people who checked AI suggestions found about 82% of spelling faults, 77% of values from the wrong place, and 31% where a rule had to be understood. So a check by a person is no safeguard by itself.
- Measured on 24 Dec 2026, 4 million made-up values in MariaDB 10.11: A 532 MB, B 675 MB, C 1,906 MB. Reading one product took the same time in all three. Finding 5,000 values of one file took 13 ms in B; A can't answer it. 
- Measured, the data-model review's own test at a tenth of its size (100,000 products, 30 facts, 3 sources, 5% in conflict): taking back a file of 20,000 values took 0.34 s with a row for each claim and 0.55 s with one document for each product. Both ended with the same values. 555 MB against 339 MB.
- Measured by the PIM team on a test site with Frappe, one user, 40 values: opening a product 3.3 ms without and 3.4 ms with a source and a state, saving 65.8 and 66.3 ms.
- Not measured: several people writing at once.

## 5. Agreed conclusion

The rules below are fixed, the way of storing is not. **Start with B,** because it is two columns on today's table. C and D stay possible behind the PIM's public functions.

1. Each value points to its batch. The way in writes the pointer. Nobody types it.
2. The batch holds: kind of source, the fingerprint of the file as it was received, who or what brought it, when, and for AI the model and instructions used.
3. For a value read from a paper: also the place in the paper. This is what finds 40 wrong values among 5,000.
4. Two times, never in one field: when it is true, and when we knew it.
5. A taken-back batch falls back to another accepted source, also one that only agreed, or to "nobody looked". The refused value is remembered, so that the next import can't bring it back.
6. Each sealed copy keeps the batches its values came from. Without this, nobody can say which shops and orders got the wrong value. Saying "this file is wrong" stops its dangerous values at once; what replaces them is decided afterwards.
7. The source is private to the business that contributed it. Others see its kind and age.
8. What can be measured: a measurement wins, and two values within a tolerance are the same value. What must be declared (ingredients, dangers, allergens): the maker wins. A source ranks by what was checked about it, never by what it calls itself: an unchecked "maker" counts as a supplier. Where two sources disagree on something dangerous, both claims stay and an urgent question opens. A business that disputes a shared fact closes *its own* offers, and the others are warned. Whoever runs the market can stop it for all, by name. *What happens when nobody answers is UNRESOLVED and the owner's.*
9. The human check, not the pointer, is limited to dangerous values. It needs evidence that the person can see. Entering the value before seeing the AI's is a trial and not a rule.
10. The paper may be deleted on its own date. The claim keeps the fingerprint and the words or number used, without personal data.

## 6. Rationale

Over 10 to 20 years, suppliers, laws and AI will all be wrong at some time. Finding and undoing is cheaper than never being wrong.

## 7. Trade-offs

About a quarter more space for the value table. Imports must run as named batches. Undoing needs its own test.

## 8. Implementation implications

PIM: a pointer and a state on the value row, a batch record, "take this batch back", the batches inside each sealed copy. ERPNext: the same batch for supplier price files. Bridge: sends the AI mark by value; never sends the source itself. Channels: nothing changes unless they ask for the AI mark.

## 9. Future considerations

NEEDS VALIDATION: whether the twenty trial products ever use the source to correct something. If never, keep it only for values that can cause a return, hurt somebody or break a law. Also to be validated with our own staff: whether entering first finds more mistakes. A study with 199 people found that being made to think first lowers blind trust in AI, and that people liked those designs least.

## What the other teams said, and what changed

Yes from us, the storefront, DonLoft, Delivery Engine, Matlao and Tool Tracker. Medusa has no objection.

- **A second claim is also kept when an independent source agrees** (ours, supported by Tool Tracker). It is in the text above now.
- *Measured by us on 24 December 2026, the point left open above:* in Frappe, a product with 40 values opens in 3.3 ms without and 3.4 ms with a source and a state on each value, and saves in 65.8 and 66.3 ms (middle values, one user, a test site).
- A dispute over a shared fact closes the offers of the business that raised it, and warns the others. Nobody can close a rival's sales by contradicting it.
- *Tried by the Matlao team* in PostgreSQL with 1,000,000 products and 27.8 million claims, on one machine: a warm page took under 0.1 ms in all three ways of storing. **So the speed of a page must not decide the question.** Taking back one AI run over 5,000 products took 0.7 s with rows and 4.1 s with everything in one document.
- **"Who said it" is a lasting id and never a name** (Matlao). The name stands in one place where it can be erased. As long as anybody can look up whose id it is, it is still personal data, so an erasure is finished only when that link is gone too, also in the backups ([0039](0039-a-restore-is-an-event.md)) (AccessLobby). A lawyer has to say what accounts and tax may keep.
