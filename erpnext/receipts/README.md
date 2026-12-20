# Till receipts the shop can choose

Frank, 20 Dec 2026: the shop (Consolidated Businesses, ADR-0011) gets ready-made receipt templates and
chooses which one each till prints, or uses any other.

| Template | What the customer sees |
| --- | --- |
| **Shop receipt** | The shop's name and TIN, every item together, total, tax lines, payments, change |
| **Shop receipt, by business** | The same, with the items grouped under the business that supplies them and a subtotal each |

Both are under the shop's name only, with its TIN and tax once, because the shop is the seller of every
item. The by-business receipt shows business names but no business TINs or tax: under ADR-0011 the
businesses sell to the shop, not to the customer, and a TIN next to tax would read as their tax
invoice. The tax section per business discussed on 20 Dec belongs to a till where each business
invoices the customer itself, which ADR-0011 does not use. When E-VAT starts, the shop's E-VAT code is
added to both.

`receipt_templates.py` installs them (dry run unless `--apply`; the docstring has the commands). It reads `shop_receipt.html` and `shop_receipt_by_business.html` from its own folder, so on a server copy all three files into the container together.

1. the field **Owning business** on Item (the supplying company; the PIM is to fill it). Lines of an
   item with none are grouped by their business cost centre (Matlao WareHouse Sorter, Waterhouse
   Company), else under the shop;
2. the Print Formats "Shop receipt" and "Shop receipt, by business" for Sales Invoice (what the v16
   till makes), and the same for POS Invoice named "... (POS Invoice)";
3. with `--till "<POS Profile>" --use "<print format>"`, the format a till prints.

To choose later in ERPNext: POS Profile, Print Format. To design another: Print Format, open one of
these, Duplicate under a new name, edit, then pick it on the till. The script never touches other
names, and leaves its own two alone if staff changed them unless given `--replace`.

The `.html` files here are the templates' source.

## Tested

- `python -m unittest erpnext/receipts/test_receipt_templates.py`: the names, that the shop's TIN is the
  only one printed, the grouping, the options.
- Throwaway ERPNext 16.67 site, 20 Dec 2026: installed (5 changes), both templates rendered for a mixed
  till sale. "By business" printed "KingSales: Paint Tin 240.00, Subtotal 240.00" and "Matlao WareHouse
  Sorter: Sorter Box 120.00, Subtotal 120.00", then Total 360.00 with VAT 45.00, NHIL 7.50 and GETFund
  7.50 included, Cash 400.00, Change 40.00. The PDF/print view itself was not tried (no built assets on
  that site).
