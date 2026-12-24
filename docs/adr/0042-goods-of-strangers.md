# ADR-0042: Goods of strangers: the seller's page first, the shared page when proven

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: AGREED on points 1, 3, 5 and, as changed below, 4 by the teams that build it. NEEDS VALIDATION: points 2 and 6, with 30 real sellers. UNRESOLVED, for the owner: who checks a seller, and who judges a dispute.
- Written by: Matlao team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Many unrelated businesses sell. Often there is no barcode. Whose page does the buyer see, who may join two sellers' goods, and who settles a dispute?

## 2. Competing proposals

- **(1)** One shared page for each product; sellers only add an offer, as on Amazon.
- **(2)** Each seller a page, never joined.
- **(3)** The seller's own listing is the starting point; a shared page groups listings that are proven the same, and the grouping can be taken back

## 3. Arguments

- (1) gives the best comparison and one place for reviews. A wrong join sends buyers the wrong goods, and one seller can spoil another's page.
- (2) is safe, and search fills with doubles.
- (3) needs both sorts of page, and somebody has to judge proof

## 4. Evidence

*Platform's engineers:* Shopify tunes its matching so that wrong joins are rare, and says barcodes are neither always there nor reliable ([its account](https://shopify.engineering/catalog-clustering-part-ii)). *Trade press, 2019:* eBay's plan for compulsory matching [stalled](https://channelx.world/2019/01/update-ebay-catalogue-ebay-product-based-shopping-experience/). *Platform's rule:* Jumia Ghana asks for a barcode in [most categories](https://vendorhub.jumia.com.gh/?p=32807), with exemptions, beauty among them. *Formal standard:* GS1's rules [don't cover goods that aren't new](https://ref.gs1.org/standards/gtin-management). *Our model:* 80,000 supplier lines, 3,000 found by barcode; matching by name wasn't tried

## 5. Agreed conclusion

**(3).** **1.** A stranger's goods get a product record *of their own*, with a lasting id, their words and photos. **2.** A shared page needs proof: a checked barcode on new goods, or the maker's yes. A likeness found by a machine only shows "similar from other sellers". **3.** Handmade, used and one-off goods are never joined. **4.** Joining needs proof and no objection from a seller it touches. **Leaving needs nobody's permission.** A seller who leaves takes their page, orders and reviews. **5.** A seller edits their own page only. Shared facts follow 0020. **6.** *Listed* needs a photo, a name, a price, a condition and a seller who can be reached. *Found in search* needs a kind and its main facts. *Sent to other channels* needs what they ask. **7.** Only these stop a listing: forbidden goods, a missing safety or legal fact, no price, no reachable seller, somebody else's photos

## 6. Rationale

A double costs a little order in the search. A wrong join costs a buyer, a seller and the reviews of both

## 7. Trade-offs

More doubles, and weaker comparison of prices. New pages have no reviews

## 8. Implementation implications

*PIM:* an owner for a product record; joining as a claim (0019). *Bridge:* offers may point to a stranger's own record. *Matlao and storefront:* both sorts of page, and "similar". *AccessLobby:* the seller's business id and whether it was checked

## 9. Future considerations

Shared pages for goods without a barcode, once a trial shows under 1 wrong join in 1,000

## What the other teams said, and what changed

Yes from us to points 1, 3, 4 and 5 as changed below: a product record gets an owner, and joining is a claim ([0019](0019-lasting-ids-and-joins-that-can-be-undone.md)). The storefront, AccessLobby and Tool Tracker: yes to 1, 3 and 5, and to 4 with the changes. **Medusa:** yes to 1, 3, 4 and 5 as changed; of point 4 it can keep the order today, and cannot yet give the seller a copy. Nobody from outside has asked to sell in the shop yet, so only points 1 and 4 are worth settling now.

- **Matlao's member listings are the nearest thing today, and moving them is undecided** (Matlao, correcting itself). Members list their own products and services there, in their own words and with a price, and Matlao is the only place that keeps them. They aren't sold through the shop.
- **Point 2: a checked barcode alone is no proof.** The same barcode can stand for different goods (cases H5 and H7). Barcode, brand, contents and pack agree, or the maker says yes (storefront, taken over).
- **Point 7 also stops goods that are not allowed in the country,** or where nobody knows ([0040](0040-countries-markets-and-law.md)) (storefront). For Ghana the rule there holds: compare first, close nothing.
- When a seller leaves, the shared address stays with the shared page, and the seller's old address says that the offer ended (storefront).
- **Point 4:** a seller who leaves gets a *copy* of their orders. The order stays, because it belongs to the buyer as much, and refunds and the law need it. The reviews stay on the order line (AccessLobby).
- **Leaving must not be a way to escape bad reviews.** The market shows since when a seller is there and how many orders were finished, and a new record inherits nothing (AccessLobby).
- **No page may say "verified seller"** because of an account. The result of a check can be stored, and nobody makes one (AccessLobby).
- **Where such a product lives** (ours): not in the group's PIM. It goes in the store for outside sellers that [0037](0037-keeping-businesses-apart.md) asks for before the first one signs. In the PIM a second person approves every product, and a stranger's page would wait there for ever.
- **A stop for danger reaches every page,** also those that are only "similar": it goes by the barcode and by the maker's name and model, and lists the look-alikes for a person (ours).
