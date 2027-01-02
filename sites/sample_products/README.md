# Sample products for staff who test

One made-up product for each product family, with everything a real product of that family should have:
words, key features, details, versions, a picture, a price and stock. Staff see in ERPNext, in the PIM and
at the WooCommerce shop how a well filled product looks, without anybody writing invented facts on a real one.
For **staging and practice sites only**. Every name starts with `SAMPLE`, every Item Code with `SAMPLE-`.

| File | What it does |
|---|---|
| `load_samples.py` | `load` makes the families that are missing, the Items, prices and stock, and each product through the PIM's own functions and checks; `send` puts them on the send list of one WooCommerce shop; `words` puts right a code such as "6_months" that an older `load` wrote into a plain text; `state` says what stands where |
| `publish_samples.php` | at the shop: `look`, `on` and `off` for the samples alone. The store app sends products as hidden drafts |
| `sample-pictures.php` | for a test shop that may call no outside address (`WP_HTTP_BLOCK_EXTERNAL`): a must-use plugin that reads the samples' pictures from the shop's own uploads folder; how to switch it on stands in the file. Copy `pictures/` into `uploads/sample-products/` first, and take the plugin out afterwards |
| `pictures/` | drawn pictures for families without a fitting photo (from Noto Emoji, Apache License 2.0, or drawn here) |

## Order

1. Back up the site and the shop.
2. At the shop: Secure Custom Fields and the store app's plugin CETECH Product Details, active **before** anything
   is sent. Otherwise the details are not taken, and every sample has to be sent again.
3. `bench --site <site> set-config -p cetech_sample_products 1`. Without it `load_samples.py` refuses the site.
   Never set it in production.
4. `load` without `--apply`, read what it says, then with it. It needs two logins that check and approve
   (`--checkers`), because the PIM lets nobody pass on what they sent themselves.
   `--prices` is the price list the shop's market reads; with another one the shop gets no price.
5. On the shop's connection: Sending Allowed, Send Product Details, Send Prices, Send Stock. Prices and stock go to
   **every** product that is linked to the shop, not to the samples alone: count the links first.
6. `send`, wait until the categories have gone, `send` again until nothing says that its category goes first.
7. Prices and stock follow with the store app's own rounds. `state`, then `publish_samples.php on` at the shop, and empty the shop's page cache.

## The content file

JSON, not kept here: `{"products": [ ... ]}`, each with `family` (a code of the PIM's ready-made kinds), `title`,
`short`, `long`, `features` (a list), `category` (its name), `google_category` (Google's number, an end category),
`picture` (an https address), `details` (`{code: value}`; the code of an option, a list of them, a number, words, or
`{"value": 2, "uom": "Kg"}`) and `versions` (`[{"item": "SAMPLE-...", "price": 65, "values": {code: value}}]`).
`goods` beside `products` are Items without a product in the PIM, for the till, the store and buying: a pack with a
barcode of its own (`pack`), a bulk price (`bulk`: from, to, price), serial numbers (`serial`), other `pieces`.
`waits` leaves a product with whoever checks. A second sample of a family needs a `key`. A version may name its `cost` for one piece; without it the
cost is 64% of the price, which can be under the lowest price of a company's pricing policy.
`load` also serves a shop at Medusa: the store app then sends the samples by itself, and `send` is not needed.
A detail that the family does not ask for on that site is left out and said.

## The way back

`publish_samples.php off` hides them at the shop. `load_samples.py retire` stops each in the PIM, writes its stock off and
switches its Items and bulk prices off. It deletes nothing, because orders that staff tried may name them.
