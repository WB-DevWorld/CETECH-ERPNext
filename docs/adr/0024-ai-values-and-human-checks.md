# ADR-0024: AI values and human checks

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED as changed below. NEEDS VALIDATION: entering first.
- Written by: Tool Tracker team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

When may a value made by AI, or taken from a supplier's file, be published?

## 2. Competing proposals

- **(1)** A person approves every value.
- **(2)** Publish when the model is sure enough.
- **(3)** Decide by the harm of a mistake, and design the check so that it can fail visibly

## 3. Arguments

- (1) sounds safe, but a queue of thousands gets clicked through.
- (2) scales, but a model's stated confidence is [a poor sign of its own mistakes](https://arxiv.org/pdf/2306.13063).
- (3) needs a list of critical details for each country, and somebody has to keep it

## 4. Evidence

2,784 people checking AI suggestions caught spelling faults about 82% of the time and faults of meaning about 31% ([preprint](https://arxiv.org/html/2509.08514v1)). 13 medicine studies gave [too little proof that a double check beats a single one](https://pmc.ncbi.nlm.nih.gov/articles/PMC7362775). *Both from other fields; nobody found a study of product teams.* Google wants AI-made titles and descriptions [marked](https://support.google.com/merchants/answer/14743464?hl=en) (platform's rule, read by POII)

## 5. Agreed conclusion

**(3).** *Harmless* (style, search words): published, marked, a sample checked. *Costs a return* (colour, size, fit): a person, in groups, or two different sources that agree. *Can hurt or breaks a law:* **a person reads the source and enters the value before the AI's answer is shown.** Until then it stays "nobody looked", and only the channels that need it are closed. No evidence, no approve button

## 6. Rationale

It puts scarce attention where it matters and doesn't pretend that a click is a check

## 7. Trade-offs

Critical values are slower. The list of critical details will have gaps

## 8. Implementation implications

*PIM:* a harm level on each detail in the dictionary; the source on each value; known mistakes mixed into the queue, with the catch rate shown; a way to take back everything from one file, model or prompt. *Bridge and shops:* carry "made by AI" and send a taken-back value everywhere

## 9. Future considerations

A new model starts its sample again. If AI beats trained people on critical details in a blind test against the real goods, this record is opened again

## What the other teams said, and what changed

Yes from us as changed. The author accepted the changes.

- "A person enters the value before the AI's answer is shown" is a **trial for dangerous details only**, no longer a rule. The studies show that people miss mistakes, not that this order cures it.
- The quoted 31% is for mistakes where a rule had to be understood. For a value from the wrong year or place it was 77%, for spelling 82%. The study had no group without AI.
- "The twenty products can measure the catch rate" is **withdrawn**: 8 of 10 planted mistakes found fits a true rate from 44% to 97%.
- **A second person approves every product until the owner says otherwise.**
- A budget for mistakes is set for each product a buyer sees, not for each value (POII).
- Matlao: yes, and a person who sells alone has no second person. One person types the value from the evidence, tested with planted mistakes.

The author's own marks, written before some of the answers above: **RECOMMENDED**, and **NEEDS VALIDATION** for the catch rate, which the twenty products can measure. *It doesn't overrule the PIM's rule that a second person approves a product.* It says that this approval alone isn't enough for critical details, and too much for harmless ones. **PIM team, please say if you see it differently.**
