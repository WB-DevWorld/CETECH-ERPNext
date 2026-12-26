# Journeys: whole pieces of business, from the shopper to the books

Each app's own tests stop where the app stops. These go on: a product from an editor to two shops, an order from a real Medusa to the invoice, a day at the till. They run on a practice system on one machine, with a real CETECH Medusa and a pretend Paystack. Nothing in them reaches a real shop, a real payment or a real person.

On 25 December 2026 the first walk found six faults that some 2,600 tests had not ([Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139)).

## Run them

You need Docker, Node, pnpm, about 6 GB of disk, and a folder each with `cetech_pim`, `cetech_commerce_bridge` and `CETECH_Medusa` at the versions to try.

```bash
sites/journeys/start.sh <cetech_pim> <cetech_commerce_bridge> <CETECH_Medusa>     # about 4 minutes
docker exec -w /home/frappe/frappe-bench/sites journeys-bench \
  ../env/bin/python -W ignore /suite/sites/journeys/journeys.py journeys.localhost # about 2 minutes
sites/journeys/start.sh --stop                                                    # throws everything away
```

Name one or more journeys after the site to run only those. A run ends with 1 when a line is not as it should be. They may be run again on the same system.

The till's own screen, in a browser, after a run of the journeys, which leave a shift open (needs Playwright with Chromium):

```bash
node sites/journeys/till_screen.js "$(docker inspect journeys-bench --format '{{.NetworkSettings.Networks.journeys.IPAddress}}')"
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
| `a_day_at_the_till` | Shift, scan, cash, Mobile Money, a return, closing, the Sales Channel in the books |
| `the_last_piece` | Sold online and at the till at once |
| `wholesale` | Quotation, order, 30 days to pay, credit limit, the price for ten in two parts |
| `goods_are_bought_for_a_request` | Shop staff ask for goods we have none of; two suppliers are asked, the cheaper gets the order; the goods come in two parts, two of them damaged, are checked, wait, and reach the shelf, the till and Medusa; the bill, the return and the books |
| `bought_at_the_market_for_cash` | With the rule that a bill needs an order and a receipt: what is refused, and the one bill that takes the goods in and is paid from the cash box |
| `stock_that_runs_low_asks_for_more` | A sale at the till takes an Item under its re-order level; ERPNext's daily look asks for more, once |
| `a_carton_is_twelve_packs` | Bought by the carton, kept in pieces, sold at the till by the piece and by the pack, each with its barcode and price |
| `the_price_follows_the_landed_cost` | Freight and duty raise the cost, and the selling price follows (PIM D71): cost, 30% and tax |
| `a_customer_asks_for_goods_we_have_none_of` | A sales person writes down what two customers asked for; one draft Material Request; one request closed without goods; the buyer orders; one piece comes broken, goes back and is replaced; the customer is told only when all of hers are on the shop's shelf, and buys them at the till |
| `a_customer_asks_for_a_product_new_to_us` | The request waits for the product; an Editor adds it and is shown the same product twice; the PIM makes the stock item; General details are done and the company SKU; the Item on the request; bought at the market for cash; arrived and told |
| `the_till_sells_it_before_the_web` | Can the till sell it? says what is missing; with a price it says yes; sold at the till while no online shop has it |
| `what_the_pack_says_is_checked_by_a_person` | Stage 1 with the AI off: a prompt of the library for its own use only; a photo and the barcode at check-in; the source text put together, corrected and checked |
| `words_for_one_shop_and_not_the_other` | Words and ten search phrases for one shop, a copy for a second shop, a Manager's check, and what the store app is given for each shop |
| `a_new_product_waits_for_the_delivery_set_up` | The product through the PIM; held at Medusa for want of a delivery set-up, then of a pick-up choice; the choices read from the real Medusa; it goes by itself; ordered, paid, a Delivery Note |
| `the_shops_door_for_what_customers_ask` | Over HTTP, with a shop's own login: who is let in, a request written down once, another shop's number, what is missing, and where a request stands |
| `companies_kept_apart` | Staff of one company, against another's records and reports. Needs the records of the others |
| `the_store_does_not_answer` | A store that is down, and an answer that is lost |

The buying journeys act as a buyer, a head of buying, a storekeeper and an accounts person, each with the fewest roles the work takes (`PEOPLE` in `prepare.py`). Three of them run with Buying Settings as production gets them (an order before a receipt or bill, a receipt before a bill) and put them back afterwards. What they taught about ERPNext is in [`erpnext/buying/README.md`](../../erpnext/buying/README.md).

**One product from the request to the hand-over.** Five of these journeys are one product's whole cycle, each taking up the product as the one before left it: a customer asks for a product new to us, the till, what the pack says, words for one shop, the delivery set-up and the hand-over. Run together they walk one lantern. Named alone, a journey first walks those it needs, and says so. Each is done by the login whose work it is: a sales person, an Editor, a Reviewer, a PIM Manager, a buyer, an accounts person, whoever sets prices, a cashier and a System Manager. Every switch a journey ticks is unticked again when it ends, as on a shop that has not asked for it.

They were first walked on 26 December 2026, with both apps as they stood that morning, unreleased. What they found is in the [launch readiness](../../docs/status/LAUNCH_READINESS.md). One line of `the_shops_door_for_what_customers_ask` is not as it should be until the store app is repaired: a Medusa shop that is paid for several companies cannot be given the company its customers' requests are for.

**Not walked:** anything an AI provider does (the practice system has no key and no stand-in: reading photos and papers, suggestions, words written by AI), the note under the bell for whoever wrote a request down (no worker runs here), the screens of both apps in a browser, the hourly rounds by the clock (the journeys call them), a pack of several pieces or a product with versions through this cycle, WooCommerce shops, the storefronts themselves, real Paystack, printing, email leaving the system (one journey sees ERPNext's email to the person who asked for goods waiting in the queue), a Request for Quotation sent to a supplier, goods bought in another currency, the daily jobs by the clock (the journey calls the re-order job itself), and rights as they stand on production.

## The files

| File | What it does |
|---|---|
| `start.sh` | Builds the whole system, and throws it away |
| `prepare.py` | Companies, tax, till, people, goods, the store connection and buying. It runs the same scripts as production, so a fault in one shows here first. `--only-buying` adds the buying part to a system built before 26 December 2026, and `--only-product-cycle` the logins and the second shop of the product cycle's journeys |
| `medusa.py` | What a shopper, the shop's staff and Paystack do at Medusa |
| `pretend.py` | The pretend Paystack, and the place where Medusa's messages arrive |
| `store_line.py` | The line between the Bridge and Medusa, which a journey can cut |
| `journeys.py`, `till_screen.js` | The journeys |

Both scripts that write refuse a site without `allow_tests`. The keys in these files are the made-up ones of Medusa's own test workflow.

## Six things that cost time

- ERPNext adds the Sales Channel to its documents in the background. Without a worker nothing can be booked, so `prepare.py` runs one until the work is done.
- A Medusa shop sells every product of the companies it sells for. The PIM's list of places does not take one out; **Not Sold On** does.
- At the till's screen a cashier must be able to read Customer Group, once the customer has one.
- A customer without a Customer Group is charged tax on top of the shelf price at the till.
- A web server that started before the apps changed answers 500 with `ImportError` for what is new in them, while the same call made by a journey itself works. Have it read the code again, as above.
- A journey that needs a record another journey left makes it itself when run alone. The journeys of the one product do so by walking those before them.
