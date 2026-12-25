# Opening day: rules for the people at the shop

For Monday 28 December 2026 and the days after, with PIM 0.34.0 and Commerce Bridge 0.28.1. Each rule says why. Rules marked **until repaired** end with a later version; we will say so here.

## The till

1. **Open a shift in the morning and close it in the evening, every day.** ERPNext refuses a sale on a shift from another day, and allows one open shift per till.
2. **An old shift that is still open must be closed first**, by somebody who counts the cash. Until then nobody can sell at that till.
3. **Before you sell the last piece of something, look at the draft web orders.** The till does not know that an online customer has already paid for that piece. If both sell it, the online order cannot be sent.

## Web orders

4. **One named person looks through the draft web orders**, at fixed times during the day, and submits the ones that are right.
5. **An order with goods of two companies waits for a person.** Check the payment, then press **The payment is right**. Each company then has its own draft.
6. **Mobile Money: send nothing before the money is confirmed.** The order waits by itself until then.
7. **Make ONE invoice per order, from the Sales Order, when everything has been sent** (until repaired). You may send an order in several parts. But each invoice made from a part takes the whole tax and delivery fee again, so two parts would charge them twice.
8. **When a customer returns only a part of an order**, correct the tax and delivery lines on the draft credit note by hand before you submit it (until repaired). The draft gives back the tax and delivery of the whole order.

## Products

9. **Type numbers with a point: 12.50, not 12,50** (until repaired). A comma is left out without a word, so 12,50 becomes 1250.
10. **To stop selling a product online, use Not Sold Online**, with a reason. The status Discontinued does not take it off sale yet (until repaired).
11. **After approval, a PIM Manager presses Make it ready for the shops.** Without that press the product does not go to the shop.
12. **No bold, lists or tables in descriptions yet.** Matlao and the CETECH shop must first show them properly.
13. **No promotions in Medusa** until its team writes that they are safe (its issue 78).

## When something is wrong

Write down the order number and the time, take a picture of the screen, and tell the person named for the day. Do not try the same payment or refund a second time.
