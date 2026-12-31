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
on each supplying company that has none (Frank, 20 Dec 2026); staff change it there later. A new company's default bank and cash account is the shop's own choice, never one that somebody else holds ("... held by ..."), which ERPNext alone may take. `--no-tax-id` leaves the placeholder Tax ID out: use it on production. The docstring has the commands and options.

Abbreviations (Frank, 20 Dec 2026): KingSales KINGSALES, FLAIROC FLAIROC, Matlao Supplier MATSUP,
Majestic Mane MAJESTIC, DesignJenius DESIGNJ, Fullfix FULLFIX, Cosmic Electronics COSMIC. They become
part of every account, warehouse and cost centre name ("Stores - KINGSALES") and cannot be changed
later without renaming; `--businesses` overrides them before the first `--apply`.

Order on a site, after a backup:

1. `business_companies.py <site>` (dry run), then `--apply`. Where the site already has an ordinary Supplier (or Customer) with a company's name, the dry run lists it as DIFFERS; `--apply --adopt` turns it into that company's internal Supplier (group Internal, allowed to trade with the shop), keeping its Item Supplier rows. Every internal Supplier is also allowed a Purchase Invoice without a Purchase Order and without a Purchase Receipt (the shop's Inter Company Purchase Invoice comes straight from the business's Sales Invoice; staging and production's Buying Settings require both, which blocked it in the rehearsal of 20 Dec 2026). Outside suppliers still need them. Staging and production have Suppliers KingSales and Fullfix made by staff in November 2026 (found in the staging rehearsal of 20 Dec 2026, which stopped on the name clash).
2. `../tax/company_tax.py <site> --company "<name>"` for each new company, then `--apply`. Frank, 20
   Dec 2026: every company starts VAT-registered; `--vat off` and `--vat on` switch one company later.
   Placeholder TINs (C0000000001 to C0000000007) are put on the seven when their Tax ID is empty;
   replace each with the real TIN on the Company form before production, because receipts print it.
3. `../consolidated/business_split.py <site> cost-centres`, then `--apply`.
4. `item_owners.py <site>`, then `--apply`: owners and Item Defaults (shop's own and other businesses' goods first, with `--owner`). Saving a template Item no longer copies the template onto its variants (`dont_update_variants`): before this fix, the staging rehearsal of 20 Dec 2026 saw 370 variants changed that way.
5. `fiscal_year.py <site>`, then `--apply`: the 2026 and 2027 financial years for every company.
6. `transfer_prices.py <site>` (dry run), then `--apply`, once the items have their Owning business
   and the shop's retail prices are in; run again after any change of retail price or commission.
7. `copy_accounts.py <site> --to "Consolidated Businesses"` (dry run), then `--apply`: every account
   CETECH Ghana has that the shop lacks (MTN Mobile Money, Card Settlement Clearing, Paystack Clearing,
   Till Cash, Petty Cash, Gateway Charges, withholding tax ...), same name, type and group (Frank, 21 Dec
   2026: "create all the financial accounts needed"). A real bank account of CETECH Ghana is left out:
   the shop gets its own when it has one. Can be run for any company. Tests: `test_copy_accounts.py`.
8. `shop_till.py <site>` (dry run), then `--apply`: the shop's till, "Consolidated Businesses Till" (Frank, 21 Dec 2026; made by hand on staging the same day, so a run there only checks it).
   Made from the shop company's own warehouse, cost centre and write-off account, with "Standard Selling
   (incl. VAT)", the shop's Inclusive tax template, the payment methods of "Nmai Dzorn Branch", the
   "Shop receipt" print format and Sales Channel "Shop till" where they exist. A payment method with no
   account for the shop gets the shop's account of the same name (from step 7), else stops the run. Staff add the
   cashiers on the till. Copy `till_change.py` beside it: it takes the till's cash account from there. Tests: `python -m unittest erpnext/companies/test_shop_till.py`.
9. `till_change.py <site>` (dry run), then `--apply`: fills the empty Account for Change Amount of each till in use with
   the account its Cash goes to. Without it ERPNext's till screen starts from the cash account of the login's default
   company: at a till of another company the change is then never taken out of cash in the books (25 paid with a note of 30
   stands as 30 in cash; found by selling on the screen, 27 Dec 2026), and the cashier reads "Account for Change Amount: ...
   did not match any results" on every new sale. It also counts the submitted till sales whose change was booked that way,
   and changes none of them; `--sales` names them, for accounts only. The drawer and the count at closing are right in any
   case. The store app after 0.34.0 puts such a sale right by itself. Tests: `test_till_change.py`.

## Item owners and defaults

Frank, 20 Dec 2026: every Item copied from the old production belongs to CETECH Ghana. `item_owners.py <site>` (dry run unless `--apply`) gives each enabled Item with no Owning business the owner named (`--owner`, default CETECH Ghana); an owner already set is never changed. It then adds or completes, never overwrites, two Item Defaults rows: one for the owner (Default Warehouse "Stores - <abbr>") and, unless the owner is the shop, one for the shop (Default Warehouse "Stores - CB", Default Supplier the owner's internal Supplier). No cost centre, price, stock or account is touched. Order: first mark the shop's own goods (Matlao WareHouse Sorter, Waterhouse Company) and other businesses' goods, for example `--owner "Consolidated Businesses" --only <codes> --apply` or `--item-group`, then run it plain for the rest, which become CETECH Ghana's. Run it again after new Items are made. Tried on the throwaway site, 20 Dec 2026: 3 Items, 1 owner set, 6 rows added, a second run 0. Tests: `python -m unittest erpnext/companies/test_item_owners.py`.

## Shops of Items that have none

Frank, 22 Dec 2026: the PIM Settings rule "Every Item Needs a Shop or Business Cost Centre" is to be on, staging first, once every Item has one. `item_shops.py <site> <list.csv>` (dry run unless `--apply`) reads a list checked by a person (`item_code,shop,replaces`; keep it out of this repository) and gives each enabled Item with no shop the one chosen, as Selling Cost Center on its owner's Item Defaults row. A template's shop goes to its variants too. A shop already set is kept, unless the line names it under `replaces`. An Item owned by another company gets that company's own Default Cost Center. It ends by listing every enabled Item still without a shop: switch the rule on only when that is 0. Tried on the throwaway site, 22 Dec 2026: a template with 2 variants, 1 single Item and 1 of another company filled, 1 kept; a second run wrote 0; a correction changed the 3 it named; an unknown shop was refused with nothing written; the variants kept their own descriptions. Tests: `python -m unittest erpnext/companies/test_item_shops.py`.

## Weekly settlement and returns: tried

Throwaway site, 20 Dec 2026: FLAIROC invoiced the shop 2 tins (200.00 + 40.00 VAT = 240.00), the shop's Inter Company Purchase Invoice 240.00; one tin back (credit note and debit note, -120.00 each). The statement showed both books at 120.00 and `--apply` made the two drafts (shop pays 120.00, FLAIROC receives 120.00, each allocated to the invoice and its return); submitted, both invoices were paid off; a second run made nothing. `returns.py` refused a quantity above what was left and made matching drafts (-120.00 each). Where FLAIROC had no sales VAT set up but the shop booked input VAT, the statement listed the 20.00 difference and made no draft. Tests: `test_settlement.py`, `test_returns.py`.

## Financial year

Frank, 20 Dec 2026: every company keeps a calendar financial year, 1 January to 31 December, and the new set-up starts on 1 January 2027 (rehearsal on staging 21 to 30 December, close and stock count 31 December, opening stock and balances 1 January, tills open 2 January). `fiscal_year.py <site>` (dry run unless `--apply`; `--years 2026,2027` by default) makes each year's Fiscal Year when missing, with no company list so that every company, including later ones, uses it; adds missing companies where a year lists some; and lists, without making anything, a year that overlaps other dates. The accountant should confirm that no company has a different year agreed with GRA. Tried on the throwaway site, 20 Dec 2026: 2026 right, 2027 made, a second run 0. Tests: `python -m unittest erpnext/companies/test_fiscal_year.py`.

## Transfer prices

`transfer_prices.py` sets each item's price on "Shop transfer (before VAT)" for every item whose
Owning business is a company other than the shop: the price on the shop's retail list ("Standard
Selling (incl. VAT)") divided by 1.20 while the shop's VAT is on, less that company's Shop commission
%, to the cent. A GHS 240 tin at 3% is 200.00 before VAT, so 194.00. Items with an owner but no retail
price, and owners with no commission, are listed and left (exit code 2). Prices already right are left;
the list is worked out, so staff change the retail price or the commission and run it again, never type
transfer prices by hand. `--retail` and `--retail-before-vat` name another list.

## Prices from the landed cost

Frank, 25 Dec 2026: every product of CETECH Ghana is priced by one rule: landed cost, plus 30% of it, plus 20% tax on that (cost x 1.56), in GHS. The rule itself is in the PIM (decision D71, module ItemProduct Pricing). `cost_prices.py <site> --out <list.csv>` (dry run unless `--apply`) sets the business's Pricing Policy, checks that its sales tax template adds up to 20%, works every Item out and writes a list with each price before and after. `--only <list.csv>` limits the worked-back costs and the prices put on to the Items of a list, for goods that go on sale in groups.

- No price changes unless `--put-on` (now) or `--follow` (now and from then on) is given. `--keep <list.csv>` names Items whose price a person decided: they are never changed.
- An Item without a cost gets no price; it is counted under "No cost". `--work-back` notes the cost that today's price comes from, marked as worked back. It is no real cost and still counts as an estimate.
- The list holds costs and margins. Keep it out of this repository and off public places.
- Undo: ERPNext's Price History (PIM) has every old price; the policy can be taken out of use with its box In Use.

Needs a PIM with D71 and `../tax/company_tax.py` run for the company. Tried 25 Dec 2026 on a throwaway site with 7,000 made-up Items: a wrong tax rate was refused, the dry run kept nothing, a second `--apply` changed nothing.

### Costs from a web shop's prices

Frank, 31 Dec 2026 (BD-72): the web price is the final price, so the cost behind it is known. `web_costs.py <site> --prices web.csv --out <private list.csv>` (dry run unless `--apply`) sets that cost on the Item each shop product stands for, asked of the store app as for a web order, marked "Worked back from the price". A real cost is never touched, no selling price changes and nothing is sent. Lines that may be another unit, have no price or no single Item, or that a person holds, get no cost and say why. `--take-back <private list.csv>` undoes a run and leaves what a person changed since.

Run it after `Item Codes Are This Shop's Product Numbers, up to` is set on the connection, and in lists of at most 2,000 lines: about 1.5 minutes each; 7,000 at once took nine. Take back the last list first. Keep the background workers running or start them right after. Tried 31 Dec 2026 on a throwaway site with 7,108 made-up Items under the shop's numbers: 1,776 of 1,864 lines set, each giving the web price again; a second run set none; a real cost typed in between stayed, also when all was taken back; 6,188 selling prices untouched. Tests: `python -m unittest erpnext/companies/test_web_costs.py`.

## How a business supplies the shop

1. In the business's company: a Sales Invoice to the customer "Consolidated Businesses" with Update
   Stock ticked, the "Exclusive - Ghana Standard Sales 2026" taxes when the business is VAT-registered, priced from "Shop transfer (before VAT)": the shop's retail price before VAT less the company's shop
commission (3% to start), filled by `transfer_prices.py` (below). The goods leave the business's warehouse.
2. On that invoice: Create, Inter Company Purchase Invoice. ERPNext fills the shop's Purchase Invoice
   from the business's supplier; the shop receives the goods into its shelf warehouse.
   For the goods of one online order the store app leads through both, and through the two orders before them,
   from the order's own page: **Have them passed on from ...** (Bridge `guided/between.py`, newer than 0.37.3).
3. Unsold goods back: `returns.py <site> --invoice <the business's Sales Invoice> --return "ITEM=QTY,..."`
   (dry run, then `--apply`) drafts the credit note in the business and the matching debit note in
   the shop, same prices and taxes; a person submits both once the goods are back. (ERPNext makes an
   Inter Company Purchase Invoice only from a sale, so each return is made from its own side.)
4. Payment, weekly: `settlement.py <site> --to <day>` prints each business's statement for the 7 days
   to that day (invoiced, returned, sold by the shop, still owed invoice by invoice) and with
   `--apply` drafts two Payment Entries for what is owed: the shop pays (its bank account, else cash,
   or `--pay-from`), the business receives. Nothing is submitted. A business whose two books differ,
   or that owes the shop (more returned than invoiced), is listed and gets no draft.

## VAT between a business and the shop

`../tax/company_tax.py` (run for every company, after this script) makes each company's input VAT,
NHIL and GETFund accounts, the purchase template "Ghana Standard Purchase 2026", and two Tax Rules for
the "Internal" groups: a business's invoice to the shop takes the Exclusive sales template, and the
shop's Inter Company Purchase Invoice takes the purchase template by itself. Tried 20 Dec 2026 on the
throwaway site: KingSales' invoice for one tin, net 194.00 + VAT and levies 38.80 = 232.80 (rounded
233.00); the shop's Purchase Invoice made from it, the same 194.00 + 38.80, rounded 233.00; KingSales'
receivable from the shop and the shop's payable to KingSales both 233.00. (Before this step, the
shop's invoice had no tax rows and the two sides differed.)

## Tested

- `python -m unittest erpnext/companies/test_transfer_prices.py`: the arithmetic (240 at 3% is 194.00,
  215 is 173.79, VAT off) and what is set, left and listed. On the throwaway site, 20 Dec 2026: the
  KingSales tin at 3% was right at 194.00; commission 5% gave 190.00 (set), back to 3% gave 194.00, an
  owned item with no retail price was listed, and a second run set nothing.

- `python -m unittest erpnext/companies/test_business_companies.py`: the decisions (what to make, what
  is right, abbreviation clashes, options).
- Throwaway ERPNext 16.67 site with CETECH Ghana and Consolidated Businesses, 20 Dec 2026: dry run 28
  changes; `--apply` made them; a second dry run 0 changes, 29 right. Then a KingSales Sales Invoice to
  the shop (stock out of its Stores; that run used the first abbreviations, KS), the Inter Company Purchase Invoice (stock into Stores - CB), and
  a mixed till sale in the shop (a KingSales tin and a Matlao WareHouse Sorter box, GHS 360 tax
  included, cash 400, change 40) all submitted.

## The company that sells Matlao's plans

`plan_seller.py` (Frank, 23 Dec 2026) makes BPA CETECH GLOBAL LTD (abbreviation BPA) with a copy of the
shop's chart, one Item per plan (MATLAO-PLAN-BASIC, -PLUS, -PRO, -MAX, -ULTRA; services, not kept in
stock) and the Sales Channel "Matlao plans". Dry run unless `--apply`. It is not one of the businesses
that supply the shop, so it gets no internal Customer or Supplier. Its docstring lists what follows:
VAT with `../tax/company_tax.py`, the lines on the store app's Medusa connection, and the settlement of
plan money, which arrives in the shop's Paystack account.

## Only CETECH Ghana, before the seven

`business_companies.py <site> --businesses none` links CETECH Ghana to the shop and makes no company, so
CETECH Ghana can sell goods to the shop before the cut-over. A later run without the option adds the seven.

## Where online payments land

`shop_payments.py <site> --held-by "<short name>"` (Frank, 23 Dec 2026, with the accountant's yes) makes the
shop's account for manual Mobile Money that a sister company collects, the Mode of Payment "MoMo (manual)",
and, with `--connection`, the payment lines on the Medusa connection (Momo, and Paystack for each company of
`--paystack-for`). Dry run unless `--apply`. Its docstring says how the weekly transfer is booked.

## One payment for goods of two companies

`one_payment.py <site> --seller "<company>"` (Frank, 24 Dec 2026) makes the two accounts that show what the shop received for another seller and has not sent over: "Online payments held by <shop>" in the seller's books and "Owed to <seller> for online sales" in the shop's. With `--connection` and `--channel` it adds the seller's line on the store app. A share kept and a payment fee are typed on that line by hand; the script leaves them as they are. With `--pay-over` it makes the weekly drafts, only when both books agree. Dry run unless `--apply`; nothing is submitted. Tests: `test_one_payment.py`.

## Where online delivery charges land

`delivery_income.py <site> --connection <Store Connection>` makes the shop's income account "Delivery Income"
(Account Type Chargeable, as CETECH Ghana's) and puts it on the connection when that box is empty. Without an
account of the selling company, the store app holds each order with a delivery charge for a person. Dry run
unless `--apply`. Its docstring says what to do when the connection names another company's account.

## Launch stock: count, sale to the shop, receipt (`launch_stock.py`)

Frank, 23 Dec 2026: the goods of the 26 December launch belong to CETECH Ghana and the shop sells them. From a CSV of the count (item_code, counted, cost, to_shop) the script makes drafts in three steps: the owner's Stock Reconciliation, its Sales Invoice to the shop, and the shop's Purchase Invoice. A person checks and submits each before the next. It refuses a sale without VAT when the owner charges VAT, and a purchase that does not come to the sale's total. Run `company_tax.py` for both companies after `business_companies.py`, or there are no tax rules between them. Throwaway site, 23 Dec 2026: 2 items, 110 and 20 counted, 100 and 20 sold: 4,381.40 + 876.29 tax = 5,257.69 on both invoices, the stock in "Stores - CB", a second run of each step 0. Tests: `test_launch_stock.py`.

## Packing, delivering and customer returns (`fulfilment_setup.py`, `customer_returns.py`)

Fulfilment blueprint (20 Dec 2026), after ADR-0011: the shop packs and delivers every customer order. Neither script is part of the 26 December launch; run them only when a person decides to.

`fulfilment_setup.py <site>` makes, when missing, the shop's warehouses "Dispatch", "Returns Quarantine" (a rejected warehouse: pick lists skip it) and "Packaging" beside "Stores" (which it never touches), uses the company's transit warehouse (ERPNext's "Goods In Transit") or else makes "In Transit"; a "Site" box on the Warehouse form for the building; the cost centre "Fulfilment and delivery"; the accounts "Courier and Delivery Costs" and "Cash held by riders"; and the Supplier Group "Contract riders". It leaves Delivery Income to `delivery_income.py`. Stock reservation is switched on only with `--reservation`, because then a reserved order's goods can no longer be sold at the till. Dry run unless `--apply`; a second run changes nothing.

`customer_returns.py <site> --invoice <Sales Invoice> --return "ITEM=QTY"` makes the drafts of a customer's return: the credit note, and the goods into "Returns Quarantine" (by the credit note when the sale moved the stock, else by a return Delivery Note). After the check, `--checked "ITEM=QTY" --to-shelf` (draft transfer to "Stores") or `--write-off` (draft Material Issue). The refund is paid from the credit note. Drafts already made count as returned for `--return`; draft Stock Entries are not counted by `--checked`, so look for open drafts first.

Throwaway ERPNext 16.60 site, 23 Dec 2026: set-up 8 made, 1 right (Goods In Transit used), second run 0; a till-style invoice (3 sold, 2 back) and a Delivery Note sale (2 sold, 1 back) put 3 in quarantine after submitting the drafts, a third return refused; 2 to the shelf and 1 written off left 7 in Stores and 0 in quarantine. Tests: `test_fulfilment_setup.py`, `test_customer_returns.py`.

`international_seller.py` (Frank, 24 Dec 2026) makes Intl Buyers Company (abbreviation INTL), which works as
the shop does but keeps its books and its prices in US dollars. Run it after `business_companies.py`. It has
ERPNext's Standard chart, not a copy of the shop's, because a copy brings the shop's cedi accounts with it.
Suppliers invoice it in cedis, so it also gets the account "Creditors (GHS)", set on each supplier's
internal Supplier: ERPNext refuses a cedi invoice on a dollar account. Every such invoice needs that day's
US dollar to cedi rate (Currency Exchange), typed by a person: ERPNext's own free source has no cedi rate.
Tax, the payment account and the dollar prices are not set by it. Tried on a throwaway site on 24 Dec 2026:
a supplier's cedi invoice, the matching purchase invoice with the goods into "Stores - INTL", and a draft
Sales Order in dollars. Not run on staging or production. Tests: `test_international_seller.py`.

## Orders that go abroad: the country and the phone on the address

`addresses_abroad.py <site>` (dry run), then `--apply`; `--take-back --apply` puts ERPNext's own text back. For a
site whose shops send goods to other countries. ERPNext writes an address by an Address Template for each country.
Its own one for the United States leaves the country out where the country is the United States, and has no phone;
those of seven countries in Europe have no phone. So a Delivery Note made in Ghana for a customer in the United
States named neither (seen on the practice system on 27 Dec 2026, on the first order from there). The script adds
what is missing to ERPNext's own text, and lists and leaves a template that a person changed. Canada, the United
Kingdom, Australia and all others use the site's default template, which names both. Documents that are saved
already keep the text they have. Tried on the practice system: eight templates changed, a second run found
nothing, back and forth once, and the Delivery Note made afterwards from the same order ends with "Oakland,
CA 94601, United States, Phone: ...". Not run on staging or production. Tests: `test_addresses_abroad.py`.
