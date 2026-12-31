# Walking the product cycle on staging with a shop's team

One test product is sold on **staging** before anything else is tried: priced, in stock and shown in the shop, ordered and paid, read into ERPNext, made ready and handed over, and one order refunded. The CETECH web shop's team asked for this order of work on [issue 206](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/206) (26 December 2026), because the owner wants to sell first. What comes after the first sale, if there is time on the day, is at the end: a customer's request for a real item, buying and receiving, the product's four steps, where wholesale begins and the delivery wish. This page gives every value, so that whoever does it needs nothing else. What to press is in the PIM's [staff guide](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/PILOT_STAFF_GUIDE.md) and the store app's [staff guide](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/STAFF_GUIDE.md).

**State of this page.** RECOMMENDED. What of it was walked on staging stands in [the record of the cycle](../status/PRODUCT_CYCLE.md). Each step is walked on the practice system with a real Medusa ([sites/journeys](../../sites/journeys/README.md): `a_customer_asks_for_a_product_new_to_us`, `a_new_product_waits_for_the_delivery_set_up`, `each_shop_its_own_words_and_where_wholesale_begins`, `an_order_the_customer_collects`, `a_paid_order_submits_itself`). Part 6 leans on the journey `refunds_and_cancelled_orders_reach_a_person` (a refund at Medusa puts the store order before a person) and on ERPNext's own credit note; the two together were not walked as one. Staging has another shape than the practice system, so read each "You should see" and stop where it differs. Write what differed into [the record of the cycle](../status/PRODUCT_CYCLE.md).

**Never on production.** Test records only, each with "Cycle test" in its name. No real customer, no real money.

| Part | What | Who |
| --- | --- | --- |
| 1 | The test product is priced, in stock and published to the shop's channel | We |
| 2 | The shop's team finds it, checks price, stock and delivery choices, and orders it up to the payment page | The shop's team |
| 3 | A person pays there with the test card | A person the owner names. Without this part the rest cannot be tried |
| 4 | The paid order in ERPNext: company, total, delivery line and payment | We |
| 5 | Ready to Collect, then the hand-over. The shop's order page follows each step | We press, the shop's team looks |
| 6 | One order refunded at Medusa, and its credit note in our books | Medusa's staff, then we |

## Before the day: read on staging, change nothing

1. The timed jobs run. Without them nothing leaves the send list and no order is read by itself, and this walk waits.
2. On the Medusa Store Connection, write down four things. Under Sales Channel for Each Medusa Sales Channel, the line of the CETECH web shop names its **sales surface** and its Medusa sales channel. Which Company Each Sales Surface Sells For names the business for that surface. Under Prices, Price List for the Store's Prices names the price list. Below they are called the shop's surface, the shop's channel, the shop's business and the shop's price list.
3. The shop's business has the warehouses **Goods Received, To Check** and its **Stores** (made by `erpnext/buying/buying_setup.py`).

   **Whose books, and whose shelf.** "The shop's business" on this page is the business a paid order of this shop is booked for. With Several Companies May Sell the Same Product unticked, that is the business the connection names for the shop's sales surface, whoever owns the product in the PIM: read on staging on 26 December 2026, the CETECH web shop's products are owned by CETECH Ghana, are sold by Consolidated Businesses, and a paid order is booked for Consolidated Businesses from its Stores. So the test product's goods have to stand in the Stores of the shop's business before the hand-over, and this walk buys and receives them there. Several sellers stays unticked on staging. The box **Shop or Store Its Requests Are For** on the shop's line is another matter: it says whose books a customer's request goes into, and it may name another business's Stores.
4. In PIM Settings, **The PIM Makes ERPNext Items** and **Editors Too** are ticked.
5. The connection has a delivery set-up that is enabled, checked and holds a **Pick-up** choice. Its page says so in its top line.
6. On the connection: **Tell the Store When an Order Is Ready to Collect** is ticked, **Days Kept for Collection** is 7, orders are read, and a paid order submits itself. The last one is ticked on staging only.

## Part 1: the test product, priced, in stock and in the shop

One person may hold several roles on staging. The role named is the least a login needs. The names of buttons are those of the product's page in steps (PIM 0.39.0); where the older page is still shown, its name is in brackets.

| # | Who | Where | What, with the values |
| --- | --- | --- | --- |
| 1 | PIM Editor | My Work, **Add a product** | Name **Cycle test lantern**. A kind of product that staging has set up, such as one for lamps. One photo of any lantern. **Save and continue** |
| 2 | PIM Editor | The product's page | Short description: "A lantern for testing. Not for sale." Category: any that fits. Fill in each detail the page marks as needed. If it asks **Which business owns the goods?**, choose the shop's business |
| 3 | PIM Editor | **Sizes, colours and stock** | One version. Leave the stock item saying "A new stock item is made". **What is it counted in?** Nos (on the page in steps this is in Step 2) |
| 4 | PIM Editor | **General details** | Press **Finish general details** (on the older page: **General details are done**) |
| 5 | Stock or purchase user | ERPNext, Material Request | Purpose Purchase, the new Item, 40, for the Stores of the shop's business. Submit |
| 6 | Purchase user | Purchase Order, made from the Material Request | Supplier **Cycle test supplier** (make it if it is not there), 40 at 35.00. Submit |
| 7 | Stock user | Purchase Receipt, made from the Purchase Order | 40 into **Goods Received, To Check**. Submit |
| 8 | Stock user | Stock Entry, Material Transfer | 40 from Goods Received, To Check to the Stores of the shop's business. Submit. With a store app after 0.34.0 the box on the Purchase Receipt opens it filled in: **Put them on the shelf**, **Save what you checked**, **Put them on the shelf** |
| 9 | Whoever keeps prices | Item Price | The Item, the shop's price list, **60.00** |
| 10 | PIM Editor | **Where it is sold** | Tick the shop's surface and no other (on the page in steps: Step 3, **Prepare** the CETECH web shop, then its market and language). Matlao's line stays unticked |
| 11 | PIM Editor | The product's page | **Send for review**, on Review and publish (on the older page: **Send for checking**) |
| 12 | PIM Reviewer | My Work | **Pass on for approval** (on the older page: **Looks right**) |
| 13 | PIM Manager | My Work | **Approve**. It also makes the product ready for the shops, unless PIM Settings keeps that as a separate step: then press **Make it ready for the shops** |

**You should see**

- After 3: the Item is named by the product's PIM code, counted in Nos, with no price and no stock.
- After 4: the page shows a company SKU for the shop's business, and says that the till cannot sell it yet, with what is missing.
- After 9, where the shop's business has a till that sells from this price list: the till can sell it, and there is no barcode to scan.
- After 13, within a few minutes: Review and publish on the product's page says how far it is at the shop. If it does not get there, Orders and Shops and the send list say why. "No Delivery Set-up for This Shop Yet" and "No Pick-up Choice at This Shop Yet" mean point 5 above is not as it should be.
- At Medusa, in the shop's channel and in no other: handle `cycle-test-lantern`; price 60.00; stock 40, less what the connection keeps back.

Then write the handle and the Item's number on issue 206. Nothing else of the product belongs there.

## Parts 2 and 3: the shop's team, and the person who pays

They find the product, check price, stock and the delivery choices, and order it for pick-up up to the payment page. A person pays with a test card. We do nothing.

## Part 4: the paid order in ERPNext

The order is read at the next reading: within five minutes where Read Orders Every Five Minutes is ticked, else within the hour. Its Sales Order is submitted by itself, because the order is paid in full and the goods are there. Then read four things and write each on issue 206 as right or not, with what differed:

| What | Where | Right when |
| --- | --- | --- |
| Company | The Sales Order | It is in the books of the shop's business, from its Stores |
| Total | The Sales Order and the store order | The grand total is what the customer paid at the shop, in the same currency, and the line is at the price paid |
| Delivery line | The Sales Order, Taxes and Charges | A pick-up without a charge has no delivery row. A charge the customer paid is a row of its own, on the account the connection names for delivery charges |
| Payment | The store order, Payments; the Sales Order | The store order names how it was paid and the payment's reference, and does not wait with Payment Needs Checking. Where the connection has **Make Draft Payment Entries for Paid Orders** ticked with an account for that way of paying, a draft Payment Entry of the amount paid stands against the Sales Order; where it has not, a note on the Sales Order says why none was made |

## Part 5: Ready to Collect, the counter

| # | Who | Where | What |
| --- | --- | --- | --- |
| 1 | Sales User | The store order, or its page in Orders and Shops | Once the lantern is set aside, press **Ready to Collect** and answer the question |
| 2 | Stock user | The Sales Order | When the customer has come: Create, Delivery Note. Submit |

**You should see**

- After 1: **Ready to Collect Since**, **Made Ready By** and a **Last Day to Collect** seven days on. At Medusa the order has a fulfilment with `metadata.cetech_ready_to_collect` and `metadata.cetech_collect_by`. The shop's team then looks at the order's page; its link goes to them privately, never on an issue.
- After 2: the store app asks Medusa to mark that fulfilment delivered. Medusa's staging allows it to our key since 28 December 2026 ([issue 204](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/204)), and the order's page at the shop then says that it was collected; nobody has tried it there yet, so write down what it answers. If it refuses with 403, as an older Medusa does, the send list says so: mark the fulfilment delivered by hand in Medusa's admin, then press **Try again now** on the line.

Nobody makes a fulfilment by hand in Medusa for an order the customer collects before step 1: the press makes it.

## Part 6: one order refunded, and its credit note

A second order of the lantern is paid as in parts 2 to 4 and then refunded in full by Medusa's staff. The store app never sends money back and never makes a credit note: the next reading puts the store order to **Needs a Person**, and people do the books, as the store app's staff guide says under "When money goes back to a customer".

| How far the order went | What we do in ERPNext |
| --- | --- |
| Submitted, nothing delivered or invoiced | Cancel the Sales Order. Delete the draft Payment Entry if one was made |
| Delivered, not invoiced | On the Delivery Note, **Create > Sales Return**, for the goods that came back. Submit |
| Invoiced | On the Sales Invoice, **Create > Return / Credit Note**. An Accounts User submits it, and records the money going back on it with **Create > Payment** and the refund's reference |

Then, on the store order, **Dealt With by Hand**, with what was done and the refund's reference. For the walk, take the order as far as its Sales Invoice before the refund, so that a credit note is made: that is the case the shop's team asked to see. **You should see** the credit note against that invoice in the books of the shop's business, the money going back against the credit note, and the store order no longer waiting for a person.

## After the first sale, if there is time

In this order, each on its own:

1. **A customer's request for a real item** the shop does not have, sent through the shop's door (store app, `docs/CUSTOMER_REQUESTS.md`): it becomes a line on Orders and Shops, a draft Material Request for the business of the shop or store on the shop's line, a Purchase Order and a receipt, and the shop is told when the goods are there.
2. **The product's four steps** on the lantern or a second test product: Step 1 to Step 4 and Review and publish, as the PIM's staff guide gives them.
3. **Quantity prices, where wholesale begins, and the delivery wish**, on the lantern:

| # | Who | Where | What, with the values |
| --- | --- | --- | --- |
| 1 | Sales Manager | Pricing Rule, twice | Apply On Item Code, the Item, Selling, the shop's business, currency of the price list, Discount Percentage. First: Min Qty 5, Max Qty 9, 5 percent, title "Cycle test, 5 to 9". Second: Min Qty 10, Max Qty 30, 10 percent, title "Cycle test, 10 to 30" |
| 2 | System Manager | The Medusa Store Connection | On the CETECH web shop's line tick **Quantity Prices**. Tick **Say Where Wholesale Begins**. Leave Matlao's line as it is |
| 3 | PIM Manager or System Manager | `/app/bridge-product-delivery`, **Add** | The product, the Medusa Store Connection, **Pick-up only**, **For This Sales Channel Only**: the shop's channel |

**You should see**, at Medusa after the next round: from 5 to 9 pieces 57.00, from 10 pieces 54.00 with no end; `cetech_wholesale_from` 31 on the variant; `metadata.cetech_delivery_wish` an object with the shop's channel id and `pick_up_only`. A product that stands in two shops gets quantity prices only when both lines are ticked, and Matlao's line stays unticked.

## Afterwards

- Untick **Quantity Prices** on the CETECH web shop's line and **Say Where Wholesale Begins**, unless the owner wants them left on at staging. Disable the two pricing rules.
- Leave the product for the next team's walk. When nobody needs it, a PIM Reviewer presses **Stop selling this** and writes "Cycle test over".
- Write into [the record of the cycle](../status/PRODUCT_CYCLE.md) what was seen, with the day, and what differed from this page.
