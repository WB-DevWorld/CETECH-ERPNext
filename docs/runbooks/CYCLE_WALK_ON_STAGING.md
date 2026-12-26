# Walking the product cycle on staging with a shop's team

One test product goes the whole way on **staging**: added, bought, received, priced, written up, approved, shown in a shop, ordered for pick-up, made ready and handed over. The CETECH web shop's team proposed the five steps on [issue 206](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/206) (26 December 2026); steps 1 and 4 are ours. This page gives every value, so that whoever does it needs nothing else. What to press is in the PIM's [staff guide](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/PILOT_STAFF_GUIDE.md) and the store app's [staff guide](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/STAFF_GUIDE.md).

**State of this page.** RECOMMENDED, not yet done on staging. Each step is walked on the practice system with a real Medusa ([sites/journeys](../../sites/journeys/README.md): `a_customer_asks_for_a_product_new_to_us`, `a_new_product_waits_for_the_delivery_set_up`, `each_shop_its_own_words_and_where_wholesale_begins`, `an_order_the_customer_collects`, `a_paid_order_submits_itself`). Staging has another shape than the practice system, so read each "You should see" and stop where it differs. Write what differed into [the record of the cycle](../status/PRODUCT_CYCLE.md).

**Never on production.** Test records only, each with "Cycle test" in its name. No real customer, no real money.

## Before the day: read on staging, change nothing

1. The timed jobs run. Without them nothing leaves the send list and no order is read by itself, and this walk waits.
2. On the Medusa Store Connection, write down four things. Under Sales Channel for Each Medusa Sales Channel, the line of the CETECH web shop names its **sales surface** and its Medusa sales channel. Which Company Each Sales Surface Sells For names the business for that surface. Under Prices, Price List for the Store's Prices names the price list. Below they are called the shop's surface, the shop's channel, the shop's business and the shop's price list.
3. The shop's business has the warehouses **Goods Received, To Check** and its **Stores** (made by `erpnext/buying/buying_setup.py`).

   **One business from end to end.** The test product has to belong to one business all the way: the business that owns it in the PIM, the Stores it is received into, the stock location that holds it at Medusa, the business of its Pricing Rules, and, where the shop's line has **Shop or Store Its Requests Are For** filled in, the business of that shop or store. With Several Companies May Sell the Same Product unticked, the store app books an order's line for the business whose stock location holds it at Medusa, and a customer's request for the business of the shop or store on the shop's line. If Which Company Each Sales Surface Sells For names another business than the one whose Stores the shop's line names, do not mix them: take as "the shop's business" the one whose Stores the line names, and after step 16 look that the product shows in the shop's sales channel at Medusa. If it does not, that business is not listed for the channel at Medusa: stop, change nothing in Medusa's own settings, and walk with the other business and its Stores on the line for the day.
4. In PIM Settings, **The PIM Makes ERPNext Items** and **Editors Too** are ticked.
5. The connection has a delivery set-up that is enabled, checked and holds a **Pick-up** choice. Its page says so in its top line.
6. On the connection: **Tell the Store When an Order Is Ready to Collect** is ticked, **Days Kept for Collection** is 7, orders are read, and a paid order submits itself. The last one is ticked on staging only.

## Step 1: one product, from nothing to the shop

One person may hold several roles on staging. The role named is the least a login needs.

| # | Who | Where | What, with the values |
| --- | --- | --- | --- |
| 1 | PIM Editor | My Work, **Add a product** | Name **Cycle test lantern**. A kind of product that staging has set up, such as one for lamps. One photo of any lantern. **Save and continue** |
| 2 | PIM Editor | The product's page | Short description: "A lantern for testing. Not for sale." Category: any that fits. Fill in each detail the page marks as needed. If it asks **Which business owns the goods?**, choose the shop's business |
| 3 | PIM Editor | **Sizes, colours and stock** | One version. Leave the stock item saying "A new stock item is made". **What is it counted in?** Nos |
| 4 | PIM Editor | **General details** | Press **General details are done** |
| 5 | Stock or purchase user | ERPNext, Material Request | Purpose Purchase, the new Item, 40, for the Stores of the shop's business. Submit |
| 6 | Purchase user | Purchase Order, made from the Material Request | Supplier **Cycle test supplier** (make it if it is not there), 40 at 35.00. Submit |
| 7 | Stock user | Purchase Receipt, made from the Purchase Order | 40 into **Goods Received, To Check**. Submit |
| 8 | Stock user | Stock Entry, Material Transfer | 40 from Goods Received, To Check to the Stores of the shop's business. Submit |
| 9 | Whoever keeps prices | Item Price | The Item, the shop's price list, **60.00** |
| 10 | Sales Manager | Pricing Rule, twice | Apply On Item Code, the Item, Selling, the shop's business, currency of the price list, Discount Percentage. First: Min Qty 5, Max Qty 9, 5 percent, title "Cycle test, 5 to 9". Second: Min Qty 10, Max Qty 30, 10 percent, title "Cycle test, 10 to 30" |
| 11 | PIM Editor | **Where it is sold** | Tick the shop's surface and no other. A product that stands in two shops gets quantity prices only when both lines are ticked, and Matlao's line stays unticked |
| 12 | PIM Manager or System Manager | `/app/bridge-product-delivery`, **Add** | The product, the Medusa Store Connection, **Pick-up only**, **For This Sales Channel Only**: the shop's channel |
| 13 | System Manager | The Medusa Store Connection | On the CETECH web shop's line tick **Quantity Prices**. Tick **Say Where Wholesale Begins**. Leave Matlao's line as it is |
| 14 | PIM Editor | The product's page | **Send for checking** |
| 15 | PIM Reviewer | My Work | **Looks right** |
| 16 | PIM Manager | My Work | **Approve**. It also makes the product ready for the shops, unless PIM Settings keeps that as a separate step: then press **Make it ready for the shops** |

**You should see**

- After 3: the Item is named by the product's PIM code, counted in Nos, with no price and no stock.
- After 4: the page shows a company SKU for the shop's business, and **Can the till sell it?** says no, with what is missing.
- After 9, where the shop's business has a till that sells from this price list: **Can the till sell it?** says yes, and that there is no barcode to scan.
- After 16, within a few minutes: **Is it in the shop?** on the product's page says it is there. If it does not, Orders and Shops and the send list say why. "No Delivery Set-up for This Shop Yet" and "No Pick-up Choice at This Shop Yet" mean point 5 above is not as it should be.
- At Medusa, in the shop's channel and in no other: handle `cycle-test-lantern`; price 60.00, from 5 to 9 pieces 57.00, from 10 pieces 54.00 with no end; `cetech_wholesale_from` 31 on the variant; stock 40, less what the connection keeps back; `metadata.cetech_delivery_wish` an object with the shop's channel id and `pick_up_only`.

Then write the handle on issue 206. Nothing else of the product belongs there.

## Steps 2 and 3: the shop's team

They find the product, check price, stock, where wholesale begins and the delivery wish, and order it for pick-up. A person pays with a test card. We do nothing.

## Step 4: the order, Ready to Collect, the counter

| # | Who | Where | What |
| --- | --- | --- | --- |
| 1 | Nobody | | The order is read at the next reading: within five minutes where Read Orders Every Five Minutes is ticked, else within the hour. Its Sales Order is submitted by itself, because the order is paid in full and the goods are there |
| 2 | Sales User | The store order, or its page in Orders and Shops | Once the lantern is set aside, press **Ready to Collect** and answer the question |
| 3 | Stock user | The Sales Order | When the customer has come: Create, Delivery Note. Submit |

**You should see**

- After 1: a store order with a submitted Sales Order in the books of the shop's business, the line at the price paid.
- After 2: **Ready to Collect Since**, **Made Ready By** and a **Last Day to Collect** seven days on. At Medusa the order has a fulfilment with `metadata.cetech_ready_to_collect` and `metadata.cetech_collect_by`. The shop's team then looks at the order's page (their step 5); its link goes to them privately, never on an issue.
- After 3: the store app asks Medusa to mark that fulfilment delivered. On the practice system Medusa refused this to our key (403; [issue 204](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/204)). If staging refuses too, the send list says so: mark the fulfilment delivered by hand in Medusa's admin, then press **Try again now** on the line.

Nobody makes a fulfilment by hand in Medusa for an order the customer collects before step 2: the press makes it.

## Afterwards

- Untick **Quantity Prices** on the CETECH web shop's line and **Say Where Wholesale Begins**, unless the owner wants them left on at staging. Disable the two pricing rules.
- Leave the product for the next team's walk. When nobody needs it, a PIM Reviewer presses **Stop selling this** and writes "Cycle test over".
- Customers' requests are not part of this walk: the shop's team asks for its login when its dashboard is on a server. Each shop of a store then gets its own login on its own line (store app, `docs/CUSTOMER_REQUESTS.md`, "A store that holds several shops").
- Write into [the record of the cycle](../status/PRODUCT_CYCLE.md) what was seen, with the day, and what differed from this page.
