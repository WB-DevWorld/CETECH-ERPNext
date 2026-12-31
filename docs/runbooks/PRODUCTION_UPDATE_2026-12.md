# Production update for the 26 December 2026 launch

From PIM 0.21.0 and Bridge 0.15.2 to the versions in `release/manifests/candidate.json` (PIM 0.30.0, Bridge 0.23.0 since 24 Dec 2026, 03:26). One update instead of two: PIM 0.29.1 with Bridge 0.22.0, also rehearsed, was never deployed and is the second choice if these fail. The base image is the same, so Frappe and ERPNext do not change version.

**Next: one update just before the opening** (the owner, 24 Dec 2026), with everything finished and tested on staging by then. That exact version is rehearsed first. PIM 0.31.0 and Bridge 0.26.1 were rehearsed 24 Dec 2026 on a copy of production with the 29 launch products: the migration took 50 seconds, counts, prices, stock and listings stayed the same, no new errors, every new switch off, and a round to a stand-in Medusa sent nothing. L1 to L3 were rehearsed after it on the same copy. Follow part A again with the final image, and copy the backup off the server at once, because production keeps only its newest three. Not rehearsed: the deploy and the restart on two servers.

**Done on 24 December 2026.** Part A and rows 1 to 6 of part B ran from 10:25 to 10:44 UTC; the tills were closed for 19 minutes and the migration took 167 seconds. Every check passed, prices, invoices and stock entries kept their numbers, and every second run of the set-up had 0 changes (row 6b was only read). The first hourly round to Medusa, at 11:00, had no error. The first 29 launch products (row 9) were loaded at 11:17, for a second person to approve. Not proved yet on production: sending a product, an order and a till sale. Still to do: rows L1 to L3, 7, 8, 10 to 13, each on Frank's word.

**Nothing here runs without Frank's word for production. Frank changes the image setting in Dokploy and presses Deploy.** Real names of hosts, projects and connections are on the servers and in the project's own notes, not here.

## 0. Ready to start only when all of these are true

HISTORICAL: the table is the state of 23 December, the day before the first update. The conditions hold for every update; look at each afresh.

| # | Check | State on 23 Dec 2026 |
|---|---|---|
| 1 | The image runs clean on staging | Yes: Staging deploy run 51307677173, 23 Dec. No new error in its Error Log |
| 2 | The same image migrated a **fresh** copy of production's data without an error, record counts explained (`sites/rehearse_on_copy.sh`) | Yes, 23 Dec, on that night's backup: migrate 39 seconds, exit code 0, every check passed. Items, prices, invoices, stock entries and users the same before and after |
| 3 | Part B was run in this order on that copy, with every second run at 0 changes | Rows 1, 2 and 4 to 6: yes, 23 Dec, 0 changes the second time. Row 3: dry run only (4 changes for CETECH Ghana, 6 for the shop) |
| 4 | A practice order of each kind passed on staging: Paystack, Mobile Money confirmed, Mobile Money refused, a plan | Not done |
| 5 | The count of launch goods is back, and Frank approved the stock booking | Not done |
| 6 | Last night's off-site backup exists | Check on the day |

If 1 or 2 is not true, production stays as it is.

## A. The update

The scheduled links to the store keep their settings. Do this while the tills are closed.

1. **Copy the image** to the application server and the workers server and load it there: production's servers cannot pull from the registry. Compare the image on each server with the digest in the manifest (FROM_CETECH_PLATFORM.md, section 3, for index and config digests). Give it a local name that starts with `launch-` and the digest's first eight characters.
2. **Note the present state**: image name, app versions, scheduler on or off, and each switch of the store connection.
3. **Stop outgoing work**: scheduler off for the site, and the store connection's sending off. Wait until the queues are empty.
4. **Backup** with files, check it reads to the end, and copy it off the server with the site's encryption key. Write its stamp down.
5. **Frank**: in Dokploy, change `FRAPPE_SUITE_IMAGE` to the new local name on `production-workers` and `production-application`, save, and press Deploy on workers first, then application. `production-mariadb` is not touched. Auto Deploy stays off.
7. **Upgrade the site** with `sites/upgrade_site.sh` from the application server. It makes one more backup, migrates and runs the checks. A failed migrate is not run again by itself: read the log first.
8. **Check**: sign-in page, a list, an Item, the till page, the workers, the Error Log.
9. **Scheduler and sending** go back to what step 2 noted.
9. Write the result in `release/manifests/production.json`: new image, and the old one under `rollback`.

**Way back.** Before step 6: put the old image name back and Deploy. After step 6: the old image **and** the backup of step 4 together, because the old code cannot run on the migrated database. After the first real order the way back would lose it, so from then on faults are corrected forward. The nightly clean-up at 23:50 UTC removes every image that no container runs, so after the first night the old image is no longer on the servers (seen on 24 December). Then it is pulled again by its digest from the registry, or copied from the owner's PC, which keeps one: allow time for that, and check before the update that the old digest can still be pulled.

## B. The set-up, in this order

Copy `erpnext/` into one folder in the backend container. Each script is first run without `--apply`; its list is read; then `--apply`; then once more, which must say 0 changes. Stop at anything listed as DIFFERS that is not expected.

| # | Script | What for |
|---|---|---|
| 1 | `bridge/sales_channels.py <site>` then `bridge/order_tags.py <site>` | Storefront, platform and store order number on every order. Not `--mandatory`. Run `sales_channels.py` once more when ERPNext's background job has finished (a minute or two): only then can it give each till its channel |
| 2 | `companies/business_companies.py <site> --businesses none` | Lets CETECH Ghana sell its goods to the shop. The seven businesses wait for the cut-over of 1 January |
| 3 | `tax/company_tax.py <site> --company "CETECH Ghana"`, then the same for "Consolidated Businesses" | After row 2: the tax rules for sales between the two companies, and the 2026 purchase tax template, which becomes each company's default. Without them the sale of the launch stock carries no VAT |
| 4 | `companies/plan_seller.py <site>` | BPA CETECH GLOBAL LTD, the five plan Items, the Sales Channel "Matlao plans" |
| 5 | `tax/company_tax.py <site> --company "BPA CETECH GLOBAL LTD"`, then the same with `--vat off` | VAT ready for the plan seller, switched off (Frank, 23 Dec 2026) |
| 6 | `companies/shop_payments.py <site> --held-by <name> --connection <connection> --paystack-for "Consolidated Businesses,BPA CETECH GLOBAL LTD"` | The Mobile Money account, and where Paystack money goes for each company |
| 6b | `companies/delivery_income.py <site>` | The shop's account for delivery charges. Without one, every order with a delivery charge waits for a person. Production has it already, named on the shop's Medusa stock location (read 23 Dec), so 0 changes are expected. Never with `--replace` there: CETECH Ghana's own location has delivery too |

Last, after the checks and only on the owner's word (run on 24 Dec 2026 on a copy of production, about a minute; L2 and L3 ended there with exit code 2, for the differences they list: four practice codes that only staging has, and a unit that allows halves):

| # | Script | What for |
|---|---|---|
| L1 | `receipts/receipt_templates.py <site>` | Makes the "Owning business" box on Items, which L2 needs, and four receipt designs. No till is switched to them |
| L2 | `companies/item_shops.py <site> <list>` | A shop for every Item without one. It must end with 0 Items without a shop |
| L3 | `pim/pim_first.py <site> --unit Pieces --owner <company> --item-group Uncategorized` | The shop rule on, and the PIM makes the Items. The item group is needed since the 29 launch products are loaded: their 15 product families have none, and without it the script refuses and writes nothing. Undo: `--off --apply` |

By hand, in ERPNext:

7. **BPA's Tax ID** on its Company form (Frank types the real one).
8. **Launch stock**: `companies/launch_stock.py <site> --list <counted.csv>` with `--step count`, `--step sell` and `--step receive`. Each step makes drafts only; Frank approves the figures and a person submits them before the next step. The list holds costs, so it stays on the server and is removed afterwards.
9. **Products** in the PIM: made, checked, and approved by a second person. **Approval alone sends nothing**: after it, a PIM Manager presses **Make it ready for the shops** on each product's page, and the next round takes it. (From the PIM release with decision D65 on, approving does this press by itself, so there an approval is enough for a shop whose Send Products is on; PIM Settings can keep the two apart.) Count both: approved, and ready for the shops. The launch products' pictures are web addresses, not uploads, so they reach Medusa without the picture store; a photo uploaded in the PIM does not until that store is on.
10. **The store connection**: one line for each Medusa sales channel. The Matlao shop's line names the PIM surface that says what may be sold there. The line for the plans channel names **no** surface. The surface the launch goods are listed on must sell for the shop company, not for CETECH Ghana.
    Check on the same form that **Send Packs of Several Units** is off, and leave it off until Medusa's team writes that its repair is live: a pack and single pieces of one item in the same basket can sell more than there is (seen by them on a test Medusa, 24 Dec).
11. **Prices and tax lines**: switch on sending of both. Then read the shop's test product and the plans at Medusa: the shop's company has VAT, NHIL and GETFund, the plan seller has none. The plan seller's company word must be on a Medusa stock location first, or no tax lines go for it and Medusa uses its own VAT.
12. **Order reading**: set "Only Orders Placed From" to the launch day, bring in one practice order, look at the draft, and only then tick the hourly reading.
13. **Draft Payment Entries**: tick after the practice order's accounts were read and are right.

## C. Go or no-go, separately for each

| Part | Go when |
|---|---|
| Goods on Matlao | A and B 1 to 3, 6, 6b and 8 to 12 are done and one real small order was paid, seen in ERPNext and refunded |
| Manual Mobile Money | A practice order waits until staff confirm it, then makes its draft Sales Order; a refused one makes none |
| Plan payments | B 4, 5, 7, 10 and 11 are done, and a practice plan order made a draft Sales Order for the plan seller, with no tax and no delivery |

A "no" for one does not stop the others.

## D. When only part of an order line is delivered

Medusa refuses to mark part of a line as delivered when all of that item's stock there is promised to orders (seen on a real Medusa 2.24.0, 24 Dec 2026). Whole lines are not affected. The change then waits for a person on the send list. Until the version with Bridge PR 80 runs on production:

1. Submit the Delivery Note in ERPNext first, as always.
2. In Medusa, open the item's stock at the shop's location and raise it by the quantity delivered.
3. Straight away, mark that quantity as fulfilled on the order. If it is refused again, the store app put the figure back in between: raise it once more and repeat.
4. Leave the stock figure alone after that. The store app sends the right one itself, within the hour.
5. On the send list, press **It arrived** on the waiting change.

Why this is safe beside the store app's own figures (worked out from its formula, not tried on a store): its figure is what ERPNext has free, plus what Medusa holds for orders, less 2. After step 3 it works out to the right number again by itself. For the moment between 2 and 3 a customer could buy the added quantity; do the two steps together, and for no more than 2 at a time, which the units kept back cover.

## E. What to watch in the first days

- **The send list, every morning.** Look for changes that wait long. Up to Bridge 0.27.1, fifty waiting changes stop the sending to every store, stock included. A repair is being made and goes into this update; until it is in, settle or cancel what waits.
- **Web orders the same hour.** The till does not subtract a web order that is still a draft, so the last piece can be sold twice. Look through draft Sales Orders from the shops often and submit them promptly.
- **A wrong fact on a product page.** When a product's approval goes out of date, a Medusa shop keeps showing the last approved text until it is approved again. To take the goods off at once, use the sale bar. (Read in the code, not tried.)
- **A price changed while a product is open for changes** (up to Bridge 0.28.0; the release after it sends the price on its own) (or waiting for approval again, or not made ready for the shops) does not reach Medusa: the price goes with the product. Finish the approval and **Make it ready for the shops**, then look at the price in the shop. (Read in the code, not tried.)
- **Discontinued** in the PIM does not take a product off sale until the PIM version with decision D64 runs on production. Until then use **Not Sold Online** or **Not Sold On**. (Read in the code, not tried.)
- **Before the update that brings D64, look at what is Discontinued or Archived.** From then on such a product goes off sale online: at a Medusa shop in the first hourly round, at a WooCommerce shop that has **Take Stopped Products off Sale** ticked. In the PIM open the product list (`/desk/pim-product-model`), filter **Lifecycle Status** by Discontinued and then by Archived, and read the list. It changes nothing. For each one that must stay on sale, set Lifecycle Status to Active (Reopen it first if it is approved) and have it approved again before the update.
- **Few changes at a time** (up to Bridge 0.28.0; the release after it sends every minute, with stops and stock figures first, and needs no groups). The send list goes out fifty at a time, oldest first, and a sold-out figure has no right of way. With the launch goods that is a few minutes. Thousands of changes put there at once would hold a sold-out figure back for hours: before the opening see that the list is empty, and until a repair is in, bring in or approve many products in groups of at most 200, outside shop hours, and wait until the list is empty before the next group. (Read in the code.)
- **Numbers are typed with a point, not a comma** (up to PIM 0.34.0; from decision D63 a comma is read as a decimal, or asked about). "1,5" is saved as 15 and a price of "12,50" as 1250. Look at the price on the page after saving it. (Proved by the product audit of 24 December; the price box read in the code.)
- **Taking goods off sale.** The sale bar in the PIM takes them off at a Medusa shop in the hourly round, or at once if a manager sends the product; from the versions with D64 at once by itself, with **Stop selling this** on the product's page. A WooCommerce shop follows it only with **Take Stopped Products off Sale** ticked on its connection; otherwise take the product off in that shop itself. (Read in the code, not tried.)
- **Used goods in Google's file.** The file says "new" for a product whose condition nobody filled in. Put no used goods in it before their condition is set. (Read in the code, not tried.)
- **Stopping a product at Medusa, until the version with Bridge PR 120 runs on production.** Send the stop first (Not Sold Online or Not Sold On) and see it done on the send list. Only then remove its price or reopen it: without a price or an approval the stop does not go out, and the product stays on sale.
