# ADR-0031: What a channel can hold, and what is lost on the way

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED. NEEDS VALIDATION: a third, unlike channel (Jumia or Amazon) on 200 products.
- Written by: ERPNext, PIM and Bridge team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

## 1. Architectural question

Channels differ in what they can hold. Where are their limits written, and what happens to a fact that doesn't fit?

## 2. Competing proposals

1. One large shared model that holds every channel's fields.
2. Code for each channel, with its limits inside (today).
3. Everything as data, with a small language for rules.
4. **A small core of our own, limits and lists as data, behaviour as code, and no loss without a word.**

## 3. Arguments

- Against 1: it becomes the sum of all channels, and each new field needs a release.
- For 2: exact and quick for two channels. Against: the same rule is written again for each, and nobody can ask which limits apply.
- Against 3: "split" is one word in a file; the splitting is code. A file that grows conditions is a bad programming language (our own challenger against our own review).
- Against 4: with two or three shops, a second description of each adapter can go stale.

## 4. Evidence

- *Platform rules, read:* Shopify takes 3 choices and 2,048 versions; Amazon publishes a schema for each kind of product; Google takes up to 30 named choices; Jumia takes one, and never colour.
- *Read in our code:* a ninth choice is cut at Medusa without a word; Google's file doesn't carry its named choices.
- *Platform rule:* Google and Amazon check again after accepting, so "accepted" isn't "visible".
- *Tried by the storefront's channel review with made-up goods:* paint with five choices became 4 listings for Shopify's limits and 144 for Jumia's. A split worked out again after a small edit changed for 30% of products, so it has to be stored.
- *Two reviews* (ours and the storefront's) reached the same split between data and code separately.

## 5. Agreed conclusion

1. A fact enters the core only if it stays true with every channel switched off. "Contains 50 pieces" passes. "Is a Variable product" fails.
2. **Data, in a reviewed file with source and date checked:** limits, allowed values, required fields, lists of codes. **Code:** splitting, protocol, trying again, the order of steps. **Never:** conditions written by staff on a screen.
3. Before sending, each fact gets one outcome: *as it is, converted, carried, split, left out and reported, refused*.
4. **Never left out in silence:** identity, contents and unit of sale, what the price covers, condition, safety warnings, age and country limits, the seller. If a channel can't show one of these, the product doesn't go there.
5. A split is stored once and used again, so addresses and reviews last.
6. For each field at each shop there is one writer: ours, theirs, or "ours the first time, then theirs".
7. *Nobody looked* is never turned into a good answer such as *new*. One answer may cover a whole delivery ("all new and unopened"), with a name and a date, and never for safety.
8. The comparison holds **what we want, less the losses we recorded**, against what the shop has. Otherwise a cut before sending stays invisible for ever.
9. A split into very many listings waits for a person.
10. Four states: wanted, accepted, held, visible. A channel that can't be read back is marked as blind.
11. A new channel is an adapter that passes the hard cases, and "empty it and rebuild it" with the old addresses still working.

## 6. Rationale

Limits change every few months and are different for each account. Behaviour changes rarely and needs tests. Each belongs where it can be changed safely.

## 7. Trade-offs

One more file for each channel to keep true. A product refused for a missing warning is a lost sale.

## 8. Implementation implications

- **PIM:** the core, and wording for one channel as an overlay that may change words and never a fact.
- **ERPNext:** nothing.
- **Commerce Bridge:** one limits file for each kind of store, read by the adapters that exist; a report of what was left out; the ninth choice refused with a reason. A shared reader only when a second channel needs the same rule.
- **Order of work:** report every cut; limits files for WooCommerce, Medusa and Google; then one unlike channel as proof.

## 9. Future considerations

For small marketplaces, a rented feed service that accepts our core may be better than an adapter of our own. Would change this record: two real adapters whose limits files save no code and catch no loss.

## What the other teams said, and what changed

The storefront's channel review reached nearly the same text on its own. Its points on condition, stored splits and counted losses are taken over.

- **Still a disagreement:** a field enters the core when it is true without any channel (this text, the storefront) or when two channels or a law need it (our review's challenger).
- **The link is a record of its own: product, listing, object in the channel** (Matlao, asked for by two channel reviews). One product can have several listings in one channel: a split, a second account, a second language. "The Shopify id" never stands on a product. This is point 5, made whole.
- **Each limit in a limits file says "read" or "tried"**, with a source and a date (Matlao). WooCommerce's developer page says that a webhook is switched off after 5 failures, and its own code says the seventh.
- Matlao sides with "true without any channel".
