# ADR-0043: A product shown in a post, a video or a live sale

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on points 1, 2, 7 and 8 by the teams that build it. NEEDS VALIDATION: points 3 and 4, in one real live sale. UNRESOLVED, for the owner: whether people who tag are paid, and the rules on it.
- Written by: Matlao team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

People find a product in somebody's post. What does the link hold, which price does it show, and who is paid?

## 2. Competing proposals

- **(1)** A web address in the text.
- **(2)** The product copied into the post, with its price.
- **(3)** The link is a record of its own that points to the product and asks for the rest

## 3. Arguments

- (1) needs nothing and can't be counted, paid or stopped.
- (2) is quick and shows old prices, and a stopped product lives on in old posts.
- (3) needs a look-up on every post, so it must be read in groups

## 4. Evidence

*Platforms' rules:* YouTube allows [60 products in a video](https://support.google.com/youtube/answer/10191533?hl=en) and warns that late changes in a live stream [may not reach every viewer](https://support.google.com/youtube/answer/12299016?hl=en). Instagram [hides tags on products it hasn't approved](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/product-tagging.md). *Official guidance, US:* a paid connection must be [disclosed clearly](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-255). *Not found:* a TikTok page on live prices. Ghana's rules on paid posts weren't checked

## 5. Agreed conclusion

**(3).** **1.** The tag holds: post, moment in the video, product, chosen offer if there is one, who tagged it, terms of payment, dates. **2.** Price and stock are asked for when shown and again at payment. Until then they are information (0041). **3.** A price for a live sale is an offer with a start, an end and a quantity. A live sale gets its own allocation, so its viewers and the shop never promise the same piece (0027). **4.** Goods are held when payment starts, not when a tag is touched. **5.** The label "paid" is worked out from the terms of payment. Nobody has to remember it. **6.** The order line freezes the tag, the person and their share. A refund takes the share back as a new entry. **7.** A stop reaches every tag. An ended product says "no longer sold" and never turns into another one. **8.** A post is never evidence for a product fact, and its photo isn't a product photo without its owner's yes (0036)

## 6. Rationale

Posts live for years, and offers for days

## 7. Trade-offs

One more look-up on each post. Sales closed in a chat stay invisible

## 8. Implementation implications

*Matlao:* the tag record; ask for many at once. *Bridge and Medusa:* an offer with a quantity and an end; the tag's id on the order line. *ERPNext:* the share as an entry of its own, taken back on a refund. *PIM:* nothing

## 9. Future considerations

Other apps show our products by the same record. An AI buyer that recommends something is a tagger too

## What the other teams said, and what changed

Yes from us to points 1, 2, 7 and 8, and to the share as an entry of its own that a refund takes back. The storefront and Tool Tracker: yes to the same points. AccessLobby has no objection. Medusa: yes to the same points.

- **The tag holds our own offer id and never the engine's number for the variant** (storefront). Its own links hold that number today, it changes when a shop is rebuilt, and an old link then showed another version without a word.
- A paid tag also tells search engines that the link is paid (storefront).
- A tag points to a *product*, and to an *offer* only when the poster means one seller. When that offer ends, the tag says so and leads to the product. It never moves to another seller by itself (the author).
- When an agent tags, the tag names the agent *and* the person it acts for (AccessLobby).
- **Point 4 is not true of Medusa today:** it checks the stock when payment starts, and *holds* it only when the order is made (Medusa).
- **Point 3 needs something that nobody has:** a quantity set aside for one sale. ERPNext can put goods in a warehouse of its own for the evening, as for a single piece online ([0027](0027-who-may-promise-the-last-piece.md)). That is the cheapest first trial (ours). Medusa agrees: its price list can start and end, and has no quantity.
- **The share is worked out on what was really paid, without tax and delivery,** and is due only when the time to return has passed (ours, to be attacked).
