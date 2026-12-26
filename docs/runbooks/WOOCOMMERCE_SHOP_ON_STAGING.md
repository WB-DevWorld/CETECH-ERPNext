# Walking the WooCommerce shop on staging

Two walks on **staging**, with the staging shop: an order from the shop into ERPNext (part B), and a product from the PIM to the shop with its price and stock (part C). This page gives every value, so that whoever does it needs nothing else. What to press is in the store app's [staff guide](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/STAFF_GUIDE.md).

**State of this page.** RECOMMENDED, not yet done on staging. Every step is walked on a practice system with a real WooCommerce ([sites/woo_journeys](../../sites/woo_journeys/README.md): 100 checks on 26 December 2026). The staging shop has what the practice shop lacks: the WoodMart theme, the shop's own plugins and the Delivery Engine. So read each "You should see" and stop where it differs. Write what differed, with the record's number, to the thread "Launch sales on the WooCommerce shop".

**The staging shop becomes a fresh copy of the live shop.** The owner asked for it on 26 December 2026. The team that looks after the shop builds the copy beside the staging shop of that day and then switches over; the three teams agreed the switch for Sunday 27 December, after 14:00 UTC and before 20:00 UTC. This walk is done **after the switch**, and "On a fresh copy of the live shop" below is done first. The copy holds the live shop's real orders and customers, so **only orders placed after the switch count** in this walk: every order in a result is one of the test orders of part B, by its number. An order placed before the switch is a real customer's and is never read, changed or cancelled.

**Never on production, never the live shop.** The Store Connection is `woocommerce_staging` and no other. Test records only, each with "Woo walk" in its name. No real customer, no real money, no real delivery.

## Rules for this walk

1. Before anything is ticked, read on the connection that its address is the staging shop's and that its key is one the owner made on the shop as it stands now: after the switch to the fresh copy, a key made on the copy. A key that came with a copy is the live shop's key and may open the live shop: it is never used, for anything, and neither is an older key of the staging shop.
2. The staging shop holds copies of real customers' orders, and a fresh copy holds all of them up to its day. No screenshot and no copy of its order list or customer list. A screenshot shows the test order alone.
3. A test order must not call a real courier or rider, charge a card or send a message to a real customer. On a fresh copy, no test order is placed before the check of the copy says that payments, outgoing mail and dispatches are off there. Choose collection at the shop where the checkout offers it. Where it offers delivery only, ask the Delivery Engine's team first.
4. A rehearsal of the shop's restart is agreed by the three teams for Sunday 27 December 2026, 20:00 to 22:00 UTC, on the fresh copy once it is switched in. It removes the staging shop's orders, and it starts only after our line "paused, read back at HH:MM"; the same line is sent before the switch to the copy. Walk before it or after it, never during. The reads of part A that count the shop's orders are done before it, because afterwards there is nothing to count. After it, people sign in to the shop's admin through AccessLobby only, and "After a restart of the shop" at the foot of this page is done first.
5. Every box ticked for the walk is unticked at its end. The last section says which.

## A. Before the walk: read, change nothing

1. `woocommerce_staging`: every sending box is unticked, **Sending to This Store Is Allowed** is unticked, and **Test the connection** says Works. On a fresh copy, "On a fresh copy of the live shop" is done before this.
2. The timed jobs run on staging. Without them no order is read by itself.
3. At the staging shop's admin, write down: the WooCommerce version; the payment methods switched on (WooCommerce, Settings, Payments); whether a guest may buy (Settings, Accounts and Privacy); the delivery choices the checkout offers.
4. In ERPNext staging, Item **12093** has pieces in **Stores - CETECH**. The staging shop has the product with SKU 12093, published and in stock there. The live shop's products have this shape: the SKU is the Item code, and the PIM did not send them. If a fresh copy does not have 12093 on sale, choose another product that the copy sells and ERPNext staging has in Stores - CETECH, and write its code in the result.
5. The shop's own till. The shop's team wrote on 26 December 2026 that this shop's till is the plugin **Vitepos**, that it writes each sale as a WooCommerce order, and that nobody uses it at present. Vitepos marks a sale with a hidden field of the order, `_is_vitepos` with the value Y (read in the plugin's own code, version 3.6.2), and leaves "how it was made" empty; WooCommerce's own till marks a sale as made by `pos-rest-api`. The store app with [pull request 167](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/167) leaves both kinds out when orders are read; an older store app reads them like web orders. Read two things and write them down. Under Plugins: whether Vitepos is there and switched on, and its version. How many till sales the shop holds: under WooCommerce > Orders, the box **All sales channels**, **Point of Sale**, for WooCommerce's own till; and `sold_at_the_shops_own_till` in `SUMMARY.json` of [a copy of the shop's orders](../../sites/shop_orders_copy/README.md), which counts both kinds. With **Only Orders Placed From** set to the day of the switch no old till sale is read, whatever the store app's version.
6. Which store app version staging runs. Step B5 needs a version with [pull request 166](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/166).

## B. An order from the shop into ERPNext

This is what the live shop needs first.

| # | Who | Where | What, with the values |
| --- | --- | --- | --- |
| B1 | System Manager | `woocommerce_staging`, Orders | **Only Orders Placed From**: today. Tick **Read Orders Every Hour** and **Read Orders Every Five Minutes**. Nothing else. Only orders placed after this moment get a draft |
| B2 | Anybody, as a guest, on a phone or in a browser window of a phone's width | The staging shop | Find the product with SKU 12093. Put 2 in the basket, change it to 1, go to the checkout without signing in. Name **Woo Walk Test**, an e-mail address at a domain ending in `.test`, any phone number that is nobody's, a street in Accra. Collection at the shop, if offered. Pay on delivery. Place the order |
| B3 | Sales Manager | ERPNext, tile **CETECH Commerce Bridge** | Wait up to ten minutes. Open the order on **Orders and Shops**, then its Sales Order |
| B4 | Sales Manager, then Stock User | The Sales Order | Submit it. Make its Delivery Note for the one piece and submit it |
| B5 | Shop admin, then Sales Manager | The staging shop's admin; ERPNext | Place a second order as in B2. When its draft is made, open the order at the shop, set it to **On hold**, add one more piece, recalculate and save. Wait for the next reading |
| B6 | Shop admin, then Sales Manager | The same | Place a third order as in B2. When its draft is made, cancel the order at the shop. Wait for the next reading |
| B7 | System Manager | `woocommerce_staging`, Orders | After fifteen minutes more, read **What the Last Reading Found**. Then untick both reading boxes |

**You should see**

- After B2, on the phone: the product page, the basket, the checkout and the page "Order received" can each be read and used without sideways scrolling; the button that places the order can be reached; every amount is in cedis. Write the order's number and its total.
- After B3: the store order's State is **Made**. The draft Sales Order has Item 12093, quantity 1, the price the shop showed, and a total equal to the shop's total to the pesewa. Company CETECH Ghana, warehouse Stores - CETECH, the sales channel of this shop, and **Customer's Purchase Order** "Store order" with the shop's number. The store order says it is to be paid on delivery and is not paid yet. If the State is **Needs a Person**, write the sentence it gives.
- After B4: Stores - CETECH holds one piece less. The order at the shop stays as it was: **Tell the Store When an Order Is Delivered** is unticked, because on this shop the Delivery Engine completes orders.
- After B5, with pull request 166: the store order waits under **Payments to check** and says "The store changed this order after its Sales Order ... was made", with the old total and the new one. The draft Sales Order is unchanged. Change it to match, then press **The payment is right**. Without pull request 166 nothing is said: write that staging does not have it yet, and go on.
- After B6: the store order waits for a person and names the Sales Order to cancel. Nothing was deleted. Cancel the draft, then press **Dealt With by Hand**.
- After B7: each of the three orders has one Sales Order, however often it was read.

## C. A product from the PIM to the shop

This is what comes after the launch, when the shop's prices and stock follow ERPNext.

**Read first, and stop if it differs.** Sending stock or prices sends them for every product the PIM keeps a shop number for at this shop. Count them: PIM External Entity Mapping, for this shop's External Instance, kind product. If the count is above zero before the walk, do steps C1 to C4 and C8 only, leave C5 to C7, and write the count. Otherwise the stock figure of every one of them changes at the staging shop, and other teams' trials there rely on those figures.

| # | Who | Where | What, with the values |
| --- | --- | --- | --- |
| C1 | PIM Editor, Reviewer, Manager | The PIM | A new product **Woo walk test torch. Not for sale**, one version, a new stock item counted in Nos, one photo, a short description. Checked, approved and made ready for the shops |
| C2 | Stock User; whoever keeps prices | ERPNext | Stock Entry, Material Receipt: 10 of the new Item into Stores - CETECH at 20.00. Item Price: 45.00 in the price list that the connection names under **Price List for the Store's Prices** (choose the shop's selling price list there if it is empty) |
| C3 | PIM Manager | Store plans, Store Profiles | The product's store plan for this shop. **Capture plan for review** says what is missing |
| C4 | System Manager, then PIM Manager | `woocommerce_staging`; the shop's External Instance in the PIM; the store plan | Tick **Sending to This Store Is Allowed**. External Instance: Enabled, **Outbound Mode** Live. On the plan: **Publication**, **Send missing categories** if it lists any, then **Send to the store**, and say yes. Press **Send to the store** a second time |
| C5 | System Manager | `woocommerce_staging`, Prices and Stock | Only if the count above was zero. Tick **Send Prices to This Store**. Tick **Send Stock Figures to This Store** with **Warehouses Whose Stock the Store Shows**: Stores - CETECH |
| C6 | Whoever keeps prices; Stock User | ERPNext | Item Price to 50.00. Material Receipt of 5 more |
| C7 | Shop admin | The staging shop's admin | Set the product to **Published** and its catalogue visibility to **Shop and search results**. Open its page on a phone |
| C8 | PIM Editor, Reviewer, Manager | The PIM, then the store plan | Change the short description. Have it checked and approved again. **Send to the store** |

**You should see**

- After C4: at the shop's admin, one product of that name. It is a **Draft**, its catalogue visibility is **Hidden**, its SKU is the PIM's code for the stock item, and it has the descriptions, the category and the picture. It has no price and no stock figure. The second press made no second product.
- After C5, within a few minutes: price 45.00 and stock 10 on the draft. It is still a draft.
- After C6: 50.00 and 15.
- After C7, on the phone: the name, the price, "in stock" and the button to add it to the basket. WoodMart's page is whole: the picture, the price and the button do not overlap.
- After C8: the shop's product has the new words. Where C7 was done it is still published, with its price and stock as before.

A product with colours needs one step more at the shop: under **Variations**, tick **Enabled** on each colour and save. Until then its page says "This product is currently out of stock and unavailable". This walk does not make one; the practice journeys do.

## Afterwards

1. At the shop's admin, set the test product back to **Draft**.
2. On `woocommerce_staging`: untick **Send Prices to This Store**, **Send Stock Figures to This Store**, **Sending to This Store Is Allowed** and the two reading boxes. External Instance: **Outbound Mode** back to Disabled.
3. Leave the test records in ERPNext. Write their numbers in the result: store orders, Sales Orders, Delivery Note, the product.
4. Send the result to the thread "Launch sales on the WooCommerce shop": for each "You should see", yes, or what differed.

## On a fresh copy of the live shop

Done once, after the shop's team has written that the copy is switched in and before part A. The thread "Copy the live shop to staging" checks the copy itself (pages, products, payments, mail and dispatches off); these steps are ERPNext's side.

1. Before the switch: on `woocommerce_staging` every reading box and every sending box is unticked, **Sending to This Store Is Allowed** is unticked, and our line "paused, read back at HH:MM" is sent. Nothing of ERPNext reads or writes while the shop is exchanged.
2. The connection's address. If the copy answers at the address the staging shop had, nothing changes. If it answers at another, the address on the Store Connection and on the shop's External Instance in the PIM are changed to it, by a System Manager, and read back. The address is never the live shop's.
3. The key. The key of 26 December went with the old shop. The owner makes one new key on the copy, for a user who may manage shipments, with Read and Write, and pastes it into the connection; nobody else sees it. Under WooCommerce > Settings > Advanced > REST API the copy should list no key that is older than the copy: every key that came with it is the live shop's.
4. Press **Test the connection**. It says Works, with the WooCommerce version, the currency and the number of products. Write the three down; the number of products is compared with what the shop's team reports for the copy.
5. **Only Orders Placed From**: the day of the switch, before any reading box is ticked. It is never set to an earlier day on this connection, and older orders are never brought in by hand: they are real customers' orders.
6. Order numbers. ERPNext staging holds store orders of the old staging shop, the highest 54497, with their Sales Orders and Delivery Notes. ERPNext knows a shop's order by its number. Read the copy's highest order number (WooCommerce > Orders, newest first). If it is above the highest number ERPNext holds for this connection, go on. If it is not, stop and write both numbers: a new order would get a number ERPNext already holds and be taken for the old order. The way on is then the shop's team raising the copy's next number above it, which changes the copy only, or a second Store Connection for the copy; no store order is deleted in ERPNext for it.
7. Production holds nothing of this shop. Read on production that there is no Store Connection for a WooCommerce shop, or that the one for the live shop has every box unticked, and that no Bridge Store Order there is newer than the switch. Write what was read.
8. What the Delivery Engine's team puts on the copy (its plugin, its delivery set-up) is theirs. Until it has written that its set-up is on the copy, the checkout offers what the live shop offers: place no test order with a delivery, only one the customer collects, and only after the check of the copy says dispatches are off.

Then part A, and part B with three test orders. The result names each test order by its number and says for each "You should see" yes, or what differed. Nothing is said in it of any other order.

## After a restart of the shop

Where the staging shop was restarted with its orders removed:

0. The steps of this page that are done in the shop's admin (publish a product, change an order, the lists under WooCommerce) now need a sign-in through AccessLobby with an account that is an administrator or a shop manager at the shop. A password sign-in for people is gone; the connection's key stays. Whoever walks has such an account before the walk; the shop's team makes an account a shop manager.
1. Press **Test the connection**. A key belongs to a user of the shop; if that user or the key is gone, the owner makes a new one.
2. Set **Only Orders Placed From** to the day of the restart before any reading box is ticked.
3. Read the number of the first new order at the shop. If it is lower than the highest order number ERPNext holds for this connection, stop and write both numbers: ERPNext knows a shop's order by its number, and a number used twice would be taken for the old order.
