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
| BD-28 | 25 Dec | Selling price = landed cost + markup + tax, each a setting, with a history. Missing costs are flagged, never invented | One rule for all goods of CETECH Ghana | Active | Built, D71. Waits for complete costs (G-06). The shops: BD-72 |
| BD-29 | 26 Dec | The whole product cycle, from a customer's request to the hand-over, simple for staff | The foundation for selling at all | Active | Built and walked on the practice system: [Product cycle](../status/PRODUCT_CYCLE.md) |
| BD-30 | 26 Dec | Each company has its own unique SKU for a product, also when the item code is the same, and also on one storefront. Said first on 18 Dec, again on 31 Dec | To know whose sale it is | Active | Built for both kinds of shop, switches off, not on staging yet (G-01). D73 |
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

### Found in the second pass of the audit, 31 December

BD-55, BD-56 and the part of BD-60 about the new CETECH web shop we know from what other teams wrote down in public, not from the owner's words to us (HISTORICAL).

| No. | Date | Decision | Why | Status | Where it stands |
|---|---|---|---|---|---|
| BD-54 | 24 Dec | On the new CETECH web shop CETECH Ghana sells directly, in cedis, to customers in Ghana; Intl Buyers Company sells there in US dollars | One shop for home and abroad | Active | Built in the Bridge, off (ADR-0014). Intl Buyers Company is not set up (G-13) |
| BD-55 | 25 Dec | On Matlao the customer's country sets the currency shown. The own products of Intl Buyers Company can be bought by everybody: in Ghana in cedis at the day's rate, abroad in dollars | Everyone can buy; each pays in a way that works there | Active, for Matlao only. Makes the owner's words to us of the day before more exact ("anyone anywhere can buy from the two companies") | Recorded by the [Medusa team](https://github.com/WB-DevWorld/CETECH_Medusa/blob/main/docs/handover/SELLERS-AND-CURRENCIES.md). Payment abroad is open |
| BD-56 | 27 Dec | The new CETECH web shop opens in January 2028, together with its team's platform. It was planned for December 2026 | The WooCommerce shops sell first (BD-43) | Active | Recorded by the [storefront team](https://github.com/WB-DevWorld/Complicated-Storefront/blob/main/docs/plan/ROADMAP.md). Nothing of ours that only this shop needs is urgent |
| BD-57 | 23 Dec | One place decides delivery prices and promises for every shop. The Bridge never prices a delivery | No shop with rules of its own | Active | [ADR-0012](../adr/0012-delivery-hq-connected-mode.md). A preview only; nothing is sent |
| BD-58 | 20 Dec | All ways to deliver are wanted: own warehouses, own riders, couriers, logistics firms, straight from the supplier, from a shop, collection, between warehouses, between companies, abroad | The companies differ | Active | Seven of the ten work today, couriers by hand; a logistics firm, the supplier and abroad do not (G-18) |
| BD-59 | 27 Dec | A project of its own analyses products and sales, at the till and online kept apart. Other projects may give it data and use its results | To know what to stock and promote | Active | Not ours to build. Nothing is connected; nobody has asked us for data yet |
| BD-60 | 23, 24 and 28 Dec | Customers may return goods within 7 days at CETECH Ghana's WooCommerce shop, and within 14 days at Matlao and at the new CETECH web shop. At Matlao returned goods are checked within 5 working days and the money goes back within 2 days after | | Active, each for its shop. **Open** whether the difference is meant | On each shop's page about returns. `erpnext/companies/customer_returns.py` keeps returned goods apart until they are checked. Nothing in ERPNext counts the days |
| BD-61 | 5 Dec | One company in ERPNext for each country where CETECH registers a business. Sales by region are a dimension beside it | Each country has its own tax and books | Active | The dimension is built in the Bridge (`regions.py`), off |
| BD-62 | 5 Dec | Customers' details are never cleared by a clock. They are erased when a customer asks, or when a person of CETECH chooses to | No loss without a person's decision | Active | Built: [PERSONAL_DATA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PERSONAL_DATA.md), D66; a test holds it |
| BD-63 | 18 Dec | ERPNext is the one source of sales tax. Medusa shows the tax lines it is sent | One place to change a rate | Active | Built in the Bridge (`medusa/tax_lines.py`), off until ticked |
| BD-64 | 23 Dec | The promised day at Matlao: same day when paid before 3 pm (before 1 pm when delivery is free), next day when paid by 5 pm, Monday to Saturday, without closed days | A promise that can be kept | Active for Matlao. Other shops have their own, set by the Delivery Engine | Built, `medusa/promise.py`; BD-36 lets a company or shop differ |
| BD-65 | 26 Dec | Above the last bulk price a customer may still buy more, at the price of that last step; the shop says that wholesale prices begin there | Nobody pays more for buying more | Active | Built for Medusa and B2BKing (D80), off. ERPNext itself does otherwise until the Pricing Rule is opened upwards |
| BD-66 | 31 Dec | Company SKUs are to be switched on at the Medusa shops | BD-30 | Active | On at the Medusa staging store since 31 Dec, with one seller for each product. Production waits for that proof and for the shops' teams. The first step is merged ([Bridge 236](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/236)); the shops' pages do not show the SKU yet (G-01) |
| BD-67 | 25 Dec | Only goods that expire or can hurt somebody get a batch and a date. A person ticks it, before the first stock is booked; the PIM warns and lists | Proof when goods are called back, without work for every bolt | Active | Built, D70, off. [What is still open](../plans/BATCHES_AND_EXPIRY.md) stands below |
| BD-68 | 11 Dec | "Yes to every default" of the 78 set-up questions for CETECH Ghana | The set-up need not wait for each answer | Active. Answers he gave later win | Scripted: [erpnext/pim](../../erpnext/pim/README.md); each step reaches production only on his word |
| BD-69 | 22 Dec | A new product starts in the PIM, which makes the ERPNext item with its shop | One way in; no item without a shop | Active | Built, two switches; `erpnext/pim/pim_first.py` checks that a site is ready |
| BD-70 | 24 Dec | A pack costs what the same number of single pieces costs, bulk price included | Nobody pays more for a box | Active | Built for Medusa (`medusa/packs.py`), off until Medusa adds up a pack and its pieces in one basket |
| BD-71 | 28 Dec | Staff get ready-made Role Profiles and companies, never single roles by hand | Clear who may do what | Active. Who gets which is his to say, person by person | Scripts tried on a practice site: [erpnext/staff](../../erpnext/staff/README.md) |
| BD-72 | 31 Dec | ERPNext alone works out the final selling price: cost, plus a markup on the cost, plus tax on that sum. Every shop shows this price and adds neither profit nor tax. The tax is already inside the price the customer sees. Retail prices, the steps for larger numbers and wholesale prices are all set in ERPNext, and every storefront reads them, WooCommerce, Medusa or any other; a shop makes no discount of its own. Prices are sent from the live ERPNext, for every shop alike, and orders come back to ERPNext. A delivery fee is a charge of its own, worked out apart from the products; it is never inside a cost or a price, and never changes one. No temporary way of pricing that is thrown away later | Two places that work out one price will disagree, and then the shop, the order and the books do too | Active. Makes BD-28 (D71) the rule for what the shops show, and BD-57 the rule for the fee | The rule: D71, the same sum. Price sending: built, a switch, off. What a shop can still work out by itself: G-20 |
| BD-73 | 31 Dec | Orders and addresses may carry one shared place ID beside the customer's own words. One open list of places, kept by the Delivery Engine team | Every system means the same town, also when it is spelled differently | Active. Said to the Delivery Engine, Medusa and Matlao teams, who report it; work starts after the opening, no day named | Not built here. [ADR-0045](../adr/0045-places-words-first-and-one-optional-id.md) |
| BD-74 | 1 Jan | Matlao's app opens free in Ghana, Nigeria, Kenya and South Africa on one day, with its shop off. Plans, promotions and ads sell in Ghana first, then country by country | A way to take money in a country takes longest to set up | Active. Said in Matlao's own project, which records it as M-234 ([their pull request 397](https://github.com/WB-DevWorld/ContentDomains/pull/397), open on 1 January) | Needs nothing from ERPNext, the PIM or the Bridge. Goods outside Ghana are not decided, see below. What each team answered: [issue 347](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/347) |
| BD-75 | 2 Jan | FLAIROC also gets a shop on the shared Medusa, on the same storefront platform as the new CETECH web shop; nobody builds another storefront for it. It sells in cedis to Ghana first; other currencies come after the CETECH shop's launch. Sample products until the real ones are there | One platform for all such shops | Active | Our side is made by [medusa_shop.py](../../erpnext/bridge/README.md#a-companys-own-shop-on-a-shared-medusa-store-2-jan-2027), walked on the practice system; staging next. Each team's part: [issue 352](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/352) |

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
| How two companies may ask different prices for one product in one shop (G-03) | 24 Dec |
| How a sale to another country is taxed and booked ([ADR-0046](../adr/0046-the-tax-decision-of-a-sale.md)), and in which countries goods are sold after Ghana, in what order | 1 Jan |
| In which company's name, and on what paper, a web customer gets a receipt (G-11) | 19 Dec |
| Whether returns within 7 days at one shop and 14 at another are meant (BD-60) | 28 Dec |
| Whether Consolidated Businesses still gets a WooCommerce shop of its own (BD-52) | 14 Dec |
| Batches: the table of groups, how many days before its date goods leave the shop, who may call a batch back; what the law asks (BD-67) | 25 Dec |
| Which goods cannot be returned, and whether goods with a lowest age or a licence are sold ([product kinds](../contracts/PRODUCT_KINDS.md#still-open)) | 24 Dec |
| Which goods may go by rider, such as flammable ones or those with a battery | 24 Dec |
| Whether riders collect cash and up to what amount, and whether a customer is told that the rider is on the way | 27 Dec |
| Whose the delivery money is when one company delivers another company's goods | 24 Dec |
| Whether a new shop's own till sales become sales in ERPNext, shop by shop | 26 Dec |
| Whether the till refuses a product whose preparation in the PIM is not finished. Today it may be sold there | 26 Dec |
| Eight questions of the long-term design, such as who may release a product alone, how long a price is promised in a basket and who starts a recall: [Target architecture, part 7](../plans/TARGET_ARCHITECTURE.md#7-what-only-the-owner-can-decide) | 25 Dec |
