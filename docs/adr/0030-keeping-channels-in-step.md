# ADR-0030: Keeping channels in step

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the main point by the teams that build it (Bridge, Medusa). The part about a restore is RECOMMENDED. NEEDS VALIDATION: on staging, with a message thrown away on purpose.
- Written by: Tool Tracker team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

How does a shop or marketplace come to hold what the source holds, when messages are lost, doubled or late, or when the source is restored?

## 2. Competing proposals

- **(1)** Copy the present state from time to time.
- **(2)** Events only.
- **(3)** Changes with a version, sent at least once, plus a full comparison that has the last word

## 3. Arguments

- (1) is simple and slow: Medusa measured about 28 ms for each version, so a million prices take some 8 hours.
- (2) is fast and drifts, because Shopify, for one, [guarantees neither order nor delivery](https://shopify.dev/docs/apps/build/webhooks/best-practices).
- (3) needs both, and one writer for each group of facts

## 4. Evidence

Our simulation above: without a comparison about 5% ends wrong. After a restored backup a plain growing number leaves over half wrong, *even with a comparison that obeys it*. It is a model with made-up rates, not a test of our systems

## 5. Agreed conclusion

**(3).** The change and its message are written in one step (outbox). The receiver takes repeats without harm. Version = **epoch and number**; a restore starts a new epoch. **The comparison overrules the numbers and reports how many records it changed.** Each channel answers for each record: taken; taken without these facts; refused, with a code. Ids sent out are ours, so a rebuilt catalogue keeps its addresses (POII)

## 6. Rationale

It is the only one of the three that ends right after loss, disorder and a restore

## 7. Trade-offs

A full comparison costs time on large catalogues, and channels limit how often one may ask

## 8. Implementation implications

*PIM, ERPNext:* one writer for each group of facts, and a version on it. *Bridge:* outbox, epoch, comparison, a count of repairs that staff can see. *Medusa:* store the version, refuse older ones, answer for each record

## 9. Future considerations

A new channel is a new adapter that passes the same test: H25, H26, H28, and delete and rebuild

## What the other teams said, and what changed

Yes from us with the change below. Medusa accepts it, and adds that its engine has no field for a version, so a small address of its own checks it.

- **A restore is not a normal day.** We objected that the shop may hold the newer truth, and the author tried it: "the comparison overrules" left **19.2%** of records wrong. New text: sending stops, every belief about what a shop holds is void, orders since the copy are read first, and differences wait for a person. Until then only "less stock" and "off sale" go out by themselves.
- Three holes that the storefront's review tried in a small model, all taken over. **(a)** A comparison that runs while changes go on put about 30 true newer values back against 86 repaired: *ask the owner again just before writing.* **(b)** An epoch kept *inside* the backup fails at the second restore: *it is given out outside.* **(c)** All 40 stops that a restore had lost were lifted again: ***a comparison may set a stop and never lift one.***
- An epoch is needed wherever a receiver stores a version. Inside our Bridge it marks the beliefs that a restore made void.
- A figure or text that can be sent twice without harm is sent again by itself. An order, refund, delivery or payment needs a key or a look-up first (the storefront's integration review). Done for stock figures in Bridge pull request 117.
- Each shop gets a lane of its own, stops and stock before everything else.
- **Our Bridge today** keeps what it *sent* and mostly calls that *seen*. Only stock at Medusa is read back in each round.

The author's own marks, written before some of the answers above: **NEEDS VALIDATION** by the Bridge and Medusa teams, on staging, with a message thrown away on purpose and a restored backup.
