# Wanted and real

What the owner asked for, beside what the systems do. The requirements are from his two documents (19 and 26 December 2026) and his messages; the reality was read in the code of **PIM 0.44.0** and **Bridge 0.39.0** (`main`, 31 December 2026) and in the records of walks. It does not say what a live site runs or has switched on. When a line changes, change it here in the same pull request.

**Status:** *Verified and implemented* means built, and done from end to end by us on a practice system; it does not mean used by staff or on production. *Implemented, not verified*: built, but not tried for real. The others say what they mean.

**How far seen** says what our word rests on, the strongest first. *Staging*: it ran on the staging system. *Walked*: done from end to end on a practice system with a real shop engine, by us; "on the screen" means pressed as each kind of staff. *Tests*: only automatic tests. *Code*: only found in the code or the pages. No line rests on watching staff at work, and what the live system does is not said here (the project has it privately). A line that is only *Tests* or *Code* is not to be promised to anybody.

## Companies and money

| Wanted | Real | Status | How far seen | Evidence | Gap |
|---|---|---|---|---|---|
| ERPNext is the one source for companies, stock, costs, prices, taxes; shops never write them back | So built; a shop only sends orders, customers, requests | Verified and implemented | Walked, with a real Medusa and a real WooCommerce | Architecture 4; both apps' tests |  |
| More companies, shops and warehouses can be added without a new design | Set-up scripts take any company; nothing in the apps names one | Verified and implemented | Staging: the scripts ran there, 20 Dec | `erpnext/companies` |  |
| Separate companies with exact books supply the shop company | Scripts, rehearsed on staging on 20 Dec | Partly implemented | Staging, 20 Dec | BD-10, BD-12 | G-02 |
| Every sale can be traced to company, cost centre, channel, tax and profit | Owner on the item, seller on the document, two dimensions | Implemented, not verified | Walked, up to the order and its books. The reports: Tests | D31, D35, `order_tags.py`. Reports not checked against a real month | G-09 |
| Tax can be switched on and off for a company **and** for a cost centre | For a company only; tills by the script, web orders by themselves (Bridge after 0.39.0) | Partly implemented | Staging, for a company, 18 Dec | `erpnext/tax/company_tax.py` | G-10 |
| Sales abroad are taxed by the rule that fits (exempt, zero) | Templates exist; the rule waits for the accountant | Partly implemented | Code | `erpnext/tax` | G-10 |
| Dollars through a company of its own | Built in the Bridge, off. The company is not set up | Partly implemented | Tests | ADR-0014 | G-13 |
| The till sells goods of several businesses in one basket, on one receipt | ERPNext's own till, shop company sells | Verified and implemented | Walked, on the screen, 27 Dec | ADR-0011; walked |  |
| The receipt carries the brand of the storefront; at the till, the till's setting | At the till: yes. For web orders neither Medusa shop makes a receipt of its own: the customer gets the payment service's receipt and an order page | Partly implemented | Walked at the till. For web orders: read in the other teams' public code | `erpnext/receipts` | G-11 |

## Products and codes

| Wanted | Real | Status | How far seen | Evidence | Gap |
|---|---|---|---|---|---|
| One product record for all companies and shops; never the same product twice | So built; twins are shown before saving | Verified and implemented | Walked; in use on staging | D37, D73 |  |
| Each company that sells an item has its own SKU, also on one storefront, and shops show it | The PIM gives the SKU, for packs too ([PIM 165](https://github.com/WB-DevWorld/cetech_pim/pull/165), for the version after 0.44.0). A WooCommerce shop is given the SKU of the company that sells there, behind a switch that starts off (Bridge after 0.39.0). Medusa gets the company's SKU as an extra detail, behind two switches that start off, and no shop of the two shows it yet | Partly implemented | The giving: Staging. The sending: at Medusa Staging, 31 Dec, one seller for each product; at WooCommerce walked at a practice shop, 31 Dec | PIM `company_skus.py`, `company_packs.py`; Bridge `woocommerce/shop_skus.py`, `medusa/sellers.py` | G-01 |
| Codes are given, never typed | So built | Verified and implemented | Walked; in use on staging | D73 |  |
| Every kind of product and service, new and used | 153 ready-made kinds for goods. Services and digital goods: a kind can be made; no walk was done | Partly implemented | Tests: the kinds are loaded and checked; a handful of kinds were walked | D52 | G-14, G-19 |
| Photos and papers first; AI reads, a person checks one source text; prompts from a library | Built. A real AI service answered a few times on staging; no real product has gone through it | Implemented, not verified | Staging, a few single tries from 27 to 29 Dec; reading a photo gave no usable answer | D37, D72 | G-07 |
| Units: piece, pack, carton, pallet, each with its photo and price | Built; a carton walked from buying to the till | Verified and implemented | Walked, on the screen, 27 Dec | D40, D77 |  |
| Prices: retail, bulk steps, then wholesale | Built. At Medusa and WooCommerce behind switches | Implemented, not verified | Walked at Medusa. WooCommerce: Tests, against a stand-in for its wholesale plugin | D71, Bridge `QUANTITY_PRICES.md`, `WHOLESALE.md` | G-12 |
| No price below the lowest without an approval | Built; does nothing until a level is chosen and an approver named | Implemented, not verified | Tests | D34 | G-06 |
| The price follows the landed cost | Built; costs are not complete | Implemented, not verified | Walked; worked out on staging, 26 Dec, from estimates | D71 | G-06 |
| A shop shows the final price of ERPNext and works out none itself | The price in the chosen price list is sent as it stands, for every shop with its own list; nothing is added on the way, except VAT on group prices that are kept before tax, where that box is ticked. A WooCommerce shop that adds tax on top gets no price, and a sale price typed there is named (Bridge after 0.39.0); its theme's discounts can still lower what it was sent | Partly implemented | Walked, for the normal price, with a real WooCommerce. Quantity steps: Tests | BD-72; Bridge `woocommerce/prices.py`, `quantity_tiers.py`, `b2bking.py` | G-20, G-17 |
| The delivery fee stays apart from the product price | The pricing engine knows no delivery to the customer; the order in ERPNext carries the fee as a line of charges of its own | Verified and implemented | Walked, with a real WooCommerce | BD-72, BD-57; Bridge `woocommerce/orders.py` (`shipping_total`) |  |
| Words, search phrases and delivery for each shop, market, place and language | Built and walked | Verified and implemented | Walked, on the screen, 26 to 31 Dec | D74, D76, D81 |  |
| Without a delivery set-up a product is not published | Built, off; for a shop, not yet for a destination | Partly implemented | Walked, 26 Dec | D76 | G-08 |
| Pictures refined by AI, the photo kept | Built, off until ticked | Implemented, not verified | Staging, one try, 27 Dec. Nobody has judged the result | D78 | G-07 |
| Sold at the till as soon as stage 2 is done | Built and walked | Verified and implemented | Walked, on the screen, 27 Dec | D73 |  |

## Shops

| Wanted | Real | Status | How far seen | Evidence | Gap |
|---|---|---|---|---|---|
| Several WooCommerce shops and several Medusa shops, each with its own settings | So built | Verified and implemented | Walked, one engine of each kind; two shops in one Medusa store | Store Connection |  |
| **Any storefront may sell goods of several companies** | Medusa: built, off. WooCommerce: one company for each shop | Partly implemented | Medusa: Walked, 26 Dec. WooCommerce: nothing to see | `medusa_sellers`; `order_company` | G-03 |
| Two companies may sell the same product on one storefront | One price for each currency; where two prices differ, the lower line is left out | Partly implemented | Walked at Medusa with one price for both | ADR-0014 point 5 | G-03 |
| Not every product goes to every shop; only we can say yes | So built | Verified and implemented | Walked, 26 Dec | D33 |  |
| One basket and one payment for several companies | Built, off; walked with a real Medusa | Implemented, not verified | Two companies' orders: Walked. One payment for both: Walked by hand, a person confirms it. Its bookkeeping between the companies: Tests | ADR-0014 | G-03 |
| Approved products go out by themselves | Built, a switch for each shop | Implemented, not verified | Walked, with a real WooCommerce, 31 Dec | Bridge 0.39.0 | G-08 |
| Later: Shopify, Adobe and others | Nothing built. A new kind of shop is a new folder in the Bridge | Not implemented | Nothing to see | Architecture | G-14 |
| Wholesale and trade accounts | Prices and requests built, off; accounts live at the shop | Partly implemented | Tests; a first run at a real Medusa found a fault, since repaired | `TRADE_PRICES.md` | G-12 |
| Plans of the Matlao app are paid through Medusa | Built by the other teams; ours books the order | Implemented, not verified | Walked, 26 Dec; one on staging | Launch readiness |  |

## Orders, delivery, after the sale

| Wanted | Real | Status | How far seen | Evidence | Gap |
|---|---|---|---|---|---|
| A shop never sells the same piece twice | Medusa: two pieces are kept back and its own reservations counted. WooCommerce: before a figure goes, the shop's own number is asked, and its orders are read first when it is another one (Bridge after 0.39.0); nothing is kept back unless a family says so | Partly implemented | Walked at both, at WooCommerce also with a sale that nobody had read yet, 31 Dec | Bridge `STOCK.md`, `woocommerce/stock_first_look.py` | G-16 |
| A figure that somebody changed at a shop is found | Medusa: prices and stock are compared. WooCommerce: products, and once a day prices and stock against what the shop was told (Bridge after 0.39.0) | Implemented, not verified | Walked at both practice shops; not on staging yet | Bridge `medusa/comparison.py`, `woocommerce/numbers_compared.py` | G-17 |
| Orders of every shop come into ERPNext, once, to the right company | Built; walked with real engines | Verified and implemented | Walked, both engines; Staging | Bridge `ORDERS.md` |  |
| Another company's SKU never lands in the wrong books | Both kinds of shop: a person is asked | Implemented, not verified | Tests; walked at a practice WooCommerce, 31 Dec; not on staging yet | [Bridge 234](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/234), [Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237) | G-01 |
| Paystack, Mobile Money by hand, others later (Flutterwave, Stripe) | The first two. For the others nothing | Partly implemented | Walked; a practice payment on the staging shop, 27 Dec. Our own check with Paystack: Tests | `payments.py`, `paystack/` | G-14 |
| Request, buying, receiving led step by step | Built and walked | Verified and implemented | Walked, on the screen, 26 and 27 Dec | Product cycle |  |
| Low stock asks for more by itself | ERPNext's own function; levels are not set | Partly implemented | Walked | `erpnext/buying` | G-08 |
| Delivery rules live in one place for all shops | The Delivery Engine and ERPNext; the last links are planned | Partly implemented | Staging: status told to the Delivery Engine, 26 Dec, then switched off again. The charge from one place: Code | ADR-0012, connections row 6 | G-08 |
| Every way to deliver: own stock, own riders, couriers, a logistics firm, straight from the supplier, collection, another shop's shelf, abroad | Riders, couriers by hand, collection and another shop's shelf are led step by step. From the supplier: ERPNext's own function, which our screens leave alone. A logistics firm, a courier's own system and shipping abroad: nothing | Partly implemented | Walked, on the screen, 27 to 31 Dec, for those four | Owner's requirements of 20 Dec; Bridge `DISPATCH.md`, `ORDERS.md` | G-18 |
| Returns, refunds, exchanges | Built and walked | Verified and implemented | Walked, on the screen, 27 Dec | Product cycle |  |
| Reviews, loyalty, referrals, complaints as tickets | Not on our side | Not implemented | Nothing to see | Product cycle | G-14 |

## People, size, safety

| Wanted | Real | Status | How far seen | Evidence | Gap |
|---|---|---|---|---|---|
| A person of sixteen can do the work without help | Walked by us in a browser as each role. No member of staff has been watched | Implemented, not verified | Walked by us, on the screen | D81, K-01 | G-05 |
| 20,000 users, 5,000 orders a day, 100,000 products | 20 staff on 10,000 products, on a development machine | Implemented, not verified | Tests of speed, small | K-02 | G-09 |
| One shared picture store, fast everywhere | Built, off | Implemented, not verified | Tests; no real store was ever used | Bridge `PICTURE_STORE.md` | G-08 |
| Settings inherited from the company | Built; shops do not read them yet | Partly implemented | Tests, and one shop's door on a practice site | Bridge `COMPANY_SETTINGS.md` | G-08 |
| Staff sign in with one account | Built; see the connection register | Implemented, not verified | Staging, one real sign-in, 24 Dec | ADR-0015 |  |

**Counted:** partly implemented 18, verified and implemented 13, implemented, not verified 13, not implemented 2, implemented differently 1; 47 lines in all.

## The gaps, most urgent first

Critical: may put money or goods in the wrong place, or make work that must be undone. High: holds back a company, a shop or the staff. Medium: a limit we can live with for some weeks. Low: later. Open matters of security are not here; the owner has them.

| No. | Urgency | What | Evidence | What it does to the business | Where | What to do | Size | Needs the owner |
|---|---|---|---|---|---|---|---|---|
| G-01 | Critical | A shop shows the version's code, not the seller's SKU | BD-30; code of PIM 0.44.0 and Bridge 0.39.0 | The same item of two companies cannot be told apart by its SKU. Replacing codes on a live shop now would mean doing it twice | Both apps, every shop, the pages of both Medusa shops, and Google's product file: its `id` is the same code (`google_feed/entries.py`), so changing codes there makes every product new to Google | **Repair has begun.** Done: a program that gives every version in a shop the SKU of the company selling there ([pull request 324](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/324)). Merged, for the version after Bridge 0.39.0: another company's SKU stops a WooCommerce order ([Bridge 234](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/234)); a pack has a SKU for each company ([PIM 165](https://github.com/WB-DevWorld/cetech_pim/pull/165), [suite 330](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/330)). Medusa's first step ([Bridge 236](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/236)) is on at its staging store. The company's SKU to a WooCommerce shop and to Google's file, packs too, behind one switch that starts off ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237)). **Still open: the WooCommerce part on staging, before any code is replaced on a live shop**; a pack's SKU to Medusa; and two companies in one WooCommerce shop (G-03). To ask of the Medusa shops' teams: show the seller's SKU. Today Matlao shows the version's code, and the new CETECH shop shows the item code and hides PIM codes | Medium | No. Decided three times |
| G-02 | High | The books of the separate companies start on 1 January 2027 and are not set up on the live system | BD-12, asked again on 31 Dec | Each company's own books begin later than agreed | ERPNext | Run the rehearsed scripts. The owner has answered what was open; planned for 1 January | Medium | No |
| G-03 | High | A WooCommerce shop can sell for one company only; at Medusa two companies cannot sell one product at two prices | Requirements 7.3, 8.1; 6.4 of the second document | A shared WooCommerce shop would book everything to one company | Bridge; for Medusa its team too | Until built, one company's goods in each WooCommerce shop. Then the table Who Sells in Each Shop for WooCommerce too, and a design for two prices | Large | The design, yes |
| G-16 | High, **before stock is ever sent to a WooCommerce shop** | A piece just sold at a WooCommerce shop can go back on sale until the shop's orders are read again | Bridge 0.39.0, `woocommerce/stock.py`, `_stock` in `woocommerce/sender.py`: takes off only orders already read, then writes a whole number without looking at the shop | One piece sold twice, when the same item moves in ERPNext before the shop's order was read. It stays wrong where an order line's product is unknown, or where the shop has a till of its own whose sales are left out | Bridge | **Built ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237)), open until proven on staging:** the shop's own number is asked before each figure, and its orders are read first when it is another one. Tick the box for till sales where a shop has a till | Small | No |
| G-17 | High, **before stock or prices are ever sent to a WooCommerce shop** | Nothing compares the stock and prices of a WooCommerce shop with ERPNext | `woocommerce/comparison.py` compares products only | A number changed by hand at the shop stays wrong until the same item changes in ERPNext | Bridge | **Built ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237)), open until proven on staging:** once a day both are held against what the shop was told, and the differences are listed | Small | No |
| G-20 | High, **before prices are ever sent to a WooCommerce shop** | A WooCommerce shop can still work out a price of its own | BD-72; Bridge 0.39.0 and main of 31 Dec. The theme's quantity discounts can be read and not written. Sale prices typed at the shop are left alone. An item without a price in ERPNext keeps the shop's old one. Whether the shop adds tax on top is not looked at: tax the shop charged is booked as a further charge | The customer pays another price than ERPNext worked out, or tax twice | Bridge; the settings of each shop | **Built ([Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237)), open until proven on staging:** no price goes to a shop that adds tax on top, and the connection says so; a report lists every product and choice at the shop with both prices, those without a price or Item in ERPNext and the sale prices typed there; the first price that differs, or that fills an empty one, waits for a person; and prices reach the shop's products that the PIM does not know yet, behind a box that starts off. **Still to do for each shop, before the switch:** bulk steps from ERPNext's Pricing Rules (built for the wholesale plugin) in place of the theme's discounts, tried at a real shop first; the list read and the typed sale prices taken out. Then the daily comparison of G-17 | Medium | When each shop changes over, and any price that moves |
| G-04 | High | Most products on sale have an item in ERPNext and no product in the PIM | BD-19, BD-47 | No approved words, company SKU or versions; new codes cannot be given | PIM | Make PIM products from the items (D39), the products on sale first; staff check | Large, people's time | No |
| G-05 | High | No member of staff has done the work alone | K-01, EA-015 | We do not know whether it is easy | Both apps | The staff test on staging, by role ([runbook](../runbooks/STAFF_TEST.md)) | Small | His staff's time |
| G-06 | High | The pricing engine is built and waits for complete costs and a named approver | D34, D71, BD-72 | The rule for the lowest price stays switched off, and prices do not yet follow from costs | ERPNext, PIM | Costs behind the web prices as estimates (`erpnext/companies/web_costs.py`, BD-72; tried on a throwaway site only); buyers enter real costs with each delivery; name an approver; then switch on | People's time | Yes |
| G-07 | Medium | AI has not been tried on real goods. The first few tries on staging gave texts and one picture, and no usable reading of a photo | K-06; staging, 27 to 29 Dec | Stages 1, 3 and 4 are slower by hand; quality unknown | PIM | A key with a limit; twenty real products on staging | Small | Yes |
| G-08 | Medium | Finished work is switched off, and nobody owns the date | K-05, R-14: about 140 switches | What was paid for is not used | All | One list: who switches it on, when, after which check. The reference page of switches is to be made again | Medium | For some |
| G-09 | Medium | The size asked for was never tried, and no month was closed with several companies | K-02 | Slowness or wrong reports found on a busy day | All | A load test on staging; one trial month's reports | Medium | No |
| G-10 | Medium | Tax for one cost centre, and for sales abroad | Requirements 3.1, 3.2 | A person has to choose the tax by hand | ERPNext | The accountant's rule first, then templates | Medium | Yes, with the accountant |
| G-11 | Medium | Who prints the receipt of a web order, in whose name | Requirements 8.3 | A customer may get a paper of another brand, or none | Shops, ERPNext | Found on 31 Dec: neither Medusa shop makes one. Decide who does: the invoice ERPNext makes, sent to the customer, is the shortest way. Then write it into the contract | Small | Whose name and paper |
| G-12 | Medium | Bulk and wholesale prices are not on at the shops | BD-29 | Trade buyers do not see their price | Bridge, shops | Try on staging, then each shop | Medium | The prices |
| G-13 | Medium | Selling in dollars | ADR-0014 | Buyers abroad | ERPNext, Medusa | After the launch | Large | Yes |
| G-15 | Medium | Our own documents put the code above the decision, and named a shop's SKU a copy of the item's code | Found on 31 Dec | This is how G-01 stayed unseen | This repository | Corrected with this page | Done | No |
| G-18 | Low | Logistics firms, couriers' own systems, goods sent straight from a supplier, and shipping abroad | The owner's requirements of 20 Dec | Staff do these by hand; no shop offers them | ERPNext, Bridge, Delivery Engine | One at a time, each when a real contract with a courier or supplier exists | Large | The contracts |
| G-19 | Medium, before such goods are sold | Some goods can be described and not yet sold properly: by part of a yard or kilo, as a set of different products, with a smallest order or steps, or with details that differ by version | [Product kinds](../contracts/PRODUCT_KINDS.md#what-the-systems-do-not-do-yet), 24 Dec; smallest order and steps looked for in the code of Bridge 0.39.0 and not found, the others not checked again | A shop would show or count them wrongly | PIM, Bridge, Medusa | Whole pieces in a small unit until built; then one at a time, first for goods that are really for sale | Large | Which goods first |
| G-14 | Low | Services, more payment services, more kinds of shop, reviews, loyalty | Requirements 5.2; lifecycle document | Later growth | All | Keep on the list; design one at a time | Large | Yes, the order |

A gap that is closed keeps its line and says how it was closed. Faults of the code that are not gaps of the business stay in [Known issues](../knowledge/KNOWN_ISSUES_AND_TECHNICAL_DEBT.md); ideas in [Recommendations](../knowledge/RECOMMENDATIONS.md).

## Between the systems

The same comparison for the connections ([all of them](../CONNECTIONS.md)). The other teams' side was read in their public code on 31 December 2026.

| From, to | Agrees? | Open |
|---|---|---|
| ERPNext, PIM | Yes. One writes the item's identity, the other all else | None found |
| PIM, Bridge | Yes, through one public door with a test | The PIM offers answers the Bridge does not use yet: lasting ids, handling answers, which AI made a picture, pictures of units |
| Bridge, WooCommerce | Products, prices, stock, orders: yes | G-01, G-03, G-16, G-17, G-20 |
| Bridge, Medusa | As above. Medusa's half of several sellers is there since 28 December: it reads who sells and each company's SKU, and copies both to the line of the basket | Our staging sends it the first such products since 31 Dec, one seller each; an order for one is still to be walked. Two sellers with two prices in one currency do not fit (G-03). Medusa's own addresses for delivery days and for the day's exchange rate wait for us |
| Bridge, Matlao | It reads pictures for each shop and version, words for a place, sellers, units, wholesale, delivery | It does not read each shop's own words (`cetech_words_by_channel`), nor the seller's SKU |
| Bridge, new CETECH web shop | It reads words for a place, sellers, specifications, key features, what goes with it, units, wholesale, delivery | It does not read each shop's own pictures and words, a version's pictures, nor the seller's SKU |
| ERPNext, Delivery Engine | Its details on an order are read, by field names both sides wrote down | Telling it the state of a parcel was tried once and is off. Our master data is not sent |
| ERPNext, AccessLobby | Staff sign in; the person number is the link, never the e-mail address | On production it needs its own registration |
| Bridge, Google | A file can be made | By hand only (K-37) |
