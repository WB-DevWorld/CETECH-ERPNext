# Walking a shop as a customer without an account

After each step on a WooCommerce shop (a plugin, a repair, an update, an emptied page cache) somebody has to see that a customer can still buy. `walk.js` does the walk in a real browser, on a phone or a computer: the product list, one product, the basket and the checkout, for one town. It writes down what the customer meets, how long each page took, and takes pictures.

**It never presses "Place order".** It leaves no order, reserves nothing and pays nothing. The name, phone number and e-mail it types are made up.

```bash
node walk.js https://shop.example/                                  # a phone, Accra
node walk.js https://shop.example/ --desk --region Ashanti --town Kumasi --out /tmp/pictures
node walk.js https://shop.example/ --product product/practice-hammer/
node walk.js https://shop.example/ --closed product/not-on-sale-yet/    # must be sold out; the walk ends there
```

It needs Node and Playwright with a browser. `--at <ip>` is for a practice shop that only this machine knows. The exit code is 1 when a customer cannot get as far as "Place order" with a way to pay.

What it looks for:

- **The list:** which buttons its products carry, and how many of each. After a plugin that asks for the delivery place on the product page, a list that was stored earlier still shows the old **Add to cart**: then the page cache was not emptied.
- **The product:** it presses **Add to cart** first without choosing anything, as a hurried customer does, and says what the shop answers and whether the answer can be seen on the screen. Then it chooses region and town where the page asks for them, the first size and colour that is offered, and presses again.
- **A product that is not on sale (`--closed`):** its page opens, says that it is out of stock and has no **Add to cart**.
- **The checkout:** the delivery choices with their prices for that town, the ways to pay, and the totals.

One walk is a handful of page views, so it does no harm to a shop that sells. Still agree the time with whoever works on the shop. A walk with a made-up customer does not replace one order placed by a person on a real phone.

Tried on 27 December 2026 on the practice shop (WooCommerce 11.4) on a phone with both kinds of checkout, the older one and the one made of blocks, on a computer with the latter, and on a real shop that had no way to pay yet, which it said. On 28 December 2026 on the practice shop with a product in two sizes and two colours, a sold-out product, and one that is on sale given as `--closed`, which it refuses.
