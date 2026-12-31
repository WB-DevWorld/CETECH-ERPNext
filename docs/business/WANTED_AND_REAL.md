# Wanted and real

What the owner asked for, beside what the systems do. The requirements are from his two documents (19 and 26 December 2026) and his messages; the reality was read in the code of **PIM 0.44.0** and **Bridge 0.39.0** (`main`, 31 December 2026) and in the records of walks. It does not say what a live site runs or has switched on. When a line changes, change it here in the same pull request.

**Status:** *Verified and implemented* means built, and done from end to end by us on a practice system; it does not mean used by staff or on production. *Implemented, not verified*: built, but not tried for real. The others say what they mean.

## Companies and money

| Wanted | Real | Status | Evidence | Gap |
|---|---|---|---|---|
| ERPNext is the one source for companies, stock, costs, prices, taxes; shops never write them back | So built; a shop only sends orders, customers, requests | Verified and implemented | Architecture 4; both apps' tests |  |
| More companies, shops and warehouses can be added without a new design | Set-up scripts take any company; nothing in the apps names one | Verified and implemented | `erpnext/companies` |  |
| Separate companies with exact books supply the shop company | Scripts, rehearsed on staging on 20 Dec | Partly implemented | BD-10, BD-12 | G-02 |
| Every sale can be traced to company, cost centre, channel, tax and profit | Owner on the item, seller on the document, two dimensions | Implemented, not verified | D31, D35, `order_tags.py`. Reports not checked against a real month | G-09 |
| Tax can be switched on and off for a company **and** for a cost centre | For a company only | Partly implemented | `erpnext/tax/company_tax.py` | G-10 |
| Sales abroad are taxed by the rule that fits (exempt, zero) | Templates exist; the rule waits for the accountant | Partly implemented | `erpnext/tax` | G-10 |
| Dollars through a company of its own | Built in the Bridge, off. The company is not set up | Partly implemented | ADR-0014 | G-13 |
| The till sells goods of several businesses in one basket, on one receipt | ERPNext's own till, shop company sells | Verified and implemented | ADR-0011; walked |  |
| The receipt carries the brand of the storefront; at the till, the till's setting | At the till: yes. For web orders: nothing of ours, and we have not asked the shops' teams | Unclear | `erpnext/receipts` | G-11 |

## Products and codes

| Wanted | Real | Status | Evidence | Gap |
|---|---|---|---|---|
| One product record for all companies and shops; never the same product twice | So built; twins are shown before saving | Verified and implemented | D37, D73 |  |
| Each company that sells an item has its own SKU, also on one storefront, and shops show it | The PIM gives the SKU. A WooCommerce shop is sent the version's code, the same for all companies; Medusa gets the company's SKU as an extra detail, behind two switches that are off | Implemented differently | PIM `company_skus.py`; Bridge `woocommerce/transform.py` `_store_sku`, `medusa/sellers.py` | G-01 |
| Codes are given, never typed | So built | Verified and implemented | D73 |  |
| Every kind of product and service, new and used | 153 ready-made kinds for goods. Services and digital goods: a kind can be made; no walk was done | Partly implemented | D52 | G-14 |
| Photos and papers first; AI reads, a person checks one source text; prompts from a library | Built, off. Only a stand-in for AI was used | Implemented, not verified | D37, D72 | G-07 |
| Units: piece, pack, carton, pallet, each with its photo and price | Built; a carton walked from buying to the till | Verified and implemented | D40, D77 |  |
| Prices: retail, bulk steps, then wholesale | Built. At Medusa and WooCommerce behind switches | Implemented, not verified | D71, Bridge `QUANTITY_PRICES.md`, `WHOLESALE.md` | G-12 |
| No price below the lowest without an approval | Built; does nothing until a level is chosen and an approver named | Implemented, not verified | D34 | G-06 |
| The price follows the landed cost | Built; costs are not complete | Implemented, not verified | D71 | G-06 |
| Words, search phrases and delivery for each shop, market, place and language | Built and walked | Verified and implemented | D74, D76, D81 |  |
| Without a delivery set-up a product is not published | Built, off; for a shop, not yet for a destination | Partly implemented | D76 | G-08 |
| Pictures refined by AI, the photo kept | Built, off; never tried for real | Implemented, not verified | D78 | G-07 |
| Sold at the till as soon as stage 2 is done | Built and walked | Verified and implemented | D73 |  |

## Shops

| Wanted | Real | Status | Evidence | Gap |
|---|---|---|---|---|
| Several WooCommerce shops and several Medusa shops, each with its own settings | So built | Verified and implemented | Store Connection |  |
| **Any storefront may sell goods of several companies** | Medusa: built, off. WooCommerce: one company for each shop | Partly implemented | `medusa_sellers`; `order_company` | G-03 |
| Two companies may sell the same product on one storefront | One price for each currency; where two prices differ, the lower line is left out | Partly implemented | ADR-0014 point 5 | G-03 |
| Not every product goes to every shop; only we can say yes | So built | Verified and implemented | D33 |  |
| One basket and one payment for several companies | Built, off; walked with a real Medusa | Implemented, not verified | ADR-0014 | G-03 |
| Approved products go out by themselves | Built, a switch for each shop | Implemented, not verified | Bridge 0.39.0 | G-08 |
| Later: Shopify, Adobe and others | Nothing built. A new kind of shop is a new folder in the Bridge | Not implemented | Architecture | G-14 |
| Wholesale and trade accounts | Prices and requests built, off; accounts live at the shop | Partly implemented | `TRADE_PRICES.md` | G-12 |
| Plans of the Matlao app are paid through Medusa | Built by the other teams; ours books the order | Implemented, not verified | Launch readiness |  |

## Orders, delivery, after the sale

| Wanted | Real | Status | Evidence | Gap |
|---|---|---|---|---|
| Orders of every shop come into ERPNext, once, to the right company | Built; walked with real engines | Verified and implemented | Bridge `ORDERS.md` |  |
| Another company's SKU never lands in the wrong books | Medusa: a person is asked. WooCommerce: repair open in Bridge 234 | Partly implemented | Bridge pull request 234 | G-01 |
| Paystack, Mobile Money by hand, others later (Flutterwave, Stripe) | The first two. For the others nothing | Partly implemented | `payments.py`, `paystack/` | G-14 |
| Request, buying, receiving led step by step | Built and walked | Verified and implemented | Product cycle |  |
| Low stock asks for more by itself | ERPNext's own function; levels are not set | Partly implemented | `erpnext/buying` | G-08 |
| Delivery rules live in one place for all shops | The Delivery Engine and ERPNext; the last links are planned | Partly implemented | ADR-0012, connections row 6 | G-08 |
| Returns, refunds, exchanges | Built and walked | Verified and implemented | Product cycle |  |
| Reviews, loyalty, referrals, complaints as tickets | Not on our side | Not implemented | Product cycle | G-14 |

## People, size, safety

| Wanted | Real | Status | Evidence | Gap |
|---|---|---|---|---|
| A person of sixteen can do the work without help | Walked by us in a browser as each role. No member of staff has been watched | Implemented, not verified | D81, K-01 | G-05 |
| 20,000 users, 5,000 orders a day, 100,000 products | 20 staff on 10,000 products, on a development machine | Implemented, not verified | K-02 | G-09 |
| One shared picture store, fast everywhere | Built, off | Implemented, not verified | Bridge `PICTURE_STORE.md` | G-08 |
| Settings inherited from the company | Built; shops do not read them yet | Partly implemented | Bridge `COMPANY_SETTINGS.md` | G-08 |
| Staff sign in with one account | Built; see the connection register | Implemented, not verified | ADR-0015 |  |

**Counted:** partly implemented 14, verified and implemented 13, implemented, not verified 13, not implemented 2, unclear 1, implemented differently 1; 44 lines in all.

## The gaps, most urgent first

Critical: may put money or goods in the wrong place, or make work that must be undone. High: holds back a company, a shop or the staff. Medium: a limit we can live with for some weeks. Low: later. Open matters of security are not here; the owner has them.

| No. | Urgency | What | Evidence | What it does to the business | Where | What to do | Size | Needs the owner |
|---|---|---|---|---|---|---|---|---|
| G-01 | Critical | A shop shows the version's code, not the seller's SKU | BD-30; code of PIM 0.44.0 and Bridge 0.39.0 | The same item of two companies cannot be told apart by its SKU. Replacing codes on a live shop now would mean doing it twice | Both apps, every shop | Send the selling company's SKU to every shop (WooCommerce: the connection's company; Medusa: the seller of the line). Give packs one too. An order with any older code still finds its item. Merge Bridge 234 | Medium | No. Decided three times |
| G-02 | High | The books of the separate companies start on 1 January 2027 and are not set up on the live system | BD-12, asked again on 31 Dec | Each company's own books begin later than agreed | ERPNext | Run the rehearsed scripts, count, enter openings. The launch work has it | Medium | Yes: details only the owner has |
| G-03 | High | A WooCommerce shop can sell for one company only; at Medusa two companies cannot sell one product at two prices | Requirements 7.3, 8.1; 6.4 of the second document | A shared WooCommerce shop would book everything to one company | Bridge; for Medusa its team too | Until built, one company's goods in each WooCommerce shop. Then the table Who Sells in Each Shop for WooCommerce too, and a design for two prices | Large | The design, yes |
| G-04 | High | Most products on sale have an item in ERPNext and no product in the PIM | BD-19, BD-47 | No approved words, company SKU or versions; new codes cannot be given | PIM | Make PIM products from the items (D39), the products on sale first; staff check | Large, people's time | No |
| G-05 | High | No member of staff has done the work alone | K-01, EA-015 | We do not know whether it is easy | Both apps | The staff test on staging, by role ([runbook](../runbooks/STAFF_TEST.md)) | Small | His staff's time |
| G-06 | High | The pricing engine is built and waits for complete costs and a named approver | D34, D71 | The rule for the lowest price stays switched off | ERPNext, PIM | Buyers enter costs with each delivery; name an approver; then switch on | People's time | Yes |
| G-07 | Medium | AI has never worked on a real photo or text here | K-06 | Stages 1, 3 and 4 are slower by hand; quality unknown | PIM | A key with a limit; twenty real products on staging | Small | Yes |
| G-08 | Medium | Finished work is switched off, and nobody owns the date | K-05, R-14: about 140 switches | What was paid for is not used | All | One list: who switches it on, when, after which check. The reference page of switches is to be made again | Medium | For some |
| G-09 | Medium | The size asked for was never tried, and no month was closed with several companies | K-02 | Slowness or wrong reports found on a busy day | All | A load test on staging; one trial month's reports | Medium | No |
| G-10 | Medium | Tax for one cost centre, and for sales abroad | Requirements 3.1, 3.2 | A person has to choose the tax by hand | ERPNext | The accountant's rule first, then templates | Medium | Yes, with the accountant |
| G-11 | Medium | Who prints the receipt of a web order, in whose name | Requirements 8.3 | A customer may get a paper of another brand, or none | Shops, ERPNext | Ask the shops' teams; write it into the contract | Small | No |
| G-12 | Medium | Bulk and wholesale prices are not on at the shops | BD-29 | Trade buyers do not see their price | Bridge, shops | Try on staging, then each shop | Medium | The prices |
| G-13 | Medium | Selling in dollars | ADR-0014 | Buyers abroad | ERPNext, Medusa | After the launch | Large | Yes |
| G-15 | Medium | Our own documents put the code above the decision, and named a shop's SKU a copy of the item's code | Found on 31 Dec | This is how G-01 stayed unseen | This repository | Corrected with this page | Done | No |
| G-14 | Low | Services, more payment services, more kinds of shop, reviews, loyalty | Requirements 5.2; lifecycle document | Later growth | All | Keep on the list; design one at a time | Large | Yes, the order |

A gap that is closed keeps its line and says how it was closed. Faults of the code that are not gaps of the business stay in [Known issues](../knowledge/KNOWN_ISSUES_AND_TECHNICAL_DEBT.md); ideas in [Recommendations](../knowledge/RECOMMENDATIONS.md).

## Between the systems

The same comparison for the connections ([all of them](../CONNECTIONS.md)):

| From, to | Agrees? | Open |
|---|---|---|
| ERPNext, PIM | Yes. One writes the item's identity, the other all else | None found |
| PIM, Bridge | Yes, through one public door with a test | The PIM offers answers the Bridge does not use yet: lasting ids, handling answers, which AI made a picture, pictures of units |
| Bridge, WooCommerce | Products, prices, stock, orders: yes | G-01, G-03 |
| Bridge, Medusa | As above | Several sellers waits for Medusa's half |
| Bridge, storefronts | Our side sends pictures, words and sellers | Whether each storefront shows them is known only to its team (K-08) |
| ERPNext, Delivery Engine | Its details on an order are read | Sending is not connected |
| Bridge, Google | A file can be made | By hand only (K-37) |
