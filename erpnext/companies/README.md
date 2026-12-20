# The businesses that supply the shop

Frank, 20 Dec 2026 (ADR-0011): Consolidated Businesses is the shop company and sells everything at the
till and online. KingSales, FLAIROC, Matlao Supplier, Majestic Mane, DesignJenius, Fullfix and Cosmic
Electronics are companies of their own that supply it. Matlao WareHouse Sorter and Waterhouse Company
stay cost centres of the shop (`../consolidated/`).

`business_companies.py` makes, when missing: the seven companies (GHS, Ghana, a copy of the shop's
chart of accounts), the price list "Shop transfer (before VAT)", the "Internal" customer and supplier
groups, one internal Customer for the shop allowed to trade with every business, and one internal
Supplier per business (and one for CETECH Ghana, which exists and keeps its own till) allowed to
trade with the shop. Dry run unless `--apply`; a second run changes
nothing; it never renames or removes. It also adds "Shop commission %" to the Company form and puts 3
on each supplying company that has none (Frank, 20 Dec 2026); staff change it there later. The docstring has the commands and options.

Abbreviations (Frank, 20 Dec 2026): KingSales KINGSALES, FLAIROC FLAIROC, Matlao Supplier MATSUP,
Majestic Mane MAJESTIC, DesignJenius DESIGNJ, Fullfix FULLFIX, Cosmic Electronics COSMIC. They become
part of every account, warehouse and cost centre name ("Stores - KINGSALES") and cannot be changed
later without renaming; `--businesses` overrides them before the first `--apply`.

Order on a site, after a backup:

1. `business_companies.py <site>` (dry run), then `--apply`.
2. `../tax/company_tax.py <site> --company "<name>"` for each new company, then `--apply`. Frank, 20
   Dec 2026: every company starts VAT-registered; `--vat off` and `--vat on` switch one company later.
   Placeholder TINs (C0000000001 to C0000000007) are put on the seven when their Tax ID is empty;
   replace each with the real TIN on the Company form before production, because receipts print it.
3. `../consolidated/business_split.py <site> cost-centres`, then `--apply`.

## How a business supplies the shop

1. In the business's company: a Sales Invoice to the customer "Consolidated Businesses" with Update
   Stock ticked, the "Exclusive - Ghana Standard Sales 2026" taxes when the business is VAT-registered, priced from "Shop transfer (before VAT)": the shop's retail price before VAT less the company's shop
commission (3% to start). Filling that price list from the retail prices is still to be built. The goods leave the business's warehouse.
2. On that invoice: Create, Inter Company Purchase Invoice. ERPNext fills the shop's Purchase Invoice
   from the business's supplier; the shop receives the goods into its shelf warehouse.
3. Unsold goods back: a return (credit note) in the business and the matching debit note in the shop.
4. Payment: a Payment Entry in the shop to the business's supplier, and the receipt in the business.
   A settlement run that drafts these weekly is still to be built.

## Known gap: input VAT on the shop's side

Tried on a throwaway ERPNext 16.67 site (20 Dec 2026): KingSales' invoice to the shop carried VAT, NHIL
and GETFund (net 388.00, tax 77.60), but ERPNext's "Make Inter Company Purchase Invoice" brought no tax
rows into the shop's Purchase Invoice (388.00, not 466.00), because no company has a purchase tax
template with input VAT accounts yet (`company_tax.py` only reports purchase templates). Until that
step exists, the Accounts lead adds the input tax rows by hand and checks both totals match. Next step:
input VAT, NHIL and GETFund accounts and a purchase template per company, and rounding switched off on
inter-company invoices so both sides agree to the cent.

## Tested

- `python -m unittest erpnext/companies/test_business_companies.py`: the decisions (what to make, what
  is right, abbreviation clashes, options).
- Throwaway ERPNext 16.67 site with CETECH Ghana and Consolidated Businesses, 20 Dec 2026: dry run 28
  changes; `--apply` made them; a second dry run 0 changes, 29 right. Then a KingSales Sales Invoice to
  the shop (stock out of its Stores; that run used the first abbreviations, KS), the Inter Company Purchase Invoice (stock into Stores - CB), and
  a mixed till sale in the shop (a KingSales tin and a Matlao WareHouse Sorter box, GHS 360 tax
  included, cash 400, change 40) all submitted.
