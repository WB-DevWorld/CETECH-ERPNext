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

Default abbreviations: KingSales KS, FLAIROC FLR, Matlao Supplier MTS, Majestic Mane MJM, DesignJenius
DJ, Fullfix FFX, Cosmic Electronics CEL. They become part of every account, warehouse and cost centre
name ("Stores - KS") and cannot be changed later without renaming, so change them with `--businesses`
before the first `--apply` if others are wanted.

Order on a site, after a backup:

1. `business_companies.py <site>` (dry run), then `--apply`.
2. `../tax/company_tax.py <site> --company "<name>"` for each new company, then `--apply`; add
   `--vat off` for a company that is not VAT-registered.
3. `../consolidated/business_split.py <site> cost-centres`, then `--apply`.

## How a business supplies the shop

1. In the business's company: a Sales Invoice to the customer "Consolidated Businesses" with Update
   Stock ticked, priced from "Shop transfer (before VAT)": the shop's retail price before VAT less the company's shop
commission (3% to start). Filling that price list from the retail prices is still to be built. The goods leave the business's warehouse.
2. On that invoice: Create, Inter Company Purchase Invoice. ERPNext fills the shop's Purchase Invoice
   from the business's supplier; the shop receives the goods into its shelf warehouse.
3. Unsold goods back: a return (credit note) in the business and the matching debit note in the shop.
4. Payment: a Payment Entry in the shop to the business's supplier, and the receipt in the business.
   A settlement run that drafts these weekly is still to be built.

## Tested

- `python -m unittest erpnext/companies/test_business_companies.py`: the decisions (what to make, what
  is right, abbreviation clashes, options).
