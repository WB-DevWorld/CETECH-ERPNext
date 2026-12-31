# Shop, quantity and wholesale prices from one plain sheet

Staff write one line for each price; `price_sheet.py` puts them into ERPNext, and every shop follows ERPNext. On 27 December 2026 the owner asked for five sample products of CETECH Ghana and five of FLAIROC, for staff to copy: they are the two sheets here.

## The sheet

| Product code | Product name | Who buys | From how many | Price for one |
| --- | --- | --- | --- | --- |
| SAMPLE-CETECH-3 | Sample 3: wall tiles | Everyone | 1 | 95.00 |
| SAMPLE-CETECH-3 | | Everyone | 10 | 90.00 |
| SAMPLE-CETECH-3 | | Everyone | 50 | 85.00 |
| SAMPLE-CETECH-3 | | Wholesaler | 1 | 68.00 |
| SAMPLE-CETECH-3 | | Wholesaler | 50 | 64.00 |

- **Everyone** is the shop's own price, with the VAT in it. Any other buyer is a Customer Group of ERPNext, and its prices are **before VAT**, in that group's own price list.
- **From 1** becomes the Item Price in the list. **From more** becomes a Pricing Rule that names the list, ends where the next one begins, and has no end when it is the last: whoever buys more pays that price too.
- The price is always for **one** piece, also from 144 pieces.
- More pieces have to cost less for each one. One wrong line refuses the whole sheet and says which.

Staff get it as a workbook (its sheet **Prices** is read, the headings may be the words above). The program reads `.xlsx` and `.csv`.

## Run it

On staging first, after a backup, in the bench's `sites` folder:

```bash
P="../env/bin/python -W ignore /path/to/erpnext/prices/price_sheet.py <site>"
$P samples_cetech_ghana.csv --samples --cost-center "Hardware Shop - CETECH" \
   --back <private folder>/samples_cetech.json --for-shop <private folder>/samples_cetech_shop.json          # dry run
$P samples_cetech_ghana.csv --samples --cost-center "Hardware Shop - CETECH" \
   --back <private folder>/samples_cetech.json --for-shop <private folder>/samples_cetech_shop.json --apply
$P samples_flairoc.csv --samples --company FLAIROC --price-list "FLAIROC Retail (USD)" \
   --cost-center "<FLAIROC's own default cost centre>" --percent --back <private folder>/samples_flairoc.json --apply
$P --undo <private folder>/samples_cetech.json --apply                                             # takes them away again
```

`--cost-center` is for the samples only. The PIM refuses an Item without the cost centre of a shop or business where **Every Item Needs a Shop or Business Cost Centre** is ticked in PIM Settings, as on the owner's sites: give a shop of the company, or the company's own default where it has no shops. A real Item keeps its own defaults.

A list of real products is the same without `--samples` and `--cost-center`. Then nothing is made but prices: a code that is no Item, a switched-off Item, one with two prices in a list, and one with price rules that this program did not make are left out and named. A price that changes is shown with its old amount before anything is kept.

Before anything is kept, ERPNext itself is asked what one piece costs at every step, one piece below it, and far above the last. If one answer is not the sheet's, nothing is kept.

## The samples stay samples

Their codes begin with `SAMPLE-`, their Item Group is Samples for Staff, they have no stock, and no PIM product stands behind them, so no shop gets them from the store app. The two kinds never share a sheet: `--samples` refuses a real code, and without it a sample is refused.

## What a customer sees: the staging shop

`at_the_shop.php` puts CETECH Ghana's five samples on a WooCommerce shop with WoodMart and B2BKing. They are private unless `visible` is said, and `visible` is for a staging shop only.

```bash
wp eval-file at_the_shop.php look samples_cetech_shop.json
wp eval-file at_the_shop.php put  samples_cetech_shop.json way_back.json visible
wp eval-file at_the_shop.php undo way_back.json
```

`look` says what is missing. WoodMart's Dynamic Discounts start switched off, and B2BKing starts with one group, B2B Users. `ready_for_samples.php` switches the discounts on and makes the groups that the sheet names, each with the ways to pay and to deliver of the group that is there:

```bash
wp eval-file ready_for_samples.php look samples_cetech_shop.json
wp eval-file ready_for_samples.php on   samples_cetech_shop.json ready_way_back.json
wp eval-file ready_for_samples.php undo ready_way_back.json
```

A discount rule that is published already would start to work the moment the discounts are on, so `on` stops where there is one. After `on`, `look` has to say that WoodMart shows its rules; if it does not, switch Dynamic Discounts on by hand in the Theme Settings. `undo` comes after the samples are taken back, and leaves a group that has customers by then.

Then ask the shop's own basket what it charges:

```bash
wp eval-file charged_at_the_shop.php samples_cetech_shop.json
```

It puts each product of the sheet in a basket, one piece below each step and at the step, as a guest and as a buyer of each wholesale group, and says `ok` or `WRONG` with both prices. No order, account or basket is kept, and no practice customer is needed: for a group it starts with `as_a_buyer.php`, where an administrator counts as a member of the group for the length of that call. Each quantity is a start of its own, because WoodMart gives a product its discount only the first time a page counts the basket: asked for 4 and then for 5 in one go, it looks as if 5 cost the full price. `guest` at the end leaves the groups out. How the prices look on the page is for eyes.

**One product never gets two discounts.** A product without a wholesale price gets one WoodMart Dynamic Discount, on that product only. A product with one gets its steps from B2BKing, for everybody and for the group, and no WoodMart rule: WoodMart gives its discount to everybody and would take it off the wholesale price again. A shop without B2BKing (FLAIROC's) uses WoodMart alone, in percent, and its wholesale prices stay in ERPNext.

## A list in another currency than the company's

FLAIROC sells from a list in dollars, keeps its books in cedis, and since 27 December 2026 every one of its orders is paid and written in cedis. A quantity price written as an amount holds only for an order in the list's own money: in a cedi order ERPNext gives the full price at every quantity, and still names the Pricing Rule on the line. So such a sheet is run with `--percent`: each rule then says how much comes off the price of one, and holds in both. ERPNext is asked for each price twice, in the list's money and in the company's at the day's rate, which it needs (Currency Exchange); without a rate the sheet is refused.

A run with `--percent` over rules that were written as amounts changes them, and the way back changes them again. An order from a shop takes the price the customer paid, whatever the rules say.

## What was tried

27 December 2026, on the practice system (ERPNext 16, WooCommerce 11.4): both ways of reading, making, reading again (nothing is made twice), a changed sheet, taking it back; 38 prices asked of ERPNext, each the sheet's; FLAIROC's eight codes for a company in cedis with a list in dollars at a rate of 11.92, as a percent: 96 prices, half of them in cedis, and real Sales Orders in both currencies; the samples made again with the PIM's rule on cost centres switched on, which staging had and the practice site did not. `test_price_sheet.py` holds the rules of the sheet, `try_at_the_shop.php` what is written at the shop and taken back.

With B2BKing's free edition (5.2.90) on the practice shop, a guest and one buyer of each group saw and paid the sheet's price for one piece of samples 2, 3 and 4. The free edition has no quantity steps, and `charged_at_the_shop.php` says so of every step. `try_ready_for_samples.php` holds what is switched on, made and taken back, and `try_charged_at_the_shop.php` how the basket is asked, with `woodmart_stand_in.php` in WoodMart's place.

The same evening on the staging shop, with WoodMart and B2BKing's full edition: all 38 prices of the CETECH sheet are what the basket charges, for a guest and for each of the four groups, one piece below each step and at the step. Eight of them were first called WRONG by the program itself, for the reason above, and were right when each was asked on its own. Orders, accounts and baskets were the same number before and after.

**Not tried yet**: how the tables of samples 1, 3 and 5 look on their pages, and the same on a live shop.
