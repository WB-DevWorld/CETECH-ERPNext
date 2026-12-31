# Decision register

Every decision of the owner that shapes the business or the systems, in the order he made them. All dates are of December 2026. Decisions about technique are in the [ADRs](../adr/README.md), about the product pages in the PIM's [DECISIONS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) (D numbers), and are not repeated here unless they change what the business gets.

**Status** is one of: Active, Replaced, Overtaken (never withdrawn, but events went past it), Open. **Built** follows the ladder on [the entry page](README.md). The proof behind a row is one of three: words the owner typed (kept word for word with their date in the private record), one of his requirement documents (19 and 26 December 2026, kept there too), or an answer he gave on a card, which we know from the notes made that day (HISTORICAL). Decisions about shares, taxes, accounts and people are in the private part of the register.

Never renumber. A decision that changes keeps its row, and its status names the row that replaced it.

| No. | Date | Decision | Why | Status | Where it stands |
|---|---|---|---|---|---|
| BD-01 | 15 Dec | Three repositories: suite, PIM, Bridge. The old platform repository is archived | Parallel work without one repository for everything | Active | Done. [ADR-0001](../adr/0001-three-repositories.md), [0003](../adr/0003-keep-two-app-repositories-no-monorepo.md) |
| BD-02 | 15 Dec | Agents build, test and merge by themselves what does not need the owner. Production, money, keys, deleting and business rules are his | Speed, with the dangerous steps kept | Active | Done. [Architecture](../ARCHITECTURE.md) section 12 |
| BD-03 | 16 Dec | One image holds Frappe, ERPNext and both apps; staging before production | What was tried is what runs | Active | Done. [ADR-0004](../adr/0004-suite-image-and-release-manifest.md) |
| BD-04 | 17 Dec | Web orders arrive as drafts, with a draft payment record. A small reserve is kept back from web stock | A person checks first; no overselling | Active; BD-34 adds a switch | Done. [ADR-0010](../adr/0010-payment-records-for-paid-online-orders.md) |
| BD-05 | 18 Dec | Move to the new system with master records only, no old transactions | A clean start | Active | Done for items and suppliers |
| BD-06 | 18 Dec | All businesses are cost centres of one company, split each month | Simplest books | **Replaced** by BD-10 on 20 Dec, except for two businesses |  |
| BD-07 | 18 Dec | Every item needs a cost centre | Profit by shop | Active | Built, D35. A switch |
| BD-08 | 18 Dec | Any company can switch its sales tax on and off. Wholesale prices are kept before tax | Not every company has the same status | Active | Built for a company. For a single cost centre, which the requirements of 19 Dec ask for: not built (G-10) |
| BD-09 | 19 Dec | The sales channel (till, desk, each shop) is a dimension of its own. The cost centre says which shop owns the product | Two questions, two fields | Active | Built |
| BD-10 | 20 Dec | Consolidated Businesses sells; seven businesses and CETECH Ghana are companies that supply it; two stay cost centres | One till, one receipt, exact separate books | Active. Widened for online by BD-24 | [ADR-0011](../adr/0011-shop-company-sells.md). Scripts rehearsed on staging |
| BD-11 | 20 Dec | ERPNext's own till is used unchanged. No custom till | No till found could sell for several companies in one basket | Active | Done |
| BD-12 | 20 Dec | The calendar year is the financial year of every company. The separate companies' books start on 1 January 2027 after a stock count | A clean first day | Active. Asked again on 31 Dec: the date stays | Rehearsed on staging, being planned for the live system (G-02) |
| BD-13 | 20 Dec | Each item has one owning company; the PIM asks for it | Who is paid for the goods | Active | Built, D31 |
| BD-14 | 20 Dec | A prefix of its own for each company's codes | To see the company in the code | **Replaced** the same evening by BD-15 |  |
| BD-15 | 20 Dec | One constant prefix, PIM-, for every company and product | A code only identifies | Active | Built, D32 |
| BD-16 | 21 Dec | Documents between our own companies are exact; only customers' totals are rounded | Both sides must agree | Active | Done |
| BD-17 | 21 Dec | A shop can say no to a product, and so can we. Only we can say yes | One place decides what is for sale | Active | Built, D33 |
| BD-18 | 21 Dec | The pricing engine is a module of the PIM, named ItemProduct Pricing. Markup is added on cost | Can be moved later; survives upgrades | Active | Built, D34. Enforcing is a switch that is off |
| BD-19 | 22 Dec | All website products come into ERPNext, also drafts and look-alikes, as switched-off items | Nothing lost | Active | Done for the items; most have no PIM product yet (G-04) |
| BD-20 | 22 Dec | The three repositories are public, on purpose | Free checks, and other teams can read | Active | Done. [ADR-0008](../adr/0008-public-and-safe.md) |
| BD-21 | 22 Dec | The companies sell and ship to every country, through several shops and platforms | Growth | Active | Markets, currencies and words for a place are built. No country is hard-coded |
| BD-22 | 22 Dec | One product, many texts: by country, city, language and shop. Not translations only | People search where they live | Active | Built, D37, D74 |
| BD-23 | 23 Dec | Each shop shows its own choice of pictures; one shared picture store for all | No copies | Active | Built, D42. The store waits for the owner's bucket |
| BD-24 | 24 Dec | A product may have several sellers. The shop, the listing and the currency decide who sells | CETECH Ghana also sells directly; dollars beside cedis | Active | [ADR-0014](../adr/0014-several-sellers-of-one-product.md). Built for Medusa, off |
| BD-25 | 24 Dec | A basket with goods of two companies is paid once; the paid company owes the other its part | One checkout | Active | Built for Medusa, off |
| BD-26 | 24 Dec | Our systems must take in every kind of product of Google's list, for shops everywhere | Many businesses will use them | Active | Built, D52: 153 ready-made kinds |
| BD-27 | 24 Dec | The most specific Google category that is true. A broader one needs a reason and a manager | Better data; never a wrong exact one | Active | Built, D58 |
| BD-28 | 25 Dec | Selling price = landed cost + markup + tax, each a setting, with a history. Missing costs are flagged, never invented | One rule for all goods of CETECH Ghana | Active | Built, D71. Waits for complete costs (G-06) |
| BD-29 | 26 Dec | The whole product cycle, from a customer's request to the hand-over, simple for staff | The foundation for selling at all | Active | Built and walked on the practice system: [Product cycle](../status/PRODUCT_CYCLE.md) |
| BD-30 | 26 Dec | Each company has its own unique SKU for a product, also when the item code is the same, and also on one storefront. Said first on 18 Dec, again on 31 Dec | To know whose sale it is | Active | **Built differently** (G-01). D73 |
| BD-31 | 26 Dec | Codes are given by the system during the first two stages, never edited | No typing errors | Active | Built, D73 |
| BD-32 | 26 Dec | Stage 3 is done for each shop, market, place and language, with search phrases and delivery | A page must fit where it is shown | Active | Built, D74, D76 |
| BD-33 | 26 Dec | AI refines pictures and words. A person approves. The photo is kept | Speed without untrue pages | Active | Built, D72, D78. Never tried with a real service (G-07) |
| BD-34 | 26 Dec | A paid web order may submit itself: build the switch, keep it off | The owner decides when | Active | Built, D79, off |
| BD-35 | 26 Dec | One guided path for staff: one main button, a clear way back, a way to the list. A person of sixteen must manage | Staff had to guess on staging | Active | Built, D81. Unaided trial by staff **not run** (G-05) |
| BD-36 | 26 Dec | Settings are inherited: company first; storefront, location, market and country change only what differs | Never copy a whole set | Active | Built |
| BD-37 | 26 Dec | Ordering and paying are open day and night, all year | Closed days are about preparing | Active | Done; a test holds it |
| BD-38 | 26 Dec | For a connected shop ERPNext's administrators have the final say | One source | Active | Built. The shops do not read it yet |
| BD-39 | 26 Dec | No shop waits for another. Each opens when it is truly ready | Speed | Active | In use |
| BD-40 | 26 Dec | Anyone who sells or packs may press Ready to Collect; storekeepers may read customers' addresses | The work must not wait | Active | Built |
| BD-41 | 26 Dec | At the WooCommerce shops customers pay with Paystack or Mobile Money checked by hand. No cash on delivery | Fewer lost payments | Active | Built, with the Delivery Engine |
| BD-42 | 26 Dec | What another team tells us directly is private until they say otherwise | A mistake that day | Active | [Lesson L-94](../knowledge/LESSONS_LEARNED.md) |
| BD-43 | 27 Dec | CETECH Ghana and FLAIROC both sell through their own WooCommerce shops, before the Medusa shops | Those shops exist | Active | CETECH Ghana's shop first; FLAIROC's is being prepared |
| BD-44 | 28 Dec | The shop's products go on sale in weekly groups by a ranking; the rest stays visible and sold out. Nothing is deleted | Start with what sells | Active | [In use](../../sites/shop_weekly_batches/README.md) |
| BD-45 | 28 Dec | Product details on WooCommerce by Secure Custom Fields, fed by the PIM | Customers must understand the product | Active | Built; on staging |
| BD-46 | 31 Dec | Approved products go to a shop by themselves and arrive as Pending Review, switched on for each shop | No forgotten products | Active | Built. On at staging first |
| BD-47 | 31 Dec | PIM SKUs take the place of the present SKUs on the live shop | One system of codes | Active, **waits** for G-01 and G-04 | Not started |
| BD-48 | 31 Dec | One living record of business, technique and decisions; every session reads it first | The project was recovered too often | Active | These pages |
| BD-49 | 31 Dec | During the audit the planned launch steps and repairs go on, tested on staging. New features wait | Sell first, then widen | Active | In force until the owner lifts it |

### Older decisions, found later

From a handover paper that the owner uploaded on 17 December 2026; the conversations themselves were not read (HISTORICAL).

| No. | Date | Decision | Why | Status | Where it stands |
|---|---|---|---|---|---|
| BD-50 | 14 Dec | Medusa carries the online selling of Matlao, and later of other shops. ERPNext and the PIM hold the master data; Medusa is never a second place where products, prices or stock are typed in | All of Medusa's functions, kept up by its own makers | Active. Matlao straight onto ERPNext was turned down the same day | Built; [Architecture](../ARCHITECTURE.md) section 4 |
| BD-51 | 14 Dec | One Medusa holds the goods of several companies, each with its own stock location; a basket becomes one order for each company | One marketplace | Active; BD-25 adds one payment | Built |
| BD-52 | 14 Dec | Each company gets a WooCommerce shop of its own | Their goods stay apart | **Open** for Consolidated Businesses: no such shop was named since. The requirements of 19 Dec let any shop sell goods of several companies | CETECH Ghana and FLAIROC have one |
| BD-53 | 20 Nov | No payment records in ERPNext for web orders | Kept simple | **Replaced** by BD-04 on 17 Dec |  |

## Chosen by us, not by the owner

He may change these with a word. They are easily taken for his decisions, so they are named: how company SKUs, words for a shop, delivery set-ups, unit pictures and handing over work in detail (D73, D74, D76, D77, D79, D80); the shape of several sellers in Medusa (ADR-0014, points 4 and 5); everything in ADR 0016 to 0044, which are proposals.

## Open, and his to decide

| Question | Since |
|---|---|
| Who approves a price below the lowest price, and a purchase, and from what amount | 21 and 26 Dec |
| What happens to pieces that customers bring back broken, and who decides | 27 Dec |
| Whether a new product is held until delivery is set up for each destination | 26 Dec |
| What label and delivery later groups of products get at the shop | 31 Dec |
| An AI service with a key and a monthly limit | 24 Dec |
| A second person who can approve and hold the keys | 23 Dec |
| Whether Consolidated Businesses still gets a WooCommerce shop of its own (BD-52) | 14 Dec |
