# The live shop's orders into ERPNext: reading only

How production begins to read the orders of the live WooCommerce shop, and how staff deal with them each day. Nothing in this page writes to the shop.

**State of this page.** RECOMMENDED, not yet done. The owner gave his word on 26 December 2026 for **reading orders only**. Rule 5 of this repository stands for everything else: nothing is sent to the live shop, and no box that sends is ticked, without his word for that step. The connection's row is number 4 in the [connection register](../CONNECTIONS.md).

What is proven, and where: every step below is walked on a practice system with a real WooCommerce ([sites/woo_journeys](../../sites/woo_journeys/README.md)). The order part is walked on the staging shop by [its own page](WOOCOMMERCE_SHOP_ON_STAGING.md), part B, before anything here is switched on.

## Why reading cannot change the shop

- The key is made for **Read**. WooCommerce refuses every change that comes with it.
- **Sending to This Store Is Allowed** stays unticked, the shop's External Instance in the PIM stays on **Outbound Mode** Disabled, and no sending box is ticked. Each of the three alone stops every change.
- **Test the connection** and the order reading only ask; they send nothing.

## Before

1. Production runs a store app that holds [pull request 166](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/166). Order reading is never ticked on an older version: a fault in order reading was repaired in 0.26.1, and 166 is newer still.
2. Part B of the staging walk is done, and nothing differed that is still open.
3. If the shop is to be restarted with its orders removed, reading begins after the restart. See "If the shop is restarted" below.
4. A person with the role Sales Manager is there to do the daily check from the first day.
5. The shop's own till is known. A WooCommerce shop can sell at a till of its own, and WooCommerce writes each such sale among the shop's orders. From the store app with [pull request 167](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/167), a sale at WooCommerce's own Point of Sale (an order made by `pos-rest-api`) and a sale at the till plugin Vitepos (an order with the hidden field `_is_vitepos` = Y) are left out when orders are read, and **What the Last Reading Found** says how many were. The box **Make Draft Sales Orders for Till Sales Too** on the connection stays unticked in step 0. Two things are read before step 4. First, whether the shop has such sales: at the shop, WooCommerce > Orders, the box **All sales channels**, choose **Point of Sale**; `SUMMARY.json` of [a copy of the shop's orders](../../sites/shop_orders_copy/README.md) counts the same under `by_how_it_was_made`, and both kinds of till under `sold_at_the_shops_own_till`. Second, whether the shop's till is another plugin: it marks its sales with a word of its own, and until that word is in the store app its sales are read like web orders, each with a draft Sales Order for goods the customer has carried home. Whether a shop's till sales are booked in ERPNext is the owner's decision; the box is there for it, and it is ticked before the shop's stock figures come from ERPNext. The shop's team answered on 26 December 2026 (AccessLobby issue 413): this shop's till is a WordPress plugin inside the shop, it writes each sale as a WooCommerce order, and nobody uses it at the live shop at present. It then named the plugin and its mark (26 December, 20:40 UTC): **Vitepos**, the order field `_is_vitepos` with the value Y. We read the same in the plugin's own code (version 3.6.2) and tried on the practice shop that WooCommerce gives the field with each order; pull request 167 holds it. So step 4 waits for a store app with pull request 167 on production, not for a word from the shop. The shop's team also reports the owner's decision that the till's old sales and its history go at the restart, while its set-up stays; the till can be used again afterwards.

## Step 0: the connection record, everything off

By whoever reaches production. Make it as `woocommerce_staging` was made on staging on 26 December 2026, with production's own records:

| Box | Value |
| --- | --- |
| The shop's External Instance in the PIM | Outbound Mode **Disabled** |
| What the Key May Do | **Read Only** |
| Company for Orders | CETECH Ghana (the owner, 26 December 2026) |
| Warehouse for Order Lines | CETECH Ghana's Stores |
| Sales Channel | A channel of this shop's own |
| Account for Delivery Charges, Account for Tax, Selling Price List | As on staging, in production's chart |
| Every tick | Unticked. Above all: Sending to This Store Is Allowed, Send Stock Figures, Send Prices, Tell the Store When an Order Is Delivered, Tell the Delivery Engine How Deliveries Go, Submit a Paid Order by Itself, Make Draft Payment Entries for Paid Orders |
| Secret of the Store's Webhooks | Empty |

A record that production lacks for this (an account, a sales channel) is made on the rehearsal copy first.

## Steps 1 to 3: the owner's

1. **The key.** At the live shop's admin, as an administrator who stays: WooCommerce, Settings, Advanced, REST API, **Add key**. Permissions **Read**. **Generate API key** shows a Consumer key and a Consumer secret once.
2. **Into ERPNext.** The owner pastes both into the connection's **Consumer Key** and **Consumer Secret** himself, saves, and presses **Test the connection**. The key is written nowhere else: not in a chat, a message, a file or a repository.
3. **The shop's front door.** If the test is answered by a challenge page in place of the shop, the owner makes one exception at the service that guards the shop: for production's two outgoing addresses alone, and for the shop's WooCommerce API addresses alone. Production calls out from one address when a person presses a button and from another for the timed reading; both need it. Whoever reaches production gives him the two privately. They are written in no repository.

**You should see** after step 2 or 3: **Test the connection** says Works, and the connection notes the shop's WooCommerce version and its currency.

## Step 4: order reading

By whoever reaches production, on the connection, under Orders:

1. **Only Orders Placed From**: today. No older order is read. The shop's earlier orders stay where they are.
2. Tick **Read Orders Every Hour** and **Read Orders Every Five Minutes**. A draft is made only for an order placed after this moment.
3. After the next round, read **What the Last Reading Found**.

**You should see:** a count of orders read, and no sentence that the reading stopped. The button in step 2 tried only the first of production's two addresses; this first timed reading is what shows that the second is let through, and that production's timed jobs reach the internet at all. The first order placed at the shop after the tick is on **Orders and Shops** within about ten minutes, with a draft Sales Order whose total is the shop's total to the pesewa.

Then one small real order, which the owner authorises, is followed from the checkout to its draft, its Sales Order and its Delivery Note.

An order line finds its stock item by the product's SKU, which on this shop is the Item code. A product the shop has and ERPNext has not stops that order: it waits under **Orders that need help** and names the SKU.

## The daily check

The buttons on a store order are a **Sales Manager's**. A Sales User may read store orders, not press them. Delivery Notes need Stock User, Payment Entries Accounts User.

Twice a day at first, about fifteen minutes:

1. Open the tile **CETECH Commerce Bridge**. **Orders and Shops** lists what waits, most urgent first.
2. **Payments to check.** Compare with the payment company's or the bank's own record. If the money is there: **The payment is right**. If not, leave it and tell the manager.
3. **Orders that need help.** The page says why. Put it right, then **Make its draft Sales Order**; or, where it was handled outside ERPNext, **Dealt With by Hand** with what was done.
4. **Sales Orders to check.** Compare customer, lines and total with the store order, then submit. Submitting reserves the goods; until then the last piece can be sold a second time.
5. **Orders to deliver.** When the goods are packed, make the Delivery Note from the Sales Order and submit it.
6. Mark the order completed at the shop, as before, until ERPNext is allowed to tell the shop.
7. At the end of the day the page is empty, or each order left has a note that says why.

No order leaves the shop without a submitted Sales Order, or the mark Dealt With by Hand.

ERPNext refuses a Delivery Note for goods it does not hold. Until the goods that sell are booked in, a person delivers as before and marks the order Dealt With by Hand.

## To undo

Untick the two reading boxes. Nothing at the shop has to be put back, because nothing was changed there. To give the link up altogether, the owner revokes the key at the shop.

## If the shop is restarted

The AccessLobby team reports that the shop is to be restarted like a new site: its administrators and products stay, its other users and its orders are removed. It answered our questions on 26 December 2026 (AccessLobby issue 413). What follows is what it wrote, not yet what we have seen, and each point is read again on the day. No hour is set for the live shop, and it needs the owner's separate yes.

1. The restart comes first, then step 4. Steps 0 to 3 may be done before; they read no order.
2. Order numbers keep rising: orders are deleted in the same database and the counters are not reset. Those the Delivery Engine has rows for are deleted through WooCommerce itself; the shop's team corrected its first line, "deleted in place", on 26 December. After the restart, read the number of the first new order all the same. ERPNext knows a shop's order by its number; a number used twice would be taken for the old order.
3. An administrator's key stays. Make the key under an administrator who stays, and press **Test the connection** after the restart.
4. Each product keeps its number and its SKU.
5. **Only Orders Placed From** is the day of the restart.
6. The hour of the live restart is told at least a day ahead. Our second copy of the orders is made right before it.
7. The shop's till is the plugin Vitepos, inside the shop, and it writes each sale as a WooCommerce order. Nobody uses it at the live shop at present. The shop's team reports the owner's decision of 26 December: its old sales and its history go at the restart, its set-up stays. So the copy of the orders made before the restart is the only place they remain, and it counts them (`sold_at_the_shops_own_till`). See point 5 under "Before".
8. The Delivery Engine's team removes its rows of deleted orders with a script of its own. That is agreed for the staging shop only. For the live shop it needs its own agreement and the owner's separate yes.
9. On the staging shop the restart is rehearsed first: agreed by the three teams for Sunday 27 December 2026, 20:00 to 22:00 UTC, and it starts only after our line that our trials there are paused. Before it, the staging shop is exchanged for a fresh copy of the live shop, which the owner asked for on 26 December; the rehearsal then runs on that copy ([the staging walk](WOOCOMMERCE_SHOP_ON_STAGING.md), "On a fresh copy of the live shop"). After it, people sign in to the staging shop through AccessLobby only; keys stay.

## Before any order is removed at the live shop

The owner, 26 December 2026: a full backup of the shop's orders comes first, and nothing is removed at the live shop without his separate yes. ERPNext is no copy of the shop's old orders: production has never read one.

| # | What is kept | Who | How it is checked |
| --- | --- | --- | --- |
| 1 | The shop whole: its database and its files | Whoever restarts the shop, with the host's own tools | Brought back once into an empty WordPress that is not on the internet. Its number of orders is the live shop's. The team has agreed to do this for the live shop before anything is removed |
| 2 | A second copy of orders, refunds, customers and coupons, by [`sites/shop_orders_copy`](../../sites/shop_orders_copy/README.md) | The owner, or whoever he names, with a Read key he types himself | It ends with "Every count agrees". `--check` says the copy is whole. Two months of its sums equal the shop's own report |
| 3 | No order is left unfinished: processing, on hold or waiting for payment | Shop staff: each is delivered, or cancelled with the customer told. Cancelling at the shop puts its stock back there, so nobody cancels in bulk. The team that restarts the shop counts them and puts the numbers to the owner with its request | A second copy made right before the restart shows none in those states, or each one left is known by name |
| 4 | Payments that may still be refunded or returned, with their payment references | The accountant, from `orders.csv` of the copy | The owner names the days a customer may still return goods. Every paid order of those days has its reference |
| 5 | The orders of the years the accounts and the tax law ask for | The accountant, who names the years | `orders.csv` and `order_lines.csv` lie with the books of those years |
| 6 | Wholesale customers and their groups; the wholesale plugin's own price lists | The copy keeps the accounts with their groups. The price lists are the plugin's own export, by the shop's team | A wholesale customer picked at random is found in `customers.jsonl` with the group |
| 7 | Deliveries still on their way | The Delivery Engine's team | Its own list for the open orders of row 3 |
| 8 | Two private places for rows 1 and 2 | The owner | `--check` says whole in each place |

Only then the owner is asked for his separate yes.
