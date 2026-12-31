# The live shop's orders into ERPNext: reading only

How production begins to read the orders of the live WooCommerce shop, and how staff deal with them each day. Nothing in this page writes to the shop.

**State of this page.** RECOMMENDED. Whether and when it was done is kept in the project's private notes, not on this page. The owner gave his word on 26 December 2026 for **reading orders only**. Rule 5 of this repository stands for everything else: nothing is sent to the live shop, and no box that sends is ticked, without his word for that step. The connection's row is number 4 in the [connection register](../CONNECTIONS.md).

**What is not on this page.** Where a shop runs, how it is reached, its backups, its plugins and what another team told us are not written on GitHub. Such details are in the project's private notes, which whoever does a step is given with it.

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
5. The shop's own till is known. A WooCommerce shop can sell at a till of its own, and a till writes each such sale among the shop's orders. From the store app 0.34.0 ([pull request 173](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/173)), a sale at WooCommerce's own Point of Sale (an order made by `pos-rest-api`) and a sale at the till plugin Vitepos (an order with the hidden field `_is_vitepos` = Y) are left out when orders are read, and **What the Last Reading Found** says how many were. The box **Make Draft Sales Orders for Till Sales Too** on the connection stays unticked in step 0. Two things are read before step 4, and the answers go into the project's private notes, not here. First, whether the shop has such sales: at the shop, WooCommerce > Orders, the box **All sales channels**, choose **Point of Sale**; `SUMMARY.json` of [a copy of the shop's orders](../../sites/shop_orders_copy/README.md) counts the same under `by_how_it_was_made`, and both kinds of till under `sold_at_the_shops_own_till`. Second, which till the shop uses: a till the store app does not know marks its sales in a way of its own, and until that mark is in the store app its sales are read like web orders, each with a draft Sales Order for goods the customer has carried home. Whether a shop's till sales are booked in ERPNext is the owner's decision; the box is there for it, and it is ticked before the shop's stock figures come from ERPNext. Step 4 waits for a store app with pull request 167 on production.
6. The shop's payment methods are known. An order paid by a method that a person confirms (Mobile Money confirmed by hand, a transfer) is **On hold** at the shop until its staff have seen the money. From the store app 0.34.0 ([pull request 173](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/173)) such an order is read and gets **no** draft Sales Order until the shop says it is paid: it shows as **Not paid yet**, in nobody's list, and its pieces count as taken. On an older store app it gets a draft at once, which looks like any other draft and could be packed. So order reading is not ticked on an older one, and somebody is named who confirms payments at the shop (the daily check, point 1).
7. Card payments are set up so that none is lost. Where a shop takes cards through Paystack's plugin for WooCommerce, the shop hears of a payment in two ways only: the customer's browser comes back to the shop, or Paystack's own message reaches it. A customer who pays and closes the browser is known through the message alone, and without it the shop cancels the paid order after its hour. So before the first real customer: the shop's address for these messages (the plugin's settings page shows it) is added at Paystack **as one more address**, never in place of one that another shop on the same account uses; the signing secret Paystack gives for it is in the plugin's settings; and one practice payment is made where the browser is closed before it returns. **Autocomplete Order After Payment** stays off: it marks an order completed before anybody has packed it. Test mode is switched off last, with one small real payment that the owner authorises.
8. Every product a visitor can buy has its Item. [`sites/shop_products_check`](../../sites/shop_products_check/README.md) reads the shop's product export beside the site and names each product whose order would stop, with the reason. An Item that is switched off, or a code that stands for another product in ERPNext, is settled before step 4; what is left stops only its own order and waits for a person.
9. The connection has its **Market**. The market's tax template puts the VAT that is inside the shop's prices on the Sales Order; without a market the order and its invoice show none.

## Step 0: the connection record, everything off

By whoever reaches production. Make it as `woocommerce_staging` was made on staging on 26 December 2026, with production's own records:

| Box | Value |
| --- | --- |
| The shop's External Instance in the PIM | Outbound Mode **Disabled** |
| What the Key May Do | **Read Only** |
| Market | The country's market with its tax template, chosen after the first **Test the connection**, which reads the shop's currency |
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
3. **If the test does not reach the shop.** A shop's own protection can turn a program away where it lets a browser through. The owner then lets production through there, and nothing else. The steps are the owner's and are in the project's private notes; nothing of them is written in a repository.

**You should see** after step 2 or 3: **Test the connection** says Works, and the connection notes the shop's WooCommerce version and its currency.

## Step 4: order reading

By whoever reaches production, on the connection, under Orders:

1. **Only Orders Placed From**: today. No older order is read. The shop's earlier orders stay where they are.
2. Tick **Read Orders Every Hour** and **Read Orders Every Five Minutes**. A draft is made only for an order placed after this moment.
3. After the next round, read **What the Last Reading Found**.

**You should see:** a count of orders read, and no sentence that the reading stopped. A working button in step 2 does not prove the timed reading: this first timed round does. The first order placed at the shop after the tick is on **Orders and Shops** within about ten minutes, with a draft Sales Order whose total is the shop's total to the pesewa.

Then one small real order, which the owner authorises, is followed from the checkout to its draft, its Sales Order and its Delivery Note.

An order line finds its stock item by the product's SKU, which on this shop is the Item code. A product the shop has and ERPNext has not stops that order: it waits under **Orders that need help** and names the SKU.

## The daily check

The buttons on a store order are a **Sales Manager's**. A Sales User may read store orders, not press them. Delivery Notes need Stock User, Payment Entries Accounts User.

Twice a day at first, about fifteen minutes:

1. **At the shop first: orders that wait for their money.** In the shop's admin, the orders that are **On hold**. For each one paid by Mobile Money or a transfer, whoever is named to confirm payments looks for the money where it comes in, with the right amount and the right reference. A picture the customer sent is not enough. If the money is there, they confirm it at the shop, which makes the order Processing; its draft Sales Order comes with the next reading. If it is not there, they refuse the payment there with the reason the customer reads, or cancel the order, which frees its pieces. An order whose customer never gave a transaction ID needs nobody: the shop's own method for Mobile Money cancels it when its time to pay is over, and only what a person has to look at is left. Look more than twice on a busy day: the customer waits for this. In ERPNext such an order says "The shop is waiting for this order's money ... Pack nothing for it yet", and has no button: there is nothing to do for it here. (From the store app's [pull request 175](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/175) the first page counts these orders under **Orders that wait for their money**; before it they are in no list.)

   **An order On hold that was paid by card is another matter.** Paystack's plugin for WooCommerce puts an order there when too little was paid, or in another currency; the order's notes at the shop say which. It is never just set to Processing. Either the rest is paid, or the order is cancelled and the money given back. If it was set to Processing all the same, the store app from the release after 0.34.0 makes no Sales Order until a Sales Manager has compared the money; an older one makes a draft for the full total and says nothing, so on 0.34.0 this rule is kept by people alone.

   **Money without an order.** Once a day, look through the day's successful payments at Paystack. Each has a reference that begins with the shop's order number. An order that the shop shows as Pending or Cancelled although Paystack holds its payment is told to the manager the same day.
2. Open the tile **CETECH Commerce Bridge**. **Orders and Shops** lists what waits, most urgent first.
3. **Payments to check.** Compare with the payment company's or the bank's own record. If the money is there: **The payment is right**. If not, leave it and tell the manager.
4. **Orders that need help.** The page says why. Put it right, then **Make its draft Sales Order**; or, where it was handled outside ERPNext, **Dealt With by Hand** with what was done.
5. **Sales Orders to check.** Compare customer, lines and total with the store order, then submit. Submitting reserves the goods; until then the last piece can be sold a second time.
6. **Orders to deliver.** When the goods are packed, make the Delivery Note from the Sales Order and submit it.
7. Mark the order completed at the shop, as before, until ERPNext is allowed to tell the shop.
8. At the end of the day the page is empty, or each order left has a note that says why.

No order leaves the shop without a submitted Sales Order, or the mark Dealt With by Hand.

ERPNext refuses a Delivery Note for goods it does not hold. Until the goods that sell are booked in, a person delivers as before and marks the order Dealt With by Hand.

## To undo

Untick the two reading boxes. Nothing at the shop has to be put back, because nothing was changed there. To give the link up altogether, the owner revokes the key at the shop.

## If the shop is restarted

The team that looks after the shop plans to restart it like a new site, with its orders removed. No hour is set for the live shop, and it needs the owner's separate yes. How that team does it, and what it told us, is in the project's private notes; each point is read again on the day. For order reading it means:

1. The restart comes first, then step 4. Steps 0 to 3 may be done before; they read no order.
2. After the restart, read the number of the first new order. ERPNext knows a shop's order by its number; a number used twice would be taken for the old order.
3. Press **Test the connection** after the restart. A key belongs to a user of the shop; if that user or the key is gone, the owner makes a new one.
4. Read that a product still has its number and its SKU.
5. **Only Orders Placed From** is the day of the restart.
6. Our second copy of the orders is made right before it. A till's old sales may go at a restart too: the copy counts them (`sold_at_the_shops_own_till`). See point 5 under "Before".
7. On the staging shop the restart is rehearsed first, on a fresh copy of the live shop ([the staging walk](WOOCOMMERCE_SHOP_ON_STAGING.md), "On a fresh copy of the live shop"). It starts only after our line that our trials there are paused.

## Before any order is removed at the live shop

The owner, 26 December 2026: what the business still needs of the shop's orders is kept and checked first, and nothing is removed at the live shop without the owner's separate yes. ERPNext is no copy of the shop's old orders: production has never read one.

The keep list, with who keeps each thing and how it is checked, is in the project's private notes and in the owner's report. One row of it is ours: a second copy of orders, refunds, customers and coupons, made with [`sites/shop_orders_copy`](../../sites/shop_orders_copy/README.md) on the owner's word, with a Read key the owner types. It ends with "Every count agrees", and `--check` says the copy is whole.

Only when every row of the list is checked is the owner asked for that separate yes.
