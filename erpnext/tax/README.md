# Ghana sales tax per company, and its VAT switch

Frank, 18 Dec 2026: every company charges VAT 15%, NHIL 2.5% and GETFund 2.5% (each on the net amount,
the rule from 1 Jan 2026), and any company can switch its VAT off and on again.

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

Tested by hand on staging, 18 Dec 2026, for CETECH Ghana (till included) and Consolidated Businesses. The
script itself runs on staging before production, and production only on Frank's go.

Tests of the plain parts: `python -m unittest erpnext/tax/test_company_tax.py`.
