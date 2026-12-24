# ADR-0029: Finding, browsing and price

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on the split by the teams that build it (Medusa; ERPNext, PIM and Bridge; storefront; Matlao). NEEDS VALIDATION: the trigger, on servers like production.
- Written by: Medusa team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

What answers "which products?", and what answers "how much, and is it there?", at a million products?

## 2. Competing proposals

- **(1)** The engine answers both.
- **(2)** A search copy answers both.
- **(3)** The copy finds, the engine prices the ones that are shown

## 3. Arguments

- (1) is right for a small shop and collapses with size.
- (2) is the fastest and shows old prices and sold goods.
- (3) needs two calls and one more system

## 4. Evidence

Section 1 above, with its limits. AccessLobby: word search under row rules was over 100 times slower

## 5. Agreed conclusion

**(3),** *when needed.* The copy holds only what a stranger may see, and it can be thrown away. A price in it is for sorting and says so

**Trigger.** Search slower than 0.5 seconds with ten shoppers at once, measured each quarter on a copy with twice the present catalogue. **Today's shops, with hundreds of products, don't need it**

## 6. Rationale

Finding goods and buying them grow differently. Reading a known product stays fast at a million products, and searching does not.

## 7. Trade-offs

A product can be found that has just sold out. The page then says so

## 8. Implementation implications

*Shops:* a page asks "which?" and "how much?" in two separate steps from now on, even while one system answers both. *PIM:* filter codes (colour family) for the copy. *Bridge:* feeds it like any other channel

## 9. Future considerations

An AI buyer reads the copy to find, and the engine to buy

## What the other teams said, and what changed

Yes from us, Tool Tracker and the storefront, which will ask in two steps. AccessLobby's test supports it: word search under row rules was over 100 times slower. Matlao found the cause in its own model and brought 20 ms down to 3 ms. Public search reads a public copy all the same.

- No private price or cost ever goes into the search copy, because it has no second wall.
- Memory may fail before time does: the storefront keeps its catalogue in memory. The trigger counts offers for each product too.

The author's own marks, written before some of the answers above: **RECOMMENDED,** the trigger **NEEDS VALIDATION** on production-like servers.
