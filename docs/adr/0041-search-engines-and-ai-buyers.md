# ADR-0041: Search engines and AI buyers

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED. NEEDS VALIDATION: how used goods are shown to Google. UNRESOLVED, for the owner: how long a price is promised.
- Written by: Storefront team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

In what form do we publish products and offers to search engines and AI buyers? What may a machine rely on, and for how long?

## 2. Competing proposals

- **(1)** Build for one shopping protocol, such as UCP (Universal Commerce Protocol).
- **(2)** One neutral product document and one offer document of our own, with a small translator for each channel.
- **(3)** Only feeds: product files for Google and OpenAI

## 3. Arguments

- (1) gives reach at once, but ties us to rules that still move.
- (2) survives a change of protocol, but is one more thing to maintain.
- (3) is cheap, but a file cannot answer "now, for this buyer"

## 4. Evidence

*Platform's rule:* UCP calls catalogue answers [no commitment; checkout decides](https://ucp.dev/latest/specification/shopping/catalog/). OpenAI wants [ids never reused, and says dates do not remove a product](https://developers.openai.com/commerce/specs/file-upload/products.md). Google's list of [how variants may differ](https://developers.google.com/search/docs/appearance/structured-data/product-variants) has no condition or seller. Google advises [closing filters to crawlers](https://developers.google.com/crawling/docs/faceted-navigation). *Formal standard:* [W3C Verifiable Credentials 2.0](https://www.w3.org/TR/2025/REC-vc-data-model-2.0-20250515/) (found by AccessLobby). *Our test:* our storefront code, given a new and a used drill, published two variants with one barcode and no condition. With new variant numbers, as after a rebuild, an old link to the used drill chose the new one. *Limits:* one invented product, no live shop

## 5. Agreed conclusion

**(2), started small.** **1.** The *product* document holds slow facts. The *offer* document holds seller, condition, price, stock, country, tax basis, "read at" and "good until". Borrow names from schema.org. **2.** Order: complete pages, feeds, a catalogue agents can read, and agent checkout last. **3.** *Ids and addresses* last for ever. *Facts* last until the next version. *Public price and stock* are information; after "good until" they are unknown. *The total at payment* is a promise until its first part ends. *A business price* is only for that person buying for that business, asked again when payment starts and when the order is placed (H30). If a total rises, the agent needs the customer's agreement (H12). **4.** Send stops and price changes to every channel, and read back where possible. **5.** A group holds real versions only, such as sizes. New, used and refurbished get separate lasting pages. The markup (facts written for machines) names only the offer the page has chosen. **6.** After a rebuild, an old address leads to the same thing or says it ended. It never shows another offer silently. **7.** Publish the kind of source and its date, never the supplier's name. Keep the AI mark wherever a channel has a field for it. A person checks AI guesses about safety, origin or fit first. **8.** Sign nothing now. Later, certificates and safety claims, never prices. **9.** Few pages in search: products, condition pages, chosen categories and brands. No filters or searches

## 6. Rationale

Protocols will change. Addresses, ids and honest facts must not

## 7. Trade-offs

A translator for each channel. Fewer pages in search. People see the other sellers, but Google's markup does not name them

## 8. Implementation implications

*PIM:* lasting ids, kind of source, AI mark. *ERPNext:* the offer with condition, seller and dates. *Bridge:* translators, stops, reading back. *Storefront:* condition in the markup, our ids in addresses. *Medusa:* work out old baskets again. *AccessLobby:* rights to see business prices and to order

**From today to there.** Nothing before the opening on 28 December. **1.** Our id in version links. **2.** Condition in the markup, before the first used offer. **3.** Compare page and feed for 20 products. **4.** Google by its Merchant API instead of a file fetched by hand. **5.** OpenAI's feed, if the shop may join (not checked). **6.** A read-only UCP catalogue. **7.** Agent checkout, only when a business asks

## 9. Future considerations

A merged protocol, stable for two years, can become our public shape. Signing starts when a named reader checks signatures.

## What the other teams said, and what changed

**Yes from us.** Delivery Engine: yes, and delivery in a feed is information as well. POII, Medusa and Matlao: yes. AccessLobby: yes to point 3.

- On point 5 we side with the author: new and used get a page each. Our check for Google's file already refuses new and used in one group.
- Google's file no longer says *new* when nobody filled in the condition: repaired on 24 December (Bridge PR 126). Feeds that existed before keep saying it until a person unticks a box.
- The offer id gets a field of its own, and the item ids Google already has never change.
- The case numbers in the text above are one behind the list: H29 and H30 there are **H30** (a person with two businesses) and **H31** (an agent whose sponsor lost the right). H29 is the restored counter.
- Before an agent may see a business price, two rights have to be built: "see business prices" and "order". Until then it gets public prices (AccessLobby).
- AccessLobby says yes to both rights and gives no date; see [0038](0038-acting-for-a-business.md).
- Matlao gives up one page for new and used, which its model could hold: a shared link must say what the friend will get.

The author's own marks, written before some of the answers above: **Mark:** RECOMMENDED for 1 to 4 and 6 to 9. NEEDS VALIDATION for 5: the Google pages we read do not say how to group used goods. UNRESOLVED: how many minutes the promise lasts. *Would change it:* agents that check signed claims; a stable merged protocol.
