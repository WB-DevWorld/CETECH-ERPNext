# ERPNext configuration as code

Moved here on 16 Dec 2026 from `cetech_pim/dev/erpnext_setup` (now `pim/`) and `cetech_commerce_bridge/dev/go_live` (now `bridge/`). Each folder's README says what its script sets and in what order. Both scripts are a dry run unless given `--apply`, and both are run after the last catch-up from production, on the owner's word.

`tax/` (18 Dec 2026): Ghana sales tax for any named company and its VAT switch (`company_tax.py`, dry run unless `--apply`).

`companies/` (20 Dec 2026, ADR-0011): the seven businesses that supply the shop company Consolidated Businesses, as companies of their own, with the inter-company customer and suppliers (`business_companies.py`, dry run unless `--apply`). `consolidated/`: the two businesses that stay cost centres of the shop, and the monthly split.

`receipts/` (20 Dec 2026): the till receipts the shop can choose, "Shop receipt" and "Shop receipt, by business", and the Item field Owning business (`receipt_templates.py`, dry run unless `--apply`). And the paper that goes with a parcel, without prices, with the name, the address and the bus station (`parcel_paper.py`, 28 Dec 2026).

`buying/` (26 Dec 2026): what buying needs before the first purchase: automatic re-order and re-order levels from a list, a warehouse for goods that wait to be checked and one for goods damaged on arrival, the supplier for cash purchases at the market, the units Piece, Pack, Carton and Pallet, and the check of goods received (`buying_setup.py`, dry run unless `--apply`). Its README says what ERPNext then does and refuses, as the journeys walked it.

`staff/` (26 Dec 2026): the first page a person meets after signing in with name and password. Sales, buying and stock staff land on the Desktop, a page of app tiles; `first_pages.py` gives their roles the Home Page that lists their work, Orders and Shops, and till staff the till (dry run unless `--apply`, with a way back; the dry run lists by login whoever holds roles that lead to two pages). Its README has what each role was seen to land on, the rule ERPNext follows, and what is the store app's to mend.
