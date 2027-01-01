# Ghana sales tax per company, and its VAT switch

Frank, 18 Dec 2026: every company charges VAT 15%, NHIL 2.5% and GETFund 2.5% (each on the net amount,
the rule from 1 Jan 2026), and any company can switch its VAT off and on again.

The law behind it, withholding, and what waits for the accountant: [Tax](../../docs/business/TAX.md).

`company_tax.py <site> --company "<name>"` gives a company the right set-up. Dry run unless `--apply`; a
second run changes nothing. Use it for CETECH Ghana, Consolidated Businesses and every company staff add
later, because ERPNext's own "Ghana Tax" templates for a new company carry VAT only.

| What | Made or checked |
|---|---|
| Accounts | Output VAT Payable, Output NHIL Payable, Output GETFund Payable (type Tax), under Duties and Taxes |
| Desk sales | "Exclusive - Ghana Standard Sales 2026" (tax added on top), the company's default |
| Tills | "Inclusive - Ghana Standard Sales 2026" (tax inside the price), put on each till that has none |
| ERPNext's own "Ghana Tax" | sales template disabled; item tax template given the three rows; purchase template reported only |
| Trade sales made by a script or a shop | Tax Rule: Sales, customer group Wholesale (and its sub-groups), Exclusive, priority 0 |

`--vat off` empties each till that names the Inclusive template, then disables both templates (Exclusive
stops being the default). New invoices carry no tax; invoices already made do not change. The Tax Rule
stays: ERPNext ignores a rule whose template is disabled. `--vat on` reverses it.

The same switch by hand, in the screens:
1. Selling > POS Profile: open each of the company's tills, empty "Taxes and Charges", save.
2. Accounting > Sales Taxes and Charges Template: open the company's Exclusive template, untick Default,
   tick Disabled, save. Open its Inclusive template, tick Disabled, save.
Switching on is the reverse: enable both templates, tick Default on Exclusive, put Inclusive back on each
till. Skipping the till step makes the till refuse every sale while VAT is off.

Web orders follow the switch by themselves with the store app after 0.39.0: while the template that is named
on the shop's Bridge Market is switched off, an order gets its draft without tax. With 0.39.0 and before,
every web order of that company stops with "is disabled": empty **Sales Tax Template** on the market too, and
put it back when the tax is switched on (`docs/MARKETS.md` of cetech_commerce_bridge, Tax).

Tested by hand on staging, 18 Dec 2026, for CETECH Ghana (till included) and Consolidated Businesses. The
script itself runs on staging before production, and production only on Frank's go.

Tests of the plain parts: `python -m unittest erpnext/tax/test_company_tax.py`.

## Purchases and trade between the companies (20 Dec 2026, ADR-0011)

The set-up also makes, for the company: Input VAT Recoverable, Input NHIL Recoverable and Input GETFund
Recoverable (type Tax, under Duties and Taxes); the purchase template "Ghana Standard Purchase 2026"
(the three on the net total, added; the company's default); and, when the "Internal" customer and
supplier groups exist (`../companies/business_companies.py`), a Sales Tax Rule for customer group
Internal (Exclusive template) and a Purchase Tax Rule for supplier group Internal (purchase template).
`--vat off` also disables the purchase template; `--vat on` enables it again (tried: off 5 changes, on 5, then a dry run with 0). Tried on a throwaway
ERPNext 16.67 site for Consolidated Businesses and KingSales: 6 changes each, then a matching
inter-company pair (see `../companies/README.md`).

