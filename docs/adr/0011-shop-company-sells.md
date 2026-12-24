# ADR-0011: The shop company sells; businesses are companies that supply it, or cost centres of the shop

- Status: Accepted (Frank, 20 Dec 2026: "We will go with E and E2.")
- Date: 2026-12-20
- Changed for online shops by [ADR-0013](0013-several-sellers-of-one-product.md) (24 Dec 2026): a product may have several sellers.
- Review behind it: "One till for many businesses: POS architecture review" (Claude Doc, 20 Dec 2026), in the project thread on the shared till.

## Context
Several businesses share one location, one set of shelves and one till; a customer buys from several of them in one visit and pays once. ERPNext keeps one company per sales document: every line's warehouse, accounts and cost centre must belong to the invoice's company (ERPNext v16 `accounts_controller.validate_company`, `stock_controller.validate_warehouse`; the POS Profile, opening and closing are per company). No POS app on the Frappe Marketplace changes this (seven read in their code on 20 Dec 2026). Until now every business was a cost centre of Consolidated Businesses (18 Dec 2026).

## Decision
1. **Consolidated Businesses (CB) is the shop company.** It owns the till, the cash drawer, the shelf stock and the single Paystack account, and sells every item to the customer on its own Sales Invoice, at the till and online. The customer gets one receipt in the shop's name.
2. **Seven businesses are companies of their own that supply the shop:** KingSales, FLAIROC, Matlao Supplier, Majestic Mane, DesignJenius, Fullfix, Cosmic Electronics. Each keeps its own books, stock, VAT setting and profit and loss. It sells goods to the shop with ERPNext's own inter-company documents (internal Customer and Supplier, "Make Inter Company Purchase Invoice", inter-company returns) at the price on "Shop transfer (before VAT)". The shop pays them on a settlement run.
3. **CETECH Ghana supplies the shop too** (Frank, 20 Dec 2026). It stays its own company, owns every item copied from the old production, and keeps selling from its own till whenever it wishes. The shop's till sells CETECH Ghana goods bought from it the same way as from the seven.
4. **Two businesses stay cost centres of CB:** Matlao WareHouse Sorter and Waterhouse Company. Their cash and VAT are split monthly (`erpnext/consolidated/business_split.py`).
5. The standard ERPNext till is used unchanged. No custom POS, no split-basket till.

## Reasons
The shop as seller gives one checkout, one receipt, one Paystack account and no money split with standard ERPNext only. Separate companies give the seven businesses exact separate books; the two that need no separation keep the lighter cost-centre model.

## Consequences
- `erpnext/companies/business_companies.py` makes the seven companies and the inter-company link to the shop (dry run unless `--apply`); `erpnext/tax/company_tax.py` then sets each company's VAT.
- `business_split.py` splits only across the two cost-centre businesses; the shop's income from the seven companies' goods is the shop's own.
- To build next: the PIM records each item's owning business and gives the item settings for both its company and the shop; transfer prices (with the pricing work of 19 Dec); a settlement module (weekly statement and draft Payment Entries per business); the Bridge sends online orders to CB; a cut-over of existing stock and balances into the new companies on the books start date.
- Frank's answers, 20 Dec 2026: the shop sells in its own name (merchant of record); businesses supply it with return rights; the shop keeps 3% of the retail price before VAT for now, editable per company ("Shop commission %" on the Company form); CETECH Ghana goods are on the shared shelves; online mixed baskets are sold by the shop too.
- Still open: which companies are VAT-registered, and the cut-over date.

## Alternatives rejected
A Marketplace POS app (none supports a mixed-company basket); a split-basket till inside ERPNext or the Bridge (only needed if each business had to invoice the customer itself); a standalone POS (a second system, no shared transaction with the books); every business as a cost centre (no separate books for the seven).
