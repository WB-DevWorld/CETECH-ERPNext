# Journeys: whole pieces of business, from the shopper to the books

Each app's own tests stop where the app stops. These go on: a product from an editor to two shops, an order from a real Medusa to the invoice, a day at the till. They run on a practice system on one machine, with a real CETECH Medusa and a pretend Paystack. Nothing in them reaches a real shop, a real payment or a real person.

On 25 December 2026 the first walk found six faults that some 2,600 tests had not ([Bridge 139](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/139)).

## Run them

You need Docker, Node, pnpm, about 6 GB of disk, and a folder each with `cetech_pim`, `cetech_commerce_bridge` and `CETECH_Medusa` at the versions to try.

```bash
sites/journeys/start.sh <cetech_pim> <cetech_commerce_bridge> <CETECH_Medusa>     # about 4 minutes
docker exec -w /home/frappe/frappe-bench/sites journeys-bench \
  ../env/bin/python -W ignore /suite/sites/journeys/journeys.py journeys.localhost # about 1 minute
sites/journeys/start.sh --stop                                                    # throws everything away
```

Name one or more journeys after the site to run only those. A run ends with 1 when a line is not as it should be. They may be run again on the same system.

The till's own screen, in a browser, after a run of the journeys, which leave a shift open (needs Playwright with Chromium):

```bash
node sites/journeys/till_screen.js "$(docker inspect journeys-bench --format '{{.NetworkSettings.Networks.journeys.IPAddress}}')"
```

Repairs of the apps count at once, because the bench uses your folders. Only the web server, which takes Medusa's messages, has to be started again: build once more.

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
| `companies_kept_apart` | Staff of one company, against another's records and reports. Needs the records of the others |
| `the_store_does_not_answer` | A store that is down, and an answer that is lost |

**Not walked:** WooCommerce shops, the storefronts themselves, real Paystack, printing, email, and rights as they stand on production.

## The files

| File | What it does |
|---|---|
| `start.sh` | Builds the whole system, and throws it away |
| `prepare.py` | Companies, tax, till, people, goods and the store connection. It runs the same scripts as production, so a fault in one shows here first |
| `medusa.py` | What a shopper, the shop's staff and Paystack do at Medusa |
| `pretend.py` | The pretend Paystack, and the place where Medusa's messages arrive |
| `store_line.py` | The line between the Bridge and Medusa, which a journey can cut |
| `journeys.py`, `till_screen.js` | The journeys |

Both scripts that write refuse a site without `allow_tests`. The keys in these files are the made-up ones of Medusa's own test workflow.

## Four things that cost time

- ERPNext adds the Sales Channel to its documents in the background. Without a worker nothing can be booked, so `prepare.py` runs one until the work is done.
- A Medusa shop sells every product of the companies it sells for. The PIM's list of places does not take one out; **Not Sold On** does.
- At the till's screen a cashier must be able to read Customer Group, once the customer has one.
- A customer without a Customer Group is charged tax on top of the shelf price at the till.
