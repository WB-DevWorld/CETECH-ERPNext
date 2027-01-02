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

1. the field **Owning business** on Item (the supplying company; the PIM is to fill it). It limits nobody: a
   login kept to one company still finds and sells the item, whoever owns it. A field made before 2 Jan 2027
   hid such items; running the script with `--apply` puts it right, and a second run changes nothing. Lines of an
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

# The paper that goes with a parcel

From 28 Dec 2026: "Parcel paper", a Print Format for Delivery Notes. ERPNext's own designs (Classic, Modern,
Bordered) print the address of whoever paid. Where a customer sends a parcel to somebody else, neither that
person's name nor their address stands on the paper, and nothing on it says which delivery the customer chose
or what they wrote beside it. This one prints:

- **To:** who gets the goods, the address and the phone number, and whose number it is when it is the buyer's;
- **How it goes** and **The customer wrote**, from the shop's order (the store app's record). For a bus station
  that nobody wrote down it says to phone the customer before the parcel leaves;
- the goods with a box to tick, **without prices**, because the parcel may be a gift;
- for a bus, lines for the car number, the driver's name and phone; otherwise name, signature, day and time.

From 31 Dec 2026, an order that the customer collects, whole or in part:

- goods that the customer collects are headed **The customer collects this**, with the name, the phone number and
  the place, and without an address, so that nobody sends them out;
- where one part is collected and the rest delivered, each paper says that it is one part of the order and what
  happens to the other. The parcel that is delivered names only its own delivery. This reads the words that the
  store app writes on each line of the Sales Order from 0.38.1 on (Additional Notes). A Delivery Note with goods
  of both parts, and an order from before, print everything the customer chose, as they did.

Where the address on the Delivery Note is not the one on the shop's order, the paper names both. An address
that staff wrote after the order wins. An older address that ERPNext took over does not: then the shop's
order is printed large. It works for every Delivery Note: without a shop's order it prints what ERPNext knows.

`parcel_paper.py` puts it on a site (dry run unless `--apply`; copy it, `parcel_paper.html` and
`receipt_templates.py` into the container together). Staff then choose it beside Print Format; with
`--first` it opens first, and the dry run names the design that opens first today, which is the way back.
It needs no new version of an app: it reads fields that the store app has had since before 0.37.3.

If the letter head of the site is one of ERPNext's "Company Letterhead" designs and the company's address,
phone or logo is not filled in, ERPNext shows a message about company details before it prints. Filling them
in ends it; the paper itself has no letter head.

Tested: `python -m unittest erpnext/receipts/test_parcel_paper.py`; and on the WooCommerce practice site,
28 Dec 2026, chosen and looked at as a storekeeper for five kinds of parcels: for the buyer, for somebody
else, without a street, with an older address taken over, with an address changed after the order; and on
31 Dec 2026 the two papers of an order that goes both ways and that of one collected whole. Not tried:
ERPNext's own PDF of it, and staging.
