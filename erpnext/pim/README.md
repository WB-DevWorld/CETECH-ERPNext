# ERPNext set-up that needs no answer from Frank (Lane 2, step 12.2)

The ERPNext settings for CETECH Ghana from the plan "CETECH Ghana: ERPNext Suite setup plan" (Claude Doc, 26 Nov 2026) that can be scripted before Frank's 78 answers arrive. The questions and their defaults are in `Claude outputs/lane2_erpnext_setup/01_78_QUESTIONS_FILL_IN.md` in the project folder; "Q" below is a question number there, "item" a line of the plan's list of 35 settings (its section 6), "B" a line of `Claude outputs/go_live_72h_2026-11-27/02_INPUTS_FROM_FRANK.md`.

Set-up records and settings only. Nothing here makes an Item, a price, a stock entry or a ledger entry, and nothing needs a TIN, an account number, a wallet number, a password or a person's name.

## The files

| File | What it does |
| --- | --- |
| `setup_settings.py` | The settings, as 31 steps in the groups of the question sheet (A tax, B selling, C payments, E stock and buying, F people and access, G books, H technical). Dry run unless `--apply` |
| `laptop_fixture.py` | Laptop only: makes a fresh site look like production in the parts the steps touch, so a fresh site can stand in for the copy. Refuses a site whose name does not end in `.localhost`, or one that holds an invoice or a ledger entry |
| `shop_company_skus.py` | Gives every item in a shop the SKU of the company that sells it there, WooCommerce and Medusa alike (the PIM's own codes, for good). Changes no code that is there and sends nothing. Dry run unless `--apply`; `--store` for one shop. Its own section is at the end |
| `pim_first.py` | Checks that a site is ready for the PIM to make the ERPNext Items, and switches it on with the shop cost centre rule. Dry run unless `--apply`. Its own section is at the end |
| `launch_products.py` | Loads chosen products from a prepared content file into the PIM, on Items that exist: families, details, categories, text, picture links, one offer of one stock unit and a listing. Drafts only; `--send` puts complete ones up for review. Dry run unless `--apply`. Its own section is at the end |
| `staging_picture_check.py` | Checks on staging, against the real staging Medusa, that pictures arrive as the PIM says: order, main picture, colours, a shop's own choice, Kept in the Shop, changed back. One practice product of its own (Items PICCHECK-RED and PICCHECK-BLUE), taken off sale at the end. Refuses a store not marked Staging. `--look` only reads; `--run <approver's login>` sends, on Frank's word each time. Passed 20 of 20 on 23 December 2026 |

## How to run

From the bench's `sites` folder, as plain Python (never through `bench console`):

```
../env/bin/python /path/to/setup_settings.py <site>                 # dry run: reads, says what would change
../env/bin/python /path/to/setup_settings.py <site> --apply         # writes, held steps left out
../env/bin/python /path/to/setup_settings.py <site> --apply --include-held
../env/bin/python /path/to/setup_settings.py <site> --group A,B     # only some groups (also --only A2,C4)
../env/bin/python /path/to/setup_settings.py --list                 # the steps, no site needed
```

- Each line says what was looked at, what was found and what happens: `already right`, `would change` (dry run), `changed`, `held`, `skipped` (with the reason) or `note`. The last line counts them.
- `--apply` writes everything in one go. If one step fails, the line says where and why and nothing from that run is kept.
- A second `--apply` changes nothing. A dry run after an `--apply` is the check that everything is as meant.
- Nothing printed carries a password, a key, a customer's details or an account number: a run of five or more digits in a name is shown as `...`.
- It does not change what a person has set differently: an account, template, rule or category that already exists with other values is reported as a `note` and left (Delivery Income with another Account Type, and a price list under the general list's earlier name, as `held`: see Held steps).
- Names the steps rely on, read on the copy of production on 4 Dec 2026, are at the top of `setup_settings.py`: company `CETECH Ghana`, till profile `Nmai Dzorn Branch`, customer `Walk in`, cost centre `Shared Operations`, card payments `Credit Card`, the sales tax templates `Exclusive - Ghana Standard Sales 2026` and `Inclusive - Ghana Standard Sales 2026`, the output tax accounts `Output VAT Payable`, `Output NHIL Payable`, `Output GETFund Payable`.

### Held steps

B2 (till prices tax-included, Q11) and E3 (purchase order and receipt before a supplier bill, Q55) were held up to 16 Dec 2026. Frank answered "yes to every default" of the 78 questions on 11 Dec 2026, which covers both, so they now run with the other steps. Like every step, they reach production only on Frank's word (`docs/plans/ERPNEXT_SETUP.md`).

A held step is written and tried, and a dry run shows what it would change, but `--apply` leaves it out unless `--include-held` is given. The plan says a setting that waits for Frank keeps its current value on the copy until he answers.

| Step | Held because |
| --- | --- |
| F2 (item 6) | ERPNext 16 sends each person, at their first sign-in after it is on, an email with the link that sets up their authenticator app. Production has no outgoing email account (item 34, waits for Q56), and the copy has email muted, so those people could not sign in. It needs outgoing email first, and each person's phone |
| G4 (item 9) | The plan switches it on at go-live, after the opening entries |

Two steps can also end in a **held** line of their own, on every run, with or without `--include-held`, because what they found is for a person to decide and the script never changes it: B3, when a price list "Wholesale" (the general list's earlier name) is on the site; B9, when Delivery Income exists with an Account Type other than Chargeable.

### The store app's set-up

The store app's go-live set-up (`erpnext/bridge/ghana_setup.py` in `cetech_commerce_bridge`) makes the same price list "B2B Users (before VAT)" and the same Delivery Income, Chargeable, in the same place. Either script may run first: the second finds the first's as already right and makes nothing twice. A price list "Wholesale" left from before is shown by the store app's set-up as **differs** (exit code 2).

## The steps

"Default" is the value the script sets: the plan's recommendation or the sheet's default. Undo is by hand on the record's own form unless said otherwise. "Delete" is possible only while nothing uses the record; otherwise tick Disabled.

### A. Registration and GRA (tax)

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| A1 | Q4, Q5 | Nothing: reads that there is no withholding-VAT category (7%) and no exemption certificate (Lower Deduction Certificate) | CETECH not named a withholding-VAT agent; no exemption | — |
| A2 | item 12 | Item tax template "Ghana Tax": adds NHIL 2.5% and GETFund 2.5% beside VAT 15% (used by no item today) | VAT 15, NHIL 2.5, GETFund 2.5, on the output tax accounts | Remove the two rows |
| A3 | item 12 | Item tax templates "Ghana Zero-rated" (the three taxes at 0%) and "Ghana Exempt" (the three marked not applicable). Given to no item | Made, unused | Delete both |
| A4 | item 13, Q20 | Tax categories Standard, Export, Exempt or relief | Made | Delete them |
| A5 | item 13, Q20 | Sales tax templates "Zero-rated - Ghana Sales 2026" (three rows at 0%, category Export) and "Exempt - Ghana Sales 2026" (no tax rows, category Exempt or relief); neither the default | Made, unused until a customer is marked Export or Exempt (Q20: "prepared, not used until needed") | Delete both |
| A6 | item 13, Q20 | Tax rules: a customer with category Export gets the zero-rated template, one with Exempt or relief the exempt one | Made | Delete the two rules |
| A7 | item 14 | Accounts WHT Payable - Goods, - Works, - Services, - Other (under Duties and Taxes) and eight withholding categories for income tax CETECH keeps back when it pays: goods 3%, works 5%, services 7.5% (each once a supplier passes GHS 2,000 in a year, then on the whole sum, on the net total), services by individuals 7.5%, rent residential 8%, rent commercial 15%, commission to agents 10%, directors' fees 20% (no threshold). Rates valid 1 Jan 2026 to 31 Dec 2027. Assigned to no supplier | As the plan's "Ghana rules rechecked" | Delete the eight categories, then the four accounts |

### B. Selling and prices

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| B1 | Q12, item 15 | The tax-added template "Exclusive - Ghana Standard Sales 2026" becomes the default, so desk sales get tax added | Yes | Untick Default on the template |
| B2 | Q11, item 19 | Till profile: Taxes and Charges = "Inclusive - Ghana Standard Sales 2026" (the till charges tax inside the shelf price) | Yes (same as B8) | Clear Taxes and Charges on the till profile |
| B3 | Q13, plan 7.1 | Price list "B2B Users (before VAT)" (since 18 Dec 2026 each selling list's name says whether its prices include VAT; a site that still has "B2B Users" is told to rename it with ERPNext's Rename, in a **held** line, and no second list is made), the general wholesale list, for selling, in GHS, with no prices in it. It carries the name of its customer group, as every wholesale group's list does; "Wholesale" is only the heading of the customer group tree (plan of 5 Dec 2026, section 7). Up to 6 Dec 2026 this step called the list "Wholesale": a list of that name on a site is left as it is, never renamed or removed, and shown in a **held** line with its prices counted, for Frank to decide | Made. The name "B2B Users" is the plan's recommendation; Frank has not confirmed it | Untick Enabled, or delete it while it holds no price |
| B4 | item 25 | Customer "Walk in": customer group Individual; the till profile's default customer = Walk in | As the plan | Clear the group; clear Customer on the till profile |
| B5 | item 26 | Selling Settings: default customer group Individual, default territory Ghana | As the plan | Clear both boxes |
| B6 | item 27 | Stock Settings: "Auto insert Item Price if missing" off, so no sale or purchase writes a price by itself | Off | Tick it again |
| B7 | item 35 | A naming rule: a Sales Invoice that is a return (credit note) is numbered `ACC-SRET-2026-00001` and on; every other invoice keeps `ACC-SINV-` | As the plan | Tick Disabled on the naming rule; returns then take `ACC-SINV-` again |
| B8 | Q17 (cashier part) | Till profile: cashiers may not change a rate or a discount | Off for both (already so on production) | Tick them |
| B9 | Q18, item 16, answer 43 | Accounts Delivery Income, Sales Zero-rated, Sales Exempt (under Direct Income). Delivery Income has ERPNext's Account Type **Chargeable** (Frank's answer 43, 5 Dec 2026), so ERPNext offers it when a delivery charge is added by hand to a Sales Order's taxes and charges; it changes no figure. A Delivery Income that exists with no Account Type is given Chargeable; one with another type is left as it is and shown in a **held** line for a person. Sales Zero-rated and Sales Exempt have no type | Made; Delivery Income as Chargeable | Delete while they hold no entry, or disable. For the type alone: clear Account Type on the account |

### C. Payments

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| C1 | Q21, Q23, Q24, Q25, Q27, item 16 | Accounts: Card Settlement Clearing and Paystack Clearing (Bank type, under Bank Accounts); Till Cash, Cash in Transit, Petty Cash (Cash type, under Cash In Hand); Gateway Charges and Cash Over/Short (under Indirect Expenses); Withholding Tax Credits and Withholding VAT Credit (under Tax Assets); CIT Payable and GSL Payable (under Duties and Taxes). No money is put in any of them | Made | Delete while they hold no entry, or disable |
| C2 | Q21, item 17 | Way to pay "Credit Card" posts to Card Settlement Clearing (it has no account today) | As the plan | Remove the account row on Credit Card |
| C3 | item 17 | Ways to pay with no account for the company that were never used are switched off. On production: Bank Draft, Cheque, Wire Transfer. Cash, Mobile Money, Credit Card and anything with an account or a use are kept | As the plan ("unused modes disabled") | Tick Enabled again |
| C4 | item 20, B10, Q28 (part) | Till profile takes Cash (still the default), Mobile Money and Credit Card; refunds allowed back on each | B10's default: Cash, Mobile Money, Card; Q28: the refund goes back the way the customer paid | Remove the two rows; untick "Allow in returns" |

### E. Stock and buying

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| E1 | Q47 | Accounts Import Duty, Freight Inwards, Clearing Charges, Inland Transport (under Stock Expenses, type "Expenses Included In Valuation"), for import costs added to stock | Duty, freight, clearing, inland transport | Delete while they hold no entry, or disable |
| E2 | Q50, item 21 | Till profile write-off of small change: account Write Off (was Cost of Goods Sold), cost centre Shared Operations (was Hardware Shop), limit GHS 0.50 (was 1) | GHS 0.50 | Set the three back |
| E3 | Q55, item 30 | Buying Settings: a purchase order is needed before a receipt or bill, and a receipt before a bill | Yes / Yes | Set both back to No |
| E4 | Q49 | An approval rule: a purchase order above GHS 5,000 can be submitted only by the approver. Needs `--purchase-approver <login>` (Frank's); without it the step is skipped | Frank, above GHS 5,000 | Delete the Authorization Rule |

### F. People and access

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| F1 | Q53 | Nothing: counts the enabled logins holding System Manager (4 on the copy) | Keep two: Frank and one service account. Removing the others needs the two logins named | — |
| F2 | item 6 | **Held.** Two-step sign-in (authenticator app) on, for the roles System Manager, Accounts Manager and Sales Manager; issuer name "CETECH ERPNext" | On | Untick Enable Two Factor Auth in System Settings and on the three roles |

### G. Books and periods

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| G1 | item 2 | Account Sales Discounts (under Direct Income), and the company's "Default Payment Discount Account" = Sales Discounts (was Cash) | As the plan | Set the company box back; delete or disable the account |
| G2 | Q66, item 3 | Currencies USD and CNY enabled (already so on production); account Unrealised Exchange Gain/Loss (under Indirect Expenses) as the company's unrealised exchange gain/loss account | USD and CNY | Clear the company box; delete or disable the account |
| G3 | item 8 | Accounts Settings: the same supplier bill number cannot be entered twice for one supplier | On | Untick |
| G4 | item 9 | **Held.** Accounts Settings: immutable ledger on (a cancelled entry is reversed on the day of cancelling, so a closed month's figures never change) | On at go-live | Untick |

### H. Technical

| Step | Q / item | What it sets | Default | How to undo |
| --- | --- | --- | --- | --- |
| H1 | item 4 | System Settings: time zone Africa/Accra (was Etc/UTC; Ghana keeps UTC all year, so no time moves) | Africa/Accra | Set back to Etc/UTC |

## Left out, and why

Questions the sheet lists as needing no answer, which this script does not set:

| Q | Why not here |
| --- | --- |
| 16 | The rule (an Item's shop follows its Item Group) needs the Item Group to shop list, which follows Q15, and it is carried on Item defaults |
| 17 (supervisor part) | "Supervisor up to 10%" needs to know who the supervisor is (role or login); the cashier part is B8 |
| 18 (rest) | Putting delivery on the invoice is store-app work; the account is B9 |
| 28 (approval part) | "The supervisor approves" has no ERPNext switch without knowing who the supervisor is |
| 42, 62 | Opening stock costs and opening balances are stock and ledger entries (Phase 6) |
| 46 | Reorder levels are rows on Items |
| 57 | Credit-note approval needs the Accounts lead (Q54, no default) and a workflow on returns that would also reach till refunds |
| 61 | Sets nothing now: it is the date of the opening entries, and ERPNext makes the 2027 financial year itself a week before 2026 ends |
| 65 | ERPNext 16 refuses an accounting period that ends after today, and a new period is closed for every document type as it is made. So the monthly lock is a month-end step after each VAT return (Q64), not a setting to make now |
| 67 | No setting: ERPNext's bank statement import takes CSV as it is |
| 71 | The receipt layout is rebuilt with the E-VAT fields (item 22, waits for GRA); the paper width alone sets nothing |
| 6–10, 27, 31, 34, 35, 37, 40, 48, 58–60, 63, 64, 68–70, 72–78 | Set nothing in ERPNext now (the sheet's own list): routines, GRA's reply, store-app work, or later. 27's two accounts are in C1 |

Plan items not scripted: 1 (TIN, Q2), 5 and 10 (rounding, waits for GRA's sheet), 7 (backups, server access), 11 (see Q65 above), 16 in part (SSNIT Tier 1/2/3 Payable: payroll is later, Q58, and Tier 3 depends on Q59; production already has SSNIT Payable and PAYE Payable), 17 in part (Mobile Money for other networks, Q22), 18 and 29 (already right), 22 (receipt format), 23 (cashiers, Q52), 24 (closing the open till session is a staff action), 28 and 33 (Q51, four names), 30 (Q55, held as E3), 31 (Q15), 32 (stock), 34 (mailbox, Q56).

## Tried

On 4 Dec 2026, on the laptop, in containers of their own on the image the PIM site runs (Frappe 16.60.2, ERPNext 16.60.0, HRMS 16.60.0):

- **A fresh site**: set-up wizard for CETECH Ghana (abbreviation CETECH, GHS, Ghana, time zone Etc/UTC), then `laptop_fixture.py`. Dry run: 64 changes would be made, 11 already right, 9 held, 1 skipped (E4), 1 note (F1). `--apply`: 64 made. `--apply` again: 0. Then `--apply --include-held --purchase-approver Administrator`: 10 more; again: 0. Checked afterwards, writing nothing: a new return invoice is named `ACC-SRET-2026-00001` and a sale `ACC-SINV-2026-00001`; the tax rules pick the zero-rated and exempt templates; the default sales template is the tax-added one; "WHT Goods 3%" gives 3% from GHS 2,000 on 4 Dec 2026 and is on no supplier; the till takes Cash, Mobile Money and Credit Card with refunds; no Item, price, stock or ledger entry exists.
- **A throwaway copy of the real site** (the database of the backup of the PIM site taken on 4 Dec 2026 at 13:01, before the 0.20.1 upgrade), restored with the scheduler paused and email muted first: dry run only. The same 64, 11, 9, 1, 1 as the fresh site, line for line, apart from the count of administrators (4). Nothing was written. The copy was dropped afterwards.

On 6 Dec 2026, on the laptop, after the list became "B2B Users" and Delivery Income became Chargeable, each time on a fresh site with the set-up wizard for CETECH Ghana and `laptop_fixture.py`, together with the store app's set-up from its branch `cb/wholesale-names`:

- **The PIM's set-up first** (Frappe 16.52.0, ERPNext 16.51.1): the same numbers as on 4 Dec. Dry run 64, 11, 9, 1, 1; `--apply` 64 made; again 0; `--include-held` 10 more; again 0. Then the store app's set-up made 17 and found the price list B2B Users and Delivery Income already there; its second run made nothing. A dry run of this script afterwards: 0 changes.
- **The store app's set-up first** (Frappe 16.60.2, ERPNext 16.60.0): it made 19. Then this script: 62 would be made, B3 and Delivery Income already right; `--apply` 62 made; again 0. The store app's dry run afterwards: nothing to make, exit code 0. Delivery Income was Chargeable, Sales Zero-rated and Sales Exempt had no Account Type.
- **Delivery Income with no Account Type** (set so by hand on the 16.52 site): dry run "would change", `--apply` "changed", again "already right".
- **Delivery Income with another Account Type** (Income Account): dry run and `--apply` both "held", nothing changed, the type stayed; the store app's set-up shows it as differs, exit code 2.
- **A price list "Wholesale" on the site**: B3 says "held" on the dry run and on each `--apply`, and changes nothing; the store app's set-up shows it as differs, exit code 2. The list stayed as it was, and no Item, price, stock or ledger entry was made by either script.

The outputs are kept outside the repository, in `Claude outputs/lanes_2026-12-06/evidence_names/`.

## Loading prepared products (`launch_products.py`)

For products whose words and facts were prepared outside the PIM, first used for the 26 December 2026 launch. The content file is business data and stays out of this repository. It is one JSON object:

| Key | Holds |
| --- | --- |
| `attribute_group` | `[code, name]` of the group new details go in |
| `attributes` | `code`, `name`, `type` (Text, Long Text, Integer, Decimal, Boolean, URL, Select, Measurement), `units`, `options` as `[code, label]` pairs |
| `families` | `code`, `name`, `attributes` as `{attribute, required}`, with `variant: 1` on what its versions differ by |
| `categories` | `code`, `name`, `parent`, `is_group` |
| `products` | `item` (Item code), `name`, `title`, `short_description`, `long_description` (HTML), `key_features` (optional: plain lines, in their order, which become the PIM's Benefits), `family`, `category`, `brand`, `manufacturer_model`, `offer`, `details`, `pictures` (https addresses, the first is the main one), `verdict` (`ready` or anything else), `note` (the open question); for a product in sizes or kinds also `versions` |

- An Item that already has a product is left alone, so a second run makes nothing twice.
- `--refresh` (without `--surface` or `--send`) brings products that are loaded already up to date with a changed content file: name, title, descriptions, key features and details. It makes no product. It leaves alone, and names, a product that is approved, one in sizes or kinds, one a person has changed since it was loaded, and one not marked `ready`. A product that waits for review is taken back, changed and sent for review again, so it stays unapproved. Dry run unless `--apply`; a second run changes nothing.
- `versions` is one `{item, values}` for each Item of a product in sizes or kinds, and `values` says everything its family differs by. The product's own `item` is then only its name in the file. If one version can't be loaded, or some are in the PIM already, the whole product is left out and the run says why.
- `required` details hold a product back: with `--send`, one that lacks a required detail, or whose `verdict` is not `ready`, stays a draft and the run says why (its `note`).
- The run also names an Item with no price in its own unit, no shop or no Owning business, because a shop would get no price or the sale would land on no shop.
- Approval is always a person's. Undo: delete the draft products in the PIM. The families, details, categories and brands may stay.

Tried on 23 Dec 2026 on a throwaway site (ERPNext 16.60.0, PIM 0.28.0) with made-up Items: 28 products loaded and sent, a second run made nothing, products lacking a required detail stayed drafts, and a second person could approve everything that was sent and prepare it for a shop.

Tried again on 24 Dec 2026 with PIM 0.30.0 and versions: 4 products with 14 Items between them loaded and sent for review, each version with its own label, offer and listing; a second run made nothing. Tests: `python -m unittest erpnext/pim/test_launch_products.py`.

Tried on 26 Dec 2026 with PIM 0.39.1 on a throwaway site: `--refresh` brought 29 waiting products up to date and a second run changed nothing; an approved product and one changed by a person were left alone; a detail taken out of the file was taken off the product. Then 38 products, 4 of them in sizes, were loaded, approved by a second person and prepared for a shop. No store app was on that site.

## Pictures from our own files instead of a server that is gone (`item_pictures.py`)

`item_pictures.py <site> <list.csv> <folder> --instead-of <text>` (dry run unless `--apply --kept <old.csv>`) gives Items a picture from the site's own public files. The list has `item_code` and `file`; the pictures were fetched and matched beforehand, and neither the list nor the pictures are kept in this repository. Only an Item with no picture, or with one at the address named by `--instead-of`, is changed; a file that several Items share is kept once; no Item is saved, so nothing goes to a shop. `--take-back <old.csv>` gives each Item its old address again. Take a backup first. Tests: `python -m unittest erpnext/pim/test_item_pictures.py`.

## Tidying Items brought in from elsewhere (`item_corrections.py`)

`item_corrections.py <site> <list.csv>` (dry run unless `--apply`) writes what was decided for Items after they were brought in: Item Group, brand, active or disabled, and a first price. The list is business data and stays out of this repository. Its columns are `item_code` and any of `item_group`, `brand`, `status`, `price`; an empty cell changes nothing.

- A group somebody chose, a brand that is set and a price that is there are never overwritten. A price that differs is listed.
- `item_group` may be a path; the last level that exists on the site is used. No group is made. Missing brands are made.
- A variant of a disabled template can't be made active on its own: list the template as `active` too.
- `--created-from "YYYY-MM-DD HH:MM"` leaves every older Item alone. `--price-list` is needed when the list has prices.
- It writes 50 Items at a time. If one fails, the run stops and says how many were written; run it again to go on.

Tried on 23 Dec 2026 on a throwaway site (ERPNext 16.60.0) with 68 lines: 63 groups, 63 brands, 3 disabled Items made active and 2 prices written; a second run wrote nothing; variants kept their own names and descriptions when their template was saved; an Item older than the moment given was left alone; a line made to fail as the 56th stopped the run with the first 50 kept. Tests: `python -m unittest erpnext/pim/test_item_corrections.py`.

## PIM first

Frank, 22 Dec 2026: products start in the PIM, which makes the ERPNext Item with its shop's cost centre, and the rule "Every Item Needs a Shop or Business Cost Centre" is on. `pim_first.py <site> --unit <stock unit> --owner "<company>"` (dry run unless `--apply`) sets PIM Settings for that, and refuses while an enabled Item has no shop that counts, or the unit, item group or owner for new Items is missing. It writes PIM Settings only. "Editors Too" is shown, never changed. `--off --apply` switches both off again.

Order on a site: PIM 0.27.0 or later; backup; `../receipts/receipt_templates.py` where Items have no "Owning business" box yet (it also adds four receipt designs, which no till uses until one is chosen on it); `../companies/item_shops.py` until it ends with 0 Items without a shop; this script, dry run then `--apply`; a second run says 0 changes. Then make one trial product as a draft and look at its Items.

Tried on a throwaway site with PIM 0.29.1, 23 Dec 2026: refused with no unit, no owner and an unknown unit; 4 changes written; a second run 0; switched off again; refused, with nothing written, once one Item had no shop. Tests: `python -m unittest erpnext/pim/test_pim_first.py`.

Rehearsed on a copy of production with PIM 0.30.0, 24 Dec 2026: 1,031 Items got a shop, 0 left without, 4 settings changed, both repeats 0; Items, a template and draft sales could be saved with the rule on, and a new Item without a shop was refused.

Undo, in this order, each only as far as needed:

1. `pim_first.py <site> --off --apply`: the PIM makes no more Items and the rule stops refusing. This alone brings back the way of working from before. Items the PIM made stay. The unit and owner it filled in stay in PIM Settings, unused.
2. The shops on Items may stay: they only say which shop earns a sale. A wrong one is corrected with `../companies/item_shops.py` and the `replaces` column. To take them all away, restore the backup, and only before anything else was recorded.
3. The "Owning business" box: Customize Form, Item, delete the field Owning business. The PIM writes it only where it is there, but `item_shops.py`, `item_owners.py`, the by-business receipt and the supply between companies need it, so take it out only if none of them is used.
4. The receipt designs: first check that no till (POS Profile, Print Format) names one, then delete or disable the Print Formats "Shop receipt", "Shop receipt, by business" and their "(POS Invoice)" twins.

## A SKU for each company, for the products that are there already

The owner, 31 Dec 2026: the PIM SKU tells apart the same item sold by different companies, on the same or on different storefronts. The PIM gives a company its SKU at the press General details are done, and then only to the owner of the goods. `shop_company_skus.py <site>` fills in the rest: for each shop, each version whose listing is on and was approved once gets the SKU of the company that sells there. Who sells is read from the store connections. A code that a person switched off stays off and is listed.

A code is given for good, so read the dry run first: it names each shop, its company and the numbers. There is no undo, and none is needed, because a code that nobody sends changes nothing. A second run gives 0. With a PIM that keeps a code for each pack too (after 0.44.0) the packs of these versions get theirs in the same run, also where the version had its code already; with 0.44.0 and older only the single piece has one, so run it once more after the upgrade.

Tried on a throwaway site with PIM 0.44.0 and store app 0.39.0, 31 Dec 2026: two companies on one store, 3 codes given, a second run 0. Tests: `python -m unittest erpnext/pim/test_shop_company_skus.py`.
