# Consolidated Businesses: businesses as cost centres, and the monthly split

Frank, 18 Dec 2026: Consolidated Businesses is an ERPNext company of its own, beside CETECH Ghana.
Frank, 20 Dec 2026: it is the **shop company**. It owns the till and sells everything on the shared
shelves, to customers at the till and online. Seven businesses are companies of their own that supply
the shop (KingSales, FLAIROC, Matlao Supplier, Majestic Mane, DesignJenius, Fullfix, Cosmic
Electronics; see `../companies/`); their goods are the shop's stock and income. Two businesses stay
parts of Consolidated Businesses: Matlao WareHouse Sorter and Waterhouse Company. Each of those is a
cost centre. Profit and loss per business comes
from the cost centre ERPNext puts on every income and expense line. Cash and VAT are split once a
month by a draft Journal Entry (option A of 18 Dec; a tag required on every balance-sheet line was
dropped, because one till sale has a single cash line and a single VAT line).

`business_split.py` does both. Dry run unless `--apply`. Run it like the other scripts here: copy it
into the site's backend container and run it from the bench's `sites` folder (its docstring has the
commands).

## cost-centres

Makes, when missing, the group **Businesses** under the company's top cost centre, and under it:
Matlao WareHouse Sorter and Waterhouse Company. Staff add later
businesses by hand under **Businesses**; nothing else is needed for the split to include them. A cost
centre of one of those names somewhere else in the company is listed as differs (exit code 2) and left.

For a sale's lines to land on the right business, each item needs an Item Default for Consolidated
Businesses with its business as **Selling Cost Center**. Income on any other cost centre stays shared,
and the split says how much. The shop's income from the supplying companies' goods is such shared income:
it is the shop's own, and the cash and VAT of that part of a sale stay on the shared cost centre.

## split YYYY-MM

For each submitted sale of the month (Sales Invoice and POS Invoice ledger lines), each business's
share is its income on that sale over the sale's whole income. The sale's Cash, Bank and Tax lines on
a cost centre outside **Businesses** are divided by those shares, to the cent. The draft Journal Entry
"Business split YYYY-MM", dated the month's last day, moves those amounts from the shared cost centre
to each business's cost centre on the same accounts, so no account's balance changes. After the
Accounts lead submits it, the Balance Sheet filtered by a business's cost centre shows that business's
cash, bank and VAT.

Not moved: receivables from credit sales (a receivable line needs the customer and the invoice), stock,
and anything that is not from a sale. A month with an existing split (draft or submitted) is refused.
The script never submits.

Known limit: VAT is divided by income share, which is exact while every item carries the same tax.
Zero-rated or exempt items in a mixed sale would need the item-wise tax detail; refine before E-VAT.

## Tested

- `python -m unittest erpnext/consolidated/test_business_split.py`: the arithmetic (mixed sale,
  cents, shared income, returns, receivables and stock left, lines already on a business).
- Not yet run on a site. First run: dry run on staging, then `--apply` of `cost-centres` on staging,
  a mixed till sale, then `split` dry run and `--apply`, read the draft entry.
