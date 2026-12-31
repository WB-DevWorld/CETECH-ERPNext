# WooCommerce journeys: a shop's whole business, from the PIM to the shopper and back to the books

The [journeys beside this folder](../journeys/README.md) walk a Medusa store. These walk a WooCommerce shop: a real WordPress with WooCommerce on one machine, beside ERPNext with the PIM and the store app. Nothing in them reaches a real shop, a real payment or a real person.

On 26 December 2026 the first walk found one fault that the store app's own tests had not: an order the shop's staff changed after its draft Sales Order was made told nobody ([Bridge 166](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/166)). It also showed that a product with choices stays "unavailable" at the shop until a person enables each choice, which the staff guide now says.

## Run them

You need Docker, about 10 GB of disk, a folder each with `cetech_pim` and `cetech_commerce_bridge` at the versions to try, and one folder with the downloads: `woocommerce.zip` and, when wanted, `acf.zip` (Advanced Custom Fields), `rankmath.zip` (Rank Math SEO), `scf.zip` (Secure Custom Fields), `product_details.zip` (our plugin CETECH Product Details), `paystack.zip` (Paystack's own plugin for WooCommerce, there under the name `woo-paystack`) and `storefront.zip` (the Storefront theme), each from `downloads.wordpress.org`, and `wp-cli.phar` from WP-CLI's releases on GitHub. WordPress itself comes with its Docker image.

```bash
sites/woo_journeys/start.sh <cetech_pim> <cetech_commerce_bridge> <folder with the downloads>   # about 10 minutes
docker exec -w /home/frappe/frappe-bench/sites woo-bench \
  ../env/bin/python -W ignore /suite/sites/woo_journeys/journeys.py woo.localhost              # 4 to 6 minutes
sites/woo_journeys/start.sh --stop                                                            # throws everything away
```

Name one or more journeys after the site to run only those. A run ends with 1 when a line is not as it should be. They may be run again on the same system: a check of how something first arrives (a hidden draft, no price yet) is then named with `--` and not counted, and goods are received when the open orders of earlier runs hold most of them.

Repairs of the apps count at once, because the bench uses your folders. Only the web server, which takes the shop's messages and serves the pictures the shop fetches, keeps the code it started with:

```bash
docker exec woo-bench bash -c 'kill -HUP "$(cat /tmp/woo-web.pid)"'
```

After the machine itself restarts, the four containers are stopped and the web server with them. Start them, then the web server; without it the journey of the shop's signed messages fails with 503, which is the set-up and not the apps:

```bash
docker start woo-db woo-redis woo-bench woo-shop
docker exec woo-bench rm -f /tmp/woo-web.pid
docker exec -d -w /home/frappe/frappe-bench/sites woo-bench \
  ../env/bin/gunicorn -b 0.0.0.0:8000 -w 3 -t 120 -p /tmp/woo-web.pid "frappe.app:application_with_statics()"
```

## What is walked

| Journey | From, to |
|---|---|
| `the_shop_is_connected_and_nothing_is_sent_until_allowed` | Test the connection with a real key; a change waits while Sending to This Store Is Allowed is unticked and says why; a PIM Manager may not tick it; a System Manager's tick lets it go |
| `a_product_from_the_pim_reaches_the_shop` | Editor, reviewer and manager in the PIM; the store plan; Send missing categories and Send to the store; read back at the shop: a hidden draft with name, SKU, descriptions, category under its parent, attribute and the picture the shop fetched; no price, no stock; pressing again makes no second product |
| `prices_and_stock_follow_erpnext` | The price list's price and what may be sold reach the shop; a changed price and received goods follow; a round with nothing new sends nothing; the product stays a draft |
| `a_person_publishes_it_and_a_visitor_sees_it` | Shop staff publish it; the page a visitor gets has the price, the stock and the button to buy |
| `a_change_in_the_pim_reaches_the_shop` | Words nobody approved are refused; approved again, they reach the same product, which stays published with its price and stock |
| `a_product_with_colours` | One product with two colours, each its own Item, SKU, price and stock; publishing the main product is not enough until each colour is enabled; a guest buys the blue one and the draft Sales Order asks for the blue Item |
| `a_products_details_fill_the_shops_own_sections` | A product of one of the PIM's ready-made kinds, with Send Product Details ticked: each detail in the shop's field of the same code, the key features, and the sections a visitor reads; without the tick nothing there changes. Walked only when the shop has `product_details.zip` (the store app's plugin CETECH Product Details, `shop_helpers/build_product_details.py`) |
| `an_approved_product_goes_on_sale_by_itself` | With Send Approved Products by Themselves and Put New Products on Sale by Themselves ticked: a product goes from its approval to the shop with nobody pressing, arrives as Pending review with its mark, and waits there while a price, stock or a checked delivery set-up is missing; complete, it goes on sale and a visitor can buy it; shop staff take it off and it stays off; a change goes after its approval and not before; a product with two colours, of which one is in stock; unticked, the rest is left to a person. Skipped where the store app does not have the boxes yet (0.38.1 and older) |
| `a_guest_buys_and_the_order_reaches_erpnext` | A basket with a changed quantity and a product the shop made itself (its SKU is its Item code), the delivery choices, the total; the shop's Order received page; the draft Sales Order: lines, prices, delivery charge, tax inside the price, customer, address, company, shelf, sales channel, the customer's note; a second reading makes no second draft; the stock round does not give the sold pieces back to the shop |
| `erpnext_delivers_and_the_shop_is_told` | Submit, reserve, Delivery Note, the shop's order Completed, the piece counted once, the next reading asks nothing |
| `the_same_order_arrives_twice` | The real shop's own signed messages kept once and made into one draft; the same message three times; a forged one turned away; a reading on top: one Sales Order |
| `a_payment_taken_online` | An order as a payment plugin leaves it: reference and day paid kept, a draft Payment Entry when a person submits the Sales Order; no reference, or a reference used twice, waits for a person; The payment is right |
| `a_payment_through_paystacks_own_plugin` | The real plugin, with Paystack's answers stood in: a guest is sent to Paystack and has not paid; a message Paystack did not sign; Paystack's signed message alone, as when the customer closed the browser; the same message again and the customer coming back; a declined card; declined first and paid with another card on the same page; a second payment page beside the first, paid on the first, and paid on both; cancelled for lack of payment and paid after all; paid with no message from Paystack, cancelled by the shop, and brought in by a manager with the reference; paid on one page and refused on another, where the plugin calls the paid order Failed and ERPNext asks a person; Paystack's message and the customer's return in the same second, where the store app's shop helper keeps the goods from leaving the stock twice; a message about a payment of another shop on the same account; too little paid, where the plugin puts the order on hold and ERPNext lets a person compare the money before any Sales Order, also when shop staff set it to Processing; the store app's own check with Paystack finding the plugin's payments, one that agrees and one that does not. Skipped when `paystack.zip` was not there. Needs the store app after 0.37.3 |
| `orders_not_paid_cancelled_refunded_or_changed` | Pending, failed and cancelled orders get no Sales Order; paid later, it is made; cancelled, refunded in part or changed by shop staff after the draft: a person is told, and nothing is changed behind their back; a product ERPNext does not know stops the whole order and names the SKU |
| `mobile_money_that_the_shops_staff_confirm_by_hand` | A guest pays by WooCommerce's own bank transfer, here named Mobile Money (manual): the order is on hold with no day paid, ERPNext makes no draft, says nothing is to be packed and counts its pieces as taken; set to Processing by shop staff, WooCommerce gives it its day paid and the draft is made; "payment complete" with a reference, as a payment method's staff page says it, and the draft names the reference; the same reference on a second order waits for a person; cancelled while it waited, nothing was ever made; an order paid at once gets its draft at the first reading. Needs the store app 0.34.0 or newer |
| `a_sale_at_the_shops_own_till` | An order as WooCommerce's own Point of Sale leaves it (made by `pos-rest-api`, paid, completed) and one as the till plugin Vitepos marks its own (the order's hidden field `_is_vitepos` = Y, which the shop's list of orders gives): the reading leaves both out and says so, a web order beside them gets its draft; with Make Draft Sales Orders for Till Sales Too ticked, the next sale of each kind becomes a draft that says the customer already has the goods. Needs the store app 0.34.0 or newer |
| `the_shop_does_not_answer` | The shop answers 503: a price waits as Will Retry with its next time, the order reading stops and says so; when the shop is back the change goes once and the order placed before is read |

## What they leave out

- **The Delivery Engine.** The plugin belongs to its own project and is not installed here. Its walk is done on the staging shop ([the runbook](../../docs/runbooks/WOOCOMMERCE_SHOP_ON_STAGING.md)).
- **A payment company.** Paystack is never asked. Its own plugin can be on the practice shop, and `practice-only.php` answers it in Paystack's place, from what a journey says Paystack holds; the plugin's checks, its signature test and what it does with the order are the real ones. Whether a real account is set up rightly (keys, the address for Paystack's messages) is seen only with that account. Beside it the practice shop has cash on delivery, and WooCommerce's own bank transfer under the name Mobile Money (manual) for the journey of money a person confirms. In `a_payment_taken_online` the order is written by shop staff as a payment plugin would leave it.
- **The real shop's theme and plugins.** The practice shop wears Storefront and has WooCommerce alone. What a real shop's theme and plugins do to a product page or a checkout is seen on the staging shop only.
- **A till.** No Point of Sale is opened and Vitepos is not installed. A till sale is written by shop staff as WooCommerce's own till would leave it, or with the one field Vitepos marks its sales with; an order written that way says `rest-api` for how it was made, where Vitepos leaves that empty.
- **A browser.** The shopper uses the Store API, which is what WooCommerce's own cart and checkout pages call. No page is clicked.

## How the practice shop differs from a real one

`practice-only.php` is a must-use plugin for this shop alone, and says in its first lines never to put it on a real shop. It lets the shop reach the practice ERPNext on the same machine (WordPress refuses private addresses and unknown certificates), answers 503 for some seconds when a journey asks for an outage, and runs the shop's background queue on request, because a shop without visitors never runs it.

Learned while building it: WooCommerce loads only the API a request is for. A message (webhook) sent "at once" inside a checkout request cannot read the order, and carries WooCommerce's own error in place of it, signed as usual. A real shop sends from its background queue, where the order is read rightly; the practice shop does the same.

## Files

- `start.sh`: MariaDB, Redis, the bench, WordPress behind https with a certificate authority of this machine alone, WooCommerce set for Ghana and cedis, a Read and Write key kept on this machine.
- `prepare.py`: the companies, people and tax of the Medusa journeys' `prepare.py`, then the Ghana market by the store app's own go-live script (`dev/go_live/ghana_setup.py`), the shop's connection, the goods.
- `shop.py`: the shop as its staff (the REST API with the practice key), as a visitor (a page) and as a customer (the Store API) meet it.
- `journeys.py`: the journeys. Where the app offers staff a button, the function behind it is called as the login whose work it is.
