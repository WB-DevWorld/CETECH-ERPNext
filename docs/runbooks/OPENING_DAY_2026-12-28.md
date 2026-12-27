# Opening day: rules for the people at the shop

First written for Monday 28 December 2026. The launch moved: its day is set by the owner and is not on this page. Each rule says why.

**Which version is this for?** The version of the launch: the PIM from 0.42.1 and the store app from 0.36.1, which hold the repairs of 25 to 27 December 2026. While a site still runs an older one, use the rule after *Older version*. Whoever updates the site tells the people at the shop which one holds.

## The till

1. **Open a shift in the morning and close it in the evening, every day.** ERPNext refuses a sale on a shift from another day, and allows one open shift per till.
2. **An old shift that is still open must be closed first**, by somebody who counts the cash. Until then nobody can sell at that till. The message has the button **Count the cash and close it**.
3. **Look at the cart before you take the money: the right goods, one line for a pack, the shelf price as the total.** Our shelf prices already hold the tax; only a business customer whose list is before tax sees the tax on top, and the screen says whose prices they are. *Older version:* if the total is higher than the shelf prices, do not take the money, choose the customer **Walk in**, and tell the person named for the day; and a pack that is scanned goes in the cart as **one piece at the price of one piece**: change the unit on the line to Pack and look at the price, or do not sell packs at the till yet.
4. **Mobile Money or card: press that way of paying, and look that the whole amount moved to it before Complete Order.** *Older version:* empty the Cash line first, then choose Mobile Money; without this the sale is booked as Cash, without a warning. **A return:** Recent Orders, the sale, Return, say how many pieces come back, and look that the money stands on the way the customer paid. A manager makes the return on the sale's own page for goods with a batch or serial number, or where nobody knows the receipt or the customer. *Older version (store app before 0.36.1):* a cashier makes no return; a manager makes it on the sale's own page and checks the way of paying, because the till can put Mobile Money or card on Cash.
5. **Before you sell the last piece of something, look at the draft web orders.** The till does not know that an online customer has already paid for that piece. If both sell it, the online order cannot be sent. Its page then says "not on the shelf", and what a supplier still brings.
6. **The till says there is none, and the goods lie in front of you?** They may still wait to be checked. Ask the storekeeper: the till can sell them once they are put on the shelf in ERPNext.

## Web orders

7. **One named person looks through the draft web orders**, at fixed times during the day, and submits the ones that are right.
8. **An order with goods of two companies waits for a person.** Check the payment, then press **The payment is right**. Each company then has its own draft.
9. **Mobile Money: send nothing before the money is confirmed.** The order waits by itself until then.
10. **Work in ERPNext first, in this order: submit the Sales Order, pack, then submit the Delivery Note when the goods leave.** ERPNext then tells Medusa by itself. **Nobody presses Fulfil in Medusa** for such an order, so that the same goods are not marked twice. After that, press shipped and later delivered on that order in Medusa. **For a pickup**, do what the card on the order says: **Ready to Collect** when the goods are packed and set aside, and the Delivery Note when the customer takes them. *Where the card has no such button (an older version, or Ready to Collect not switched on for the shop):* submit the Delivery Note when the goods are set aside, because the shop then shows "ready to collect", and press picked up in Medusa when the customer takes them. Medusa sends the customer no message about sending or collecting: **tell the customer yourself**. If nobody comes, tell the person named for the day. (This holds once ERPNext reads the orders by itself. Until the person named for the day says so, note the number of every order that was packed in Medusa.) Never pack from a draft: a draft does not hold the goods for good.
11. **An order may be sent and invoiced in parts.** Each part takes its share of the tax and the delivery fee. *Older version (store app before 0.30.0):* make ONE invoice per order, when everything has been sent, because each part takes the whole tax and delivery fee again.
12. **When a customer returns only a part of an order**, the credit note gives back that part's share of the tax and delivery. Read it before you submit it. *Older version (store app before 0.30.0):* correct those lines by hand, because the draft gives back those of the whole order.

## Products

13. **Type numbers with a point: 12.50.** The PIM understands 12,50 too and shows what it understood; ERPNext's own forms are not changed by us. *Older version (PIM before 0.35.0):* a comma is left out without a word, so 12,50 becomes 1250.
14. **To stop selling a product online, press Stop selling this** on its page, with a reason. The till can still sell what is left. *Older version (PIM before 0.35.0):* use Not Sold Online; the status Discontinued does not take it off sale.
15. **Approving a product may be enough to put it in the shops.** Where Keep "Make It Ready" as a Separate Step is ticked in PIM Settings, a PIM Manager also presses **Make it ready for the shops**, and nothing goes to a shop before that. Ask which of the two holds before the first approval. *Older version (PIM before 0.35.0):* the second press is always needed.
16. **No bold, lists or tables in descriptions yet.** Matlao and the CETECH shop must first show them properly.
17. **No promotions in Medusa** until its team writes that they are safe (its issue 78).

## When something is wrong

Write down the order number and the time, take a picture of the screen, and tell the person named for the day. Do not try the same payment or refund a second time.
