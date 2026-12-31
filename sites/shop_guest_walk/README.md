# Walking a shop as a customer without an account

After each step on a WooCommerce shop (a plugin, a repair, an update, an emptied page cache) somebody has to see that a customer can still buy. `walk.js` does the walk in a real browser, on a phone or a computer: the product list, one product, the basket and the checkout, for one town. It writes down what the customer meets, how long each page took, and takes pictures.

**It never presses "Place order".** It leaves no order, reserves nothing and pays nothing. The name, phone number and e-mail it types are made up.

```bash
node walk.js https://shop.example/                                  # a phone, Accra
node walk.js https://shop.example/ --desk --region Ashanti --town Kumasi --out /tmp/pictures
node walk.js https://shop.example/ --product product/practice-hammer/
node walk.js https://shop.example/ --closed product/not-on-sale-yet/    # must be sold out; the walk ends there
node walk.js https://shop.example/ --product product/one/ --collect --with product/two/ --way "Next day"
                                                                       # one collected, one delivered, in one basket
node walk.js https://shop.example/ --product product/one/ --pieces 10 --again 5 --again-way "Same day"
                                                                       # the same product twice, in another way
```

It needs Node and Playwright with a browser. `--at <ip>` is for a practice shop that only this machine knows. The exit code is 1 when a customer cannot get as far as "Place order" with a way to pay.

What it looks for:

- **The list:** which buttons its products carry, and how many of each. After a plugin that asks for the delivery place on the product page, a list that was stored earlier still shows the old **Add to cart**: then the page cache was not emptied.
- **The product:** it presses **Add to cart** first without choosing anything, as a hurried customer does, and says what the shop answers and whether the answer can be seen on the screen. Then it chooses the first size and colour that is offered, delivered or collected, the region and town where the page asks for them, and presses again. A slow shop answers after ten seconds and more, so it waits up to a minute for the shop's word or for the basket to change.
- **Delivered or collected:** where the shop has the CETECH Delivery Engine, whether store pickup is offered for the product, which words about the goods stand on the page, how long the delivery choices take to load, and what the page then says of the day and the charge. With `--collect` and `--with`, whether both products reach one basket and the delivery is charged once.
- **The same product twice (`--again`):** ten pieces, then five more, if wanted with another delivery (`--again-way`), to be collected (`--again-collect`) or for another region (`--again-region`). It writes down each line of the basket with its price for one piece. The total on the basket page, at the checkout and in the shop's own count must be the same; if not, the walk ends with NOT RIGHT. A theme's quantity price is worked out for each line, so two lines of one product can carry two prices.
- **The place changed at the checkout (`--move Ashanti`):** to another region and back. The checkout, the shop's own count and the basket page must then name the first sum again, with the delivery charged once.
- **A product that is not on sale (`--closed`):** its page opens, says that it is out of stock and has no **Add to cart**. A product with sizes keeps the button on its page: then no size may be on sale, and with a size chosen the button must be shut.
- **The checkout:** the delivery choices with their prices for that town, the ways to pay, and the totals.

One walk is a handful of page views, so it does no harm to a shop that sells. Still agree the time with whoever works on the shop. A walk with a made-up customer does not replace one order placed by a person on a real phone.

Tried on 27 December 2026 on the practice shop (WooCommerce 11.4) on a phone with both kinds of checkout, the older one and the one made of blocks, on a computer with the latter, and on a real shop that had no way to pay yet, which it said. On 28 December 2026 on the practice shop with a product in two sizes and two colours, a sold-out product, and one that is on sale given as `--closed`, which it refuses. On 31 December 2026 on a real shop with the Delivery Engine: one product, and two products (one with sizes) delivered in one basket. Later that day on the same shop, now with store pickup: goods delivered and goods collected, one product twice in two ways, a product with sizes, on a phone and on a computer. The walk itself had three faults there, repaired: it gave up before the shop had answered, it took the price of a chosen size for an answer, and it asked for the delivery before the size.

A program is quicker than a person. The walk waits until the page no longer says that it is loading the delivery choices; pressed before that, **Add to cart** put nothing in the basket and gave no reason, which a customer in a hurry can meet as well.
