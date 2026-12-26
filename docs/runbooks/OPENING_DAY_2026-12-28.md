# Opening day: rules for the people at the shop

For Monday 28 December 2026 and the days after, with PIM 0.34.0 and Commerce Bridge 0.28.1. Each rule says why. Rules marked **until repaired** end with a later version; we will say so here.

## The till

1. **Open a shift in the morning and close it in the evening, every day.** ERPNext refuses a sale on a shift from another day, and allows one open shift per till.
2. **An old shift that is still open must be closed first**, by somebody who counts the cash. Until then nobody can sell at that till.
3. **Check that the total equals the shelf prices before you take the money.** Our shelf prices already hold the tax. If the total is higher, the customer has no Customer Group: do not take the money, choose the customer **Walk in**, and tell the person named for the day.
4. **Mobile Money or card: empty the Cash line first, then choose Mobile Money, and look at the amount beside it before Complete Order.** The till puts the whole amount into Cash by itself; without this the sale is booked as Cash, without a warning. **For a return, check the method too**: the till puts the whole refund on Cash, also when the customer paid by Mobile Money or card.
5. **Before you sell the last piece of something, look at the draft web orders.** The till does not know that an online customer has already paid for that piece. If both sell it, the online order cannot be sent.

## Web orders

6. **One named person looks through the draft web orders**, at fixed times during the day, and submits the ones that are right.
7. **An order with goods of two companies waits for a person.** Check the payment, then press **The payment is right**. Each company then has its own draft.
8. **Mobile Money: send nothing before the money is confirmed.** The order waits by itself until then.
9. **Work in ERPNext first, in this order: submit the Sales Order, pack, then submit the Delivery Note when the goods leave.** ERPNext then tells Medusa by itself. **Nobody presses Fulfil in Medusa** for such an order, so that the same goods are not marked twice. After that, press shipped and later delivered on that order in Medusa. **For a pickup**, submit the Delivery Note when the goods are packed and set aside, because the shop then shows "ready to collect"; press picked up in Medusa when the customer takes them. Medusa sends the customer no message about sending or collecting: **tell the customer yourself**. If nobody comes, tell the person named for the day. (This holds once ERPNext reads the orders by itself. Until the person named for the day says so, note the number of every order that was packed in Medusa.) Never pack from a draft: a draft does not hold the goods for good.
10. **Make ONE invoice per order, from the Sales Order, when everything has been sent** (until repaired). You may send an order in several parts. But each invoice made from a part takes the whole tax and delivery fee again, so two parts would charge them twice.
11. **When a customer returns only a part of an order**, correct the tax and delivery lines on the draft credit note by hand before you submit it (until repaired). The draft gives back the tax and delivery of the whole order.

## Products

12. **Type numbers with a point: 12.50, not 12,50** (until repaired). A comma is left out without a word, so 12,50 becomes 1250.
13. **To stop selling a product online, use Not Sold Online**, with a reason. The status Discontinued does not take it off sale yet (until repaired).
14. **After approval, a PIM Manager presses Make it ready for the shops.** Without that press the product does not go to the shop.
15. **No bold, lists or tables in descriptions yet.** Matlao and the CETECH shop must first show them properly.
16. **No promotions in Medusa** until its team writes that they are safe (its issue 78).

## When something is wrong

Write down the order number and the time, take a picture of the screen, and tell the person named for the day. Do not try the same payment or refund a second time.
