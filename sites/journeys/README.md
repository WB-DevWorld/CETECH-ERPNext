# Journeys: whole pieces of business, from the shopper to the books

Each app's own tests stop where the app stops. These go on: a product from an editor to two shops, an order from a real Medusa to the invoice, a day at the till. They run on a practice system on one machine, with a real CETECH Medusa and a pretend Paystack. Nothing in them reaches a real shop, a real payment or a real person.

On 25 December 2026 the first walk found six faults that some 2,600 tests had not ([Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139)).

## Run them

You need Docker, Node, pnpm, about 6 GB of disk, and a folder each with `cetech_pim`, `cetech_commerce_bridge` and `CETECH_Medusa` at the versions to try.

```bash
sites/journeys/start.sh <cetech_pim> <cetech_commerce_bridge> <CETECH_Medusa>     # about 4 minutes
docker exec -w /home/frappe/frappe-bench/sites journeys-bench \
  ../env/bin/python -W ignore /suite/sites/journeys/journeys.py journeys.localhost # 3 to 10 minutes, by how busy the machine is
sites/journeys/start.sh --stop                                                    # throws everything away
```

Name one or more journeys after the site to run only those. A run ends with 1 when a line is not as it should be. They may be run again on the same system.

The till's own screen, in a browser: a bulb, and a pack of toothbrushes scanned by the pack's barcode, after a run of the journeys, which leave a shift open and the goods on the shelf (needs Playwright with Chromium):

```bash
node sites/journeys/till_screen.js "$(docker inspect journeys-bench --format '{{.NetworkSettings.Networks.journeys.IPAddress}}')"
```

A company's own shop on the same Medusa (`company_shop.py`): follow steps 1 to 5 of "A company's own shop on a shared Medusa store" in [`erpnext/bridge/README.md`](../../erpnext/bridge/README.md) on the practice system (Medusa's scripts need `. /tmp/journeys/medusa.env` first, and its restart needs the command in `start.sh`), then walk a sample product to the company's books. Walk it after the other journeys: it leaves Who Sells in Each Shop filled in and its boxes ticked.

```bash
docker exec -w /home/frappe/frappe-bench/sites journeys-bench ../env/bin/python -W ignore \
  /suite/sites/journeys/company_shop.py journeys.localhost --company "<Company>" --channel sc_... --key pk_...
```

Repairs of the apps count at once, because the bench uses your folders. Only the web server, which takes Medusa's messages and what the shops send, keeps the code it started with. After the apps changed, migrate the site and have the web server read the code again:

```bash
docker exec -w /home/frappe/frappe-bench journeys-bench bench --site journeys.localhost migrate
docker exec journeys-bench bash -c 'kill -HUP "$(cat /tmp/journeys-web.pid)"'
```

## What is walked

| Journey | From, to |
|---|---|
| `products_reach_the_right_shops` | Editor, reviewer and manager in the PIM, to two shops at Medusa, Not Sold On and the stock on offer |
| `mobile_money_waits_for_staff` | Money sent by hand: confirmed and refused by staff at Medusa |
| `paystack_says_it_three_times` | The same payment, messages and readings at one moment: one order, one draft, one payment |
| `an_order_sent_in_parts_adds_up` | Two deliveries, two invoices and two credit notes add up to what was paid |
| `refunds_and_cancelled_orders_reach_a_person` | Before and after the Sales Order is submitted, in part and in full |
| `a_basket_of_two_companies` | One payment, a person's word, an order for each company |
| `a_plan_is_sold_by_its_own_company` | A Matlao plan to an invoice without VAT |
| `a_day_at_the_till` | Shift, scan, cash, a note larger than the total with its change in the books, Mobile Money, a return, closing, the Sales Channel in the books |
| `the_last_piece` | Sold online and at the till at once |
| `wholesale` | Quotation, order, 30 days to pay, credit limit, the price for ten in two parts |
| `goods_are_bought_for_a_request` | Shop staff ask for goods we have none of; two suppliers are asked, the cheaper gets the order; the goods come in two parts, two of them damaged, are checked, wait, and reach the shelf, the till and Medusa; the bill, the return and the books |
| `bought_at_the_market_for_cash` | With the rule that a bill needs an order and a receipt: what is refused, and the one bill that takes the goods in and is paid from the cash box |
| `stock_that_runs_low_asks_for_more` | A sale at the till takes an Item under its re-order level; ERPNext's daily look asks for more, once |
| `a_carton_is_twelve_packs` | Bought by the carton, kept in pieces, led from where goods wait to the shelf, sold at the till by the piece and by the pack, each with its barcode and price |
| `thirty_and_thirty_one_pieces` | The last bulk step ends at 30 and goes on for whoever buys more: at the till, for a guest at Medusa and for a business customer who is signed in there |
| `the_pim_tells_erpnext_how_many_are_in_a_carton` | PIM D77, the second part: a pack saved in the PIM while the box The PIM Also Writes the Units of Its Items is unticked, and an order by the carton that ERPNext refuses; who may tick the box and who may tell ERPNext; the carton on the stock item, with a line saying where it came from; a second number for one unit refused; a number ERPNext already holds left alone, and a unit it does not have not made; two cartons ordered and 48 pieces received; the box unticked again, and nothing taken back |
| `the_price_follows_the_landed_cost` | Freight and duty raise the cost, and the selling price follows (PIM D71): cost, 30% and tax |
| `a_customer_asks_for_goods_we_have_none_of` | A sales person writes down what two customers asked for; one draft Material Request; one request closed without goods; the buyer orders; one piece comes broken, goes back and is replaced; the customer is told only when all of hers are on the shop's shelf, and buys them at the till |
| `a_customer_asks_for_a_product_new_to_us` | Two customers ask in the same words; both requests wait for the product. My Work of an Editor shows the words once and no name. The Editor adds the product for them and is shown it when typing it again; a PIM Manager lets the PIM make its stock item; both requests take the Item by themselves and join one draft Material Request. General details are done and the company has its SKU. The buyer takes three more for the shelf, all are bought at the market for cash, the product's page asks for its photos, and the customers are told. Needs the PIM and the store app of 27 December 2026 (D81 point 17) |
| `the_till_sells_it_before_the_web` | Can the till sell it? says what is missing; with a price it says yes; sold at the till while no online shop has it |
| `what_the_pack_says_is_checked_by_a_person` | Stage 1 with the AI off: a prompt of the library for its own use only; a photo and the barcode at check-in; the source text put together, corrected and checked |
| `words_for_one_shop_and_not_the_other` | Words and ten search phrases for one shop, a copy for a second shop, a Manager's check, and what the store app is given for each shop |
| `a_new_product_waits_for_the_delivery_set_up` | The product through the PIM; held at Medusa for want of a delivery set-up, then of a pick-up choice; the choices read from the real Medusa; it goes by itself; ordered, paid, a Delivery Note |
| `each_shop_its_own_words_and_where_wholesale_begins` | The lantern of the journey before, in two shops at Medusa: the Matlao shop's own title, words and search phrases under its sales channel, and the row that names the channel; quantity prices, and the variant that says where wholesale begins; each company's SKU, which goes nowhere while one company sells each product; every box unticked, and the shop as it was. Read back from the real Medusa each time |
| `the_shops_door_for_what_customers_ask` | Over HTTP, with a shop's own login: who is let in, a request written down once, another shop's number, what is missing, and where a request stands |
| `two_shops_of_one_store_each_have_their_own_door` | One Medusa store, two shops of two teams and two companies, paid for three: each shop's line names its own login and the shop or store its requests are for. What the save refuses, each shop's line in its own company's books, and that neither shop sends, changes, takes back, finishes or is told of the other's |
| `a_shop_adds_up_what_its_customers_asked_for` | Over HTTP, with a shop's own login: one line for three customers without a name, a phone or an email; a fourth joins and the draft Material Request follows; after the buyer's submit the numbers stay; the goods come and the line says that the shop tells its customers; the shop says that it has. Then a customer who did give her name is erased by a System Manager: her request names nobody, her neighbour's is untouched |
| `a_shops_line_ends_another_way` | Over HTTP, with a shop's own login: a line taken back with `quantity: 0` while its goods are on a draft, and a named request that is not the shop's to take back; a line whose supplier sends three of five, which the shop finishes itself, with the two that come later sold as stock; a line whose goods are bought at the market instead, where the buyer is told on the Material Request and stops it |
| `an_order_the_customer_collects` | Two orders at the real Medusa, one to collect and one to be brought; Ready to Collect, who may press it and the last day; Waiting to be collected on the store app's first page; the fulfilment the real Medusa is asked for and what it answers; the Delivery Note, which makes no second fulfilment; what Medusa answers when the store app marks the order delivered; the stock a shopper can buy after each step |
| `an_order_past_its_last_day_to_collect` | Two orders made ready at the real Medusa, at a shop that keeps goods two days; the days go by (the journey writes both orders back) and nothing happens by itself; one customer comes late and is served; the other never comes: the Sales Order is cancelled, staff do at Medusa what the store order says, the goods can be bought again, and the order is settled by hand |
| `a_paid_order_submits_itself` | Submit a Paid Order by Itself, ticked by a System Manager: an order paid through the payment service is submitted within five minutes; money taken by hand, an order not paid, an order from before the tick and one ERPNext refuses are left for a person, each with its reason, once; goods sold at the till after the shopper paid |
| `a_picture_shows_the_carton` | PIM D77: a brush sold by the piece and by the carton of twelve; the page advises a picture of the carton; an Editor says which way of selling a picture shows; what other apps are given; the mark taken off again |
| `two_companies_sell_one_product_each_under_its_own_sku` | CETECH Ghana's torch, which Consolidated Businesses may sell in its web shop: kept off that shop by its Not Sold On list, and left out with the reason once it is not; Who Sells in Each Shop, and what is refused; both shops at Medusa with each one's seller; a company SKU for each company, and who may give one; Send Each Company's SKU; an order from each shop in its seller's books; the stock counted once; the first company's hand-over; the second company's order refused at the hand-over until the goods have passed to it, by hand (the owner's Sales Invoice, the Purchase Invoice made from it) and then with Supplies the shop per online order ticked on the owner, where the store app orders them at the submit; its own hand-over each time; taken back, and every shop as it was |
| `companies_kept_apart` | Staff of one company, against another's records and reports. Needs the records of the others |
| `the_store_does_not_answer` | A store that is down, and an answer that is lost |

The buying journeys act as a buyer, a head of buying, a storekeeper and an accounts person, each with the fewest roles the work takes (`PEOPLE` in `prepare.py`). Three of them run with Buying Settings as production gets them (an order before a receipt or bill, a receipt before a bill) and put them back afterwards. What they taught about ERPNext is in [`erpnext/buying/README.md`](../../erpnext/buying/README.md).

**One product from the request to the hand-over.** Five of these journeys are one product's whole cycle, each taking up the product as the one before left it: a customer asks for a product new to us, the till, what the pack says, words for one shop, the delivery set-up and the hand-over. Run together they walk one lantern. Named alone, a journey first walks those it needs, and says so. `each_shop_its_own_words_and_where_wholesale_begins` takes up the same lantern after them. Each is done by the login whose work it is: a sales person, an Editor, a Reviewer, a PIM Manager, a buyer, an accounts person, whoever sets prices, a cashier and a System Manager. Every switch a journey ticks is unticked again when it ends, as on a shop that has not asked for it.

They were first walked on 26 December 2026, with both apps as they stood that morning, unreleased. What they found is in the [launch readiness](../../docs/status/LAUNCH_READINESS.md). One line of `the_shops_door_for_what_customers_ask` was not as it should be: a Medusa shop that is paid for several companies could not be given the company its customers' requests are for. The store app was repaired the same day.

**The second walk** was done later on 26 December 2026, with both apps as they stood in their folders by then, unreleased: `each_shop_its_own_words_and_where_wholesale_begins`, `a_shop_adds_up_what_its_customers_asked_for`, `an_order_the_customer_collects`, `a_paid_order_submits_itself` and `a_picture_shows_the_carton`, 47 checks, and one more line in the buying journey for the Warehouse Type of the place where goods wait. What a real Medusa 2.24.3 answered is in the [launch readiness](../../docs/status/LAUNCH_READINESS.md). A full run then had 233 checks, and two lines of it were not as they should be: the one above, and one of `an_order_the_customer_collects`. When Medusa refused the mark that an order was collected, the store app told staff to mark it in Medusa by hand "and then say It arrived"; a change that was refused stands at Needs Attention, where It arrived is neither offered nor taken. What does work is **Try again now**, which reads the order first and sends nothing a second time, and the store app's line says that since its repair the same day.

Two more things the second walk met, which were no faults of a journey. ERPNext takes a Sales Order for goods that are not on the shelf, so a paid order whose goods were sold at the till meanwhile was submitted by the store app like any other, and only its Delivery Note was refused. Since the same day the store app looks at the shelf first and leaves such an order for a person, and `a_paid_order_submits_itself` walks that. And `a_shop_adds_up_what_its_customers_asked_for` came in by the second shop's door while the Medusa shop's own could not be opened; its first line names the login it came in by, which is the Medusa shop's own since the repair.

**With the repairs**, later on 26 December 2026, a full run had 233 checks and every line was as it should be. Both apps stood exactly as they are on their main branches since that day's merges (PIM `58accb4`, store app `d75b1a7`), unreleased. One thing the repairs taught: the send list keeps 240 characters of a refusal, so a longer line is cut in the middle of a word. A journey that reads such a line should look at its end as well as its words.

**A third walk**, on 26 December 2026 after the releases, added `a_shops_line_ends_another_way` and `an_order_past_its_last_day_to_collect`. A full run on a system built afresh had 254 checks in 31 journeys and every line was as it should be, with PIM 0.37.0 (`249e963`) and the store app's main after 0.31.0 (`08d14b8`) with the repair below. What it found:

- **A fault, repaired** ([Bridge 153](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/153)): for an order nobody collects, the store order tells staff to cancel the Sales Order and then the order at the shop. Once they had, the next reading found the order cancelled at Medusa and the store order asked them to "Cancel or change the Sales Order", which was cancelled already. It now says so and names what is left.
- **No fault, but worth knowing:** when a shop finishes a line of which only part came, the buyer gets a comment only where the Material Request itself still asks for the goods (bought another way, for example at the market). Where all of the line is on a Purchase Order, the pieces the supplier still owes stay on that order, ERPNext counts them as on order, and they count for the next customer who asks. A buyer who knows they will never come closes the Purchase Order, as for any order a supplier does not finish.
- An order past its last day cannot be waited for, so the journey writes the day the order was made ready and its last day back, and says so in its line. The clock itself is not walked.

**A fourth walk**, later on 26 December 2026, added `two_companies_sell_one_product_each_under_its_own_sku`: several companies selling one product at Medusa, which until then had only been tried against a stand-in. Two full runs on a system built afresh had 269 checks in 32 journeys each, and every line was as it should be, with PIM 0.37.0 (`249e963`) and the store app's main after 0.31.1 (`35e9b72`) with the repair below. The journey needs that repair: on a store app without it, its first line fails. What it found:

- **A fault, repaired** ([Bridge 154](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/154)): a product approved for the shops of two companies and then put on its Not Sold On list for one of them was still left out of the Medusa shop as "listed for two companies", so no later change of it reached the shop. It concerns a shop with Several Companies May Sell the Same Product unticked, which is every shop today.
- **Worked at the first try against the real Medusa:** the three lines of Who Sells in Each Shop, the seller named for each shop on the variant, each company's own SKU beside it, an order from each shop read into its seller's books by that list and not by the stock location, the stock counted once whoever sells, and every list taken back when the box is unticked.
- **The order of the lines:** the journey puts CETECH Ghana's own line first for the Matlao shop, which is where the store app's page on Medusa says this is meant to end up. It is not the order Matlao asks for today, with Consolidated Businesses first.
- **Worth knowing:** only a PIM Manager can open an approved product for changes, so a product that is to stand in a second company's shop later goes back through checking. And a listing cannot be approved for a surface while the product is on its Not Sold On list for it: approve first, then keep it off.
- **What this Medusa could not show:** CETECH_Medusa's own half of several sellers (its pull request 54) was not in it. The store app wrote the list and read it back; nothing was proven of what a shopper sees.

**A fifth walk**, the same day, took that journey one step further: the orders that the second company took, whose goods stand in the first company's warehouse. Two full runs on a system built afresh had 277 checks in 32 journeys each, and every line was as it should be, with PIM 0.37.0 (`249e963`) and the store app's main with both repairs above (`1073650`). Nothing had to be repaired. Both ways that `docs/ORDER_TAGS.md` of the store app describes were walked, which until then had been tried on a throwaway site only, with no shop behind it:

- **The box Supplies the shop per online order unticked on CETECH Ghana, as on every company today.** Consolidated Businesses' staff can submit their Sales Order, and the store app writes on it that CETECH Ghana's goods are to come from the shop company's own shelf. That shelf held none, so ERPNext refused the Delivery Note and named the warehouse. The goods then passed by hand, as `erpnext/companies/README.md` describes for the launch stock: CETECH Ghana's staff made a Sales Invoice to the shop company that takes the torch out of their stock, at the price on "Shop transfer (before VAT)" (40.42 for a torch sold at 50.00, which is the retail price before VAT less 3%), and the shop company's accounts made the Purchase Invoice from it, which puts the torch in its own warehouse, for the same total in both books. Then the Delivery Note went through and Medusa was told.
- **The box ticked.** When Consolidated Businesses' staff submitted the next order, the store app ordered the torch from CETECH Ghana by itself: the shop company's Purchase Order at the same 40.42, submitted, and a draft Sales Order in CETECH Ghana's books for the same total, both named on the order. CETECH Ghana's staff submitted and invoiced theirs, the shop company's accounts made the Purchase Invoice from that invoice, and ERPNext tied it to the Purchase Order by itself and showed that order as complete. Then the hand-over went through.
- **The figure on offer at Medusa was the same before and after the goods changed company:** three torches were sold, and three fewer were on offer at the end.
- **What is still people's work either way:** the owning company's invoice and the shop company's Purchase Invoice. With the box unticked, nothing but the line on the order tells the shop company's staff ahead of the hand-over that their shelf is empty.
- **For this the practice system links the two companies** as the suite's scripts do on a real site (`business_companies.py`, `company_tax.py`, `transfer_prices.py`). A system built before this walk gets it with `prepare.py --only-product-cycle`.

**A sixth walk**, the same day, came after the owner merged the one piece that had waited for him: the PIM writing a pack's number of pieces to the units of its ERPNext Item (PIM pull request 134, D77's second part), which until then had only its own tests. The new journey is `the_pim_tells_erpnext_how_many_are_in_a_carton`. Two full runs had 286 checks in 33 journeys each, and every line was as it should be, on a system built for this walk on which only the new journey had run before, with the PIM's main after that merge (`bc17de7`) and its pull request 136, which changes a test helper and words only, and the store app's main (`a731da6`). Nothing had to be repaired. What it showed:

- **Without the box, ERPNext hears nothing of a pack, and says so to the buyer.** An order for two cartons was refused with "UOM Carton has no conversion factor in Item". That is the gap this piece closes.
- **With the box ticked, a pack saved from then on is on the stock item at once.** A pack saved before waits for the press Tell ERPNext about these packs, which only a person who may have the PIM make stock items can use. The stock item gets a line saying where the unit came from.
- **ERPNext's own numbers win.** A unit already on the stock item with another number was left alone, and the page said both numbers and who decides. A unit ERPNext does not have was not made. A second pack with the same word and another number was refused.
- **Then buying works as ERPNext means it:** two cartons at 240.00 each were ordered as 48 pieces at 10.00, and 48 came in.
- **Nothing is taken back** when the box is unticked again: the rows stay on the stock item.

**A seventh walk**, the same day, came from staging itself. The door for customers' requests was switched on there for the first time and could not be: that one Medusa store holds two shops of two teams, its sales surfaces all sell for one company, and three companies are paid there. The door knew one login and one company for a whole store, and the store could not even be given that company ("... names X alone as the company that sells at this store"). The repair is the store app's pull request 156; the new journey is `two_shops_of_one_store_each_have_their_own_door`, 10 checks, all as they should be at the first run. Two full runs then had 296 checks in 34 journeys each, every line as it should be, with the store app's main as it stands with that pull request (`709113e`), and the PIM's main (`bc17de7`) with its pull request 136. What it showed:

- **Staging's own case is saved now.** With every sales surface of the practice store selling for the one company and accounts of three listed, a System Manager gave the store its Company for Orders.
- **A store that holds several shops needs none.** Each shop's line names its login and its shop or store, the box is ticked, and the store itself has no login, no company and no warehouse for requests.
- **Each line lands in its own books.** Matlao's four pairs of gloves stood in Consolidated Businesses' books at its shop, the web shop's five fans on CETECH Ghana's own draft Material Request, each with its sales channel.
- **Another shop of the same store is another shop.** The web shop could not send, change or take back Matlao's line, was not told where it stands and could not finish it; asked about both numbers, it was told of its own only. Matlao was told nothing of the web shop's.
- **What the save refuses:** a login without its shop or store, one login for two shops, a warehouse for goods still to be checked, and a login that a shop of another store uses.
- The practice system has one more login for this, the web shop's team (`shop_web` in `prepare.py`); a system built before this walk gets it with `prepare.py --only-product-cycle`.

The lesson is about the practice system as much as the code: its store named two companies under its sales surfaces and had one shop at the door, so it could not meet what staging met in its first minutes. A practice set-up proves only the shapes it has.

**Not walked:** anything an AI provider does (the practice system has no key and no stand-in: reading photos and papers, suggestions, words written by AI), the note under the bell for whoever wrote a request down (no worker runs here, on purpose: the journeys run the store app's rounds themselves and a worker beside them would send on its own; to see such a note once, run `docker exec -w /home/frappe/frappe-bench journeys-bench bench worker --queue default --burst`, which does what waits and ends), the screens of both apps in a browser, the hourly rounds by the clock (the journeys call them), a pack of several pieces or a product with versions through this cycle, WooCommerce shops, the storefronts themselves, real Paystack, printing, email leaving the system (one journey sees ERPNext's email to the person who asked for goods waiting in the queue), a Request for Quotation sent to a supplier, goods bought in another currency, the daily jobs by the clock (the journey calls the re-order job itself), and rights as they stand on production.

**Not walked of the second round:**

- Pictures refined by AI (PIM D78). It needs an AI provider that changes a picture, and the practice system has neither a key nor a stand-in.
- Of several companies selling one product, walked since the fourth walk: a basket with goods of two sellers and one payment for it, a seller in US dollars, two sellers asking different prices, an order line that carries a company's SKU (no shop sends one; the store app's own tests read one), and goods that passed to the second company going back to the first. The goods passing to the second company for its order are walked since the fifth walk, both by hand and ordered by the store app.
- A line without names through the Medusa shop's own door. The journey tries that door first and takes the second shop's when the connection cannot be saved.
- The collection steps of a WooCommerce shop and the Delivery Engine, and an order past a last day that the Delivery Engine named ("ask the shop before putting the goods back"). An order past a last day the store app counts is walked since the third walk.
- The other reasons a paid order is left for a person: a draft that a person changed, a part refund, a card charged in another currency, goods of two companies with one payment, a payment that Paystack itself does not agree with, and any order of a WooCommerce shop.
- The store app refusing a warehouse of the type Receiving as a shop's shelf. On 26 December it still took one; the type is set by [`erpnext/buying`](../../erpnext/buying/README.md), and the store app's part was being added that day.
- Four things that were being repaired or added in the apps while this walk was done, and were not in their folders yet: a delivery wish for one sales channel, and wishes told without the hold box; a shop taking its line back with `quantity: 0` (walked since the third walk); the Delivery Engine's own last day to collect; goods bought at the market no longer counted as coming.

## The toothbrush of the staff path: records, not a journey

26 December 2026. The owner's proof of the guided staff path ([the walk on staging](../../docs/runbooks/STAFF_PATH_ON_STAGING.md) has his tests A to G in short) uses one made-up toothbrush that comes in two colours, among enough look-alikes that the first row of a list is never the right one by luck. `toothbrush.py` puts those records on a practice system that `start.sh` built. It walks nothing and checks nothing: the tests are a person's work, or a browser's, through the pages.

```bash
docker exec -w /home/frappe/frappe-bench/sites journeys-bench \
  ../env/bin/python -W ignore /suite/sites/journeys/toothbrush.py journeys.localhost --this-is-a-test-site
```

It makes only what is missing, by name, as the login whose work it is and with the functions behind the pages. A second run makes nothing, and a record a person has walked on with is left as that person left it. A walk uses things up: general details are finished once and a carton is received once. `--again 2` makes the five toothbrushes, their stock items, the arrivals warehouse, the order, the quantity steps and the second seller's prices a second time, with "2" in every name (`Journeys toothbrush Classic 2`, `J-TB2-CLA-BLUE`, `Journeys Toothbrush Arrivals 2 - CB`). On a system whose bench reads the suite from another folder than yours, copy `sites` into the container first (`docker cp sites journeys-bench:/tmp/mine/`) and run the copy.

| Record, by its exact name | What it is | Tests |
|---|---|---|
| Product **Journeys toothbrush Classic**; stock items `J-TB-CLA-BLUE` and `J-TB-CLA-GREEN` | The toothbrush of the proof, at "nothing done but its name": kind `j_toothbrush` with the colour choice `j_colour` (blue, green), no photo, no version chosen yet. Its two stock items are there for the walk to take up, each kept in pieces | A, B, C, G |
| **Journeys toothbrush Compact** (`J-TB-COM-...`) | Photos only: four drawn photos from a start with photos (the pack from the front and the back, the brush from the front and the side), nothing else | C, G |
| **Journeys toothbrush Travel** (`J-TB-TRA-...`) | General details done: both versions, three ways of selling, a company SKU for Consolidated Businesses on each | C, G |
| **Journeys toothbrush Sensitive** (`J-TB-SEN-...`) | As Travel, and the words for Ghana in English written, with ten search phrases, and approved for the Matlao shop | C, D, E |
| **Journeys toothbrush Whitening** (`J-TB-WHI-...`) | Sent for checking: it waits for the Reviewer | E, G |
| Eight look-alikes: **Journeys toothbrush Kids**, **Charcoal** and **Journeys toothpaste Classic** (drafts) and **Journeys electric toothbrush** (sent for checking), all by `editor`; **Journeys toothbrush Bamboo**, **Classic Soft** (drafts), **Journeys tooth floss** (its words for Ghana wait for a Manager) and **Journeys toothbrush holder** (sent for checking), all by `editor_two`. Stock items `J-TC-TOOTHPASTE-CLASSIC`, `J-TC-ELECTRIC-TOOTHBRUSH`, `J-TC-TOOTH-FLOSS`, `J-TC-TOOTHBRUSH-HOLDER` | So that every list holds several rows that look right: an Editor's unfinished work, a Reviewer's and a Manager's queue, and a search for "toothbrush" | A, C, E, G |
| Photos without a name, by `editor_two` (file `journeys-photos-without-a-name.png`) | A start from photos that nobody finished, in another person's name | C, G |
| On every toothbrush stock item: units **Piece**, **Pack** (6) and **Carton** (72), bought by the carton; barcodes `<code>-P` for the piece and `<code>-6` for the pack | A carton of 12 packs of 6 pieces. In the PIM the ways of selling are 1 piece, **Pack of 6** and **Carton of 72** | B, F |
| Warehouse **Journeys Toothbrush Arrivals - CB** | Empty, of the type Receiving, for this carton alone: what arrives there can be counted without any other goods in the way. The shelf **Stores - CB** holds none of the toothbrushes either | B |
| Purchase Order of `buyer` for 1 Carton of `J-TB-CLA-BLUE` at 216.00 from the practice supplier, into the arrivals warehouse, submitted | The receipt path for one good carton: receive 72 pieces, move them to the shelf. A part or damaged delivery is the walk's own doing | A, B |
| Till **Consolidated Businesses Till** (it was there; sells from Stores - CB) with prices on the shop's list: piece 6.00, pack 33.00 for every toothbrush but `J-TB-CLA-GREEN`, which has none | The till can sell a pack by its barcode once the goods are on the shelf. Until then: no stock. The green one: no price | B |
| Pricing Rules **Journeys toothbrush, J-TB-CLA-BLUE from 11 to 20** (5% off) and **from 21 to 30** (10% off) | The last quantity step ends at 30 pieces, so 30 and 31 can be compared | F |
| Price List **Journeys second seller (incl. VAT)** with piece 6.50 and pack 36.00 for `J-TB-CLA-BLUE` | What CETECH Ghana, the second company, asks in the same shop. Nothing reads it until a System Manager adds the lines of Who Sells in Each Shop | D |
| PIM Places **ghana** (English) and **togo** (English and French), switched on; the sales surface `medusa_cb` (the Matlao shop) starts its words in Ghana, in English | Words for Ghana in English, and a copy for Togo in French with no location | D, E |
| Delivery set-up for **Ghana** on the practice store, checked (the one an earlier journey left; made only where none counts). **None for Togo** | A destination with a delivery set-up and one without | D |
| Login `editor_two` (PIM Editor) | A second Editor: two people at one field, and drafts that are somebody else's | C, G |

The first page each of them meets after signing in was set with [`erpnext/staff/first_pages.py`](../../erpnext/staff/README.md) on 26 Dec 2026: Orders and Shops for sales, buying, stock and accounts, and the till for the cashier. The practice system's till role is named Journeys Cashier, not CETECH POS Cashier as on the real sites, so the cashier's page was set with `--only "Journeys Cashier" --also "Journeys Cashier=/desk/point-of-sale" --apply`. A practice system built anew has none of this until the script is run on it.

The password of every login is the practice one in `prepare.py`. The people: `editor`, `editor_two`, `reviewer`, `manager` (PIM); `sales`, `owner_staff`, `cashier`; `buyer`, `buying_manager`; `storekeeper`, who is the warehouse receiver (Stock User and Quality Manager: receipts, inspections, moves to the shelf); `accounts`; `prices`, who may set a selling price; `system`.

**Left as it was, on purpose.** No box on the shop's connection and none in PIM Settings is ticked: holding a new product for want of a delivery set-up, several companies selling one product, saying where wholesale begins and each shop's own words are as the system had them, so a walk sees the real switch and ticks it as the person who may. No second till: the journeys take the newest till of the shop company, and a new one would become theirs. No re-order level on a toothbrush: ERPNext's daily look, which a journey calls, would raise a request for it on a system others share; the walk gives `J-TB-CLA-BLUE` its level when it gets there. No customer's request, no receipt, no sale, no order and no payment: those are the tests themselves. And nothing on the Classic says that it is meant for an online shop: the PIM holds no such answer before a shop is chosen for a product, which is the walk's third step.

**Not there at all.** Anything an AI provider does (a delayed answer after changing market in C, one picture done again in D): the practice system has no key and no stand-in. A failed till check (B) and a send that fails (E) are faults to bring about, not records; `store_line.py` cuts the line to Medusa. A trade buyer (F) is made at Medusa by the walk.

**How far this is proven.** Run on the shared practice system on 26 December 2026 with the PIM's and the store app's working folders of that hour (PIM after 0.38.0 with the staged product page unfinished, store app 0.32.0). A second run made nothing. Read back as the people: the Editor's unfinished work held the look-alikes before the Classic, the Reviewer's queue three products, the Manager's the floss; the till's own search found the piece at 6.00 and the pack at 33.00 by their barcodes, with no stock, and the green one without a price. `--again` was tried with everything rolled back, not kept. No test of A to G was walked with these records by this file's author. Later that day sets 4 to 7 were made and kept, and [the walks](walk/README.md) E, A and D were run on them: they are used up.

## The files

| File | What it does |
|---|---|
| `start.sh` | Builds the whole system, and throws it away |
| `prepare.py` | Companies, tax, till, people, goods, the store connection and buying. It runs the same scripts as production, so a fault in one shows here first. `--only-buying` adds the buying part to a system built before 26 December 2026, and `--only-product-cycle` the logins and the second shop of the product cycle's journeys, and the link between the two companies by which goods pass from one to the other |
| `medusa.py` | What a shopper, the shop's staff and Paystack do at Medusa |
| `pretend.py` | The pretend Paystack, and the place where Medusa's messages arrive |
| `store_line.py` | The line between the Bridge and Medusa, which a journey can cut |
| `toothbrush.py` | The records of the staff path's proof: one toothbrush in five states, its look-alikes, its carton on order. Not a journey |
| `journeys.py`, `till_screen.js` | The journeys |

The scripts that write refuse a site without `allow_tests`. The keys in these files are the made-up ones of Medusa's own test workflow.

## Things that cost time

- ERPNext adds the Sales Channel to its documents in the background. Without a worker nothing can be booked, so `prepare.py` runs one until the work is done.
- A Medusa shop sells every product of the companies it sells for. The PIM's list of places does not take one out; **Not Sold On** does.
- At the till's screen a cashier must be able to read Customer Group, once the customer has one.
- A customer without a Customer Group, or whose group has a price list of its own, was charged tax on top of the shelf price at the till's screen until 27 December 2026 (store app `tills.party_details`). A sale made by a journey never showed it: the screen chooses the tax itself.
- What the till's screen puts in the cart is not what a sale made in Python holds. Three money faults of the till were found by selling on the screen and reading the cart's line and the books: the wrong company's cash for the change, tax on top of tax, and one piece for a scanned pack. Sell on the screen before saying that the till is right.
- A web server that started before the apps changed answers 500 with `ImportError` for what is new in them, while the same call made by a journey itself works. Have it read the code again, as above.
- A journey that needs a record another journey left makes it itself when run alone. The journeys of the one product do so by walking those before them.
- The journeys sell more than they take in, and leave orders that hold goods. After a few runs on one system Medusa refuses the first basket ("insufficient_inventory", HTTP 400) and four journeys stop there. A run now fills the shelves first, where a shopper can buy fewer than half of what the goods began with, and says so in its first line.
- No worker runs here. Work the store app hands to a worker (a paid order's submit, for one) waits in the queue for ever, so a journey takes the job off the queue and does it itself, as the worker would.
- The store app's first page leaves out a group that holds nothing. A journey that reads "Waiting to be collected" must take "not there" for none.
- ERPNext refuses a Delivery Note for want of stock, and never a Sales Order. A journey that expects a submit to be refused for goods that are gone waits in vain.
