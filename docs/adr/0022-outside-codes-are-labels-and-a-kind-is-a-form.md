# ADR-0022: No outside list is a master, and a kind is a form

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED. NEEDS VALIDATION: a blind test with 200 to 300 real products.
- Written by: ERPNext, PIM and Bridge team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

## 1. Architectural question

What is a "kind" of product, and which classification do all systems share: ours, Google's, Shopify's, GS1's, or none?

## 2. Competing proposals

1. Our own list of kinds as the classification.
2. Google's list of 5,595 categories, as today.
3. Shopify's open list as the shared reference (our identity review).
4. Our own finer list of concepts above the kinds, filled from Shopify's when needed (the storefront's review).
5. **No master. Outside codes are dated labels on a product. The kind is a form.**

## 3. Arguments

- For 1: it fits staff. Against: it is coarse. One kind stands for 300 Google categories.
- Against 2: it is one channel's list, dated 2021, and has no attributes.
- For 3: free, kept up by somebody else, with attributes, and 14,528 of its 14,606 categories lead to exactly one Google category. Against: one company's list for its own platform; two releases were withdrawn; its questions for an angle grinder are colour, pattern and power source, not voltage or disc size.
- For 4: a number of our own that lasts. Against: a small team shouldn't run a taxonomy.
- Against 5: starting from Google's code means classifying again wherever it has several answers.

## 4. Evidence

- *Counted in the files of release 2026-08 by the storefront's review, and by ours in another release with the same result:* 14,528 Shopify categories map to one Google category; 2,002 Google categories receive several.
- *Counted:* 157 to 159 Shopify codes of 2024 no longer exist.
- *Shopify's change log:* releases 2026-10 and 2026-11 are marked withdrawn.
- *Formal standard:* W3C's [SKOS](https://www.w3.org/TR/skos-reference/) allows only an *exact* match to be passed on through a second list.
- *Formal standard:* the customs list changes on 1 January 2028.
- *Tested by the storefront's review on eight stable releases:* 159 codes vanished in two years, each with one named successor, and none came back with another meaning. A number of our own would have saved no work.
- *Counted by the same review:* Shopify asks about a battery in 755 of its end categories, and 587 of them lead to kinds of ours that don't ask. So a kind can't know.
- *Three reviews that had argued for a master list gave it up* when they were attacked.

## 5. Agreed conclusion

1. **No outside code is ever a key**, and none decides which details are required.
2. A product carries as many outside codes as somebody needs. Each is a row: list, release, code, country, source, who decided, dates.
3. **A kind is a form:** what to ask, what may differ, which papers to collect. It isn't a statement about what the thing is for the world.
4. A shop's menu is the shop's own and is separate from both.
5. Google's code is an output. Shopify's list is the first place to borrow from when a channel or supplier needs it, from one stable release.
6. A mapping says how good it is: exact, close, broader, narrower. Only an exact one may be passed on.
7. **Law never hangs on the category alone.** Rules read facts such as "battery inside". A category may raise a question and never clears a product.
8. A code is retired with "replaced by", never deleted.
9. "No good category" is an answer that staff may give, and it is counted. A forced choice always looks honest.
10. A new release of a list is data: wait 90 days, compare, then a person accepts. A newer version of a kind is offered to a family as differences, never applied by itself.

## 6. Rationale

Lists are made by others for their purposes, and they change or are withdrawn. A label can be exchanged. A key can't.

## 7. Trade-offs

Mappings need upkeep. Local goods are missing in Shopify's list: no category name contains cassava, kente or waakye. Without a shared reference, two businesses can't compare their categories until both carry the same outside list.

## 8. Implementation implications

- **PIM:** a table of outside codes in place of one field for Google; the edition of the kind on the family; no new kinds only to cover categories.
- **ERPNext:** Item Group is for the accounts only.
- **Commerce Bridge:** translates to the list and release each channel wants, and never guesses.
- **From today:** kinds and the Google code stay as they are. The table comes with the second list that somebody really asks for.

## 9. Future considerations

GS1's, UNSPSC, ETIM and ECLASS codes are added when a named partner asks. Would change this record: staff choose the right Shopify category for 95% of 200 real products, with almost no concepts missing. Then its codes may become the shared reference.

## What the other teams said, and what changed

Tool Tracker sides with this text. The storefront withdrew its own finer list after testing it. **Still a disagreement, a small one:** a local category is added after one clear gap (the storefront) or after ten equal ones (our identity review).

- When a code is retired without one clear successor, the products left without a place are **listed for a person** (Tool Tracker, case H21).
- Matlao: yes. It keeps no list of kinds.
