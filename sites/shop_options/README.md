# Missing options, colour squares and pages that are there twice

For a WooCommerce shop whose paints have more colours and sizes than WooCommerce makes at once, whose colours are chosen from a long list, and which has a page for one size or colour beside the page with all of them.

## Why options were missing

**Generate variations** makes at most 99 options at a press (50 on the older screen) and does not say that others are left. A paint with 40 colours in three sizes needs 120. Pressing again makes the rest, but nothing tells anybody to. The picker for colours shows at most 50 values. This was read in WooCommerce 11.4 (`WC_MAX_LINKED_VARIATIONS`; `woocommerce_admin_terms_metabox_datalimit`).

## The files

| File | What it does |
|---|---|
| `cetech-product-options.php` | Goes into `wp-content/mu-plugins`. Up to 300 options at a press and 300 values in the picker; a notice in the product's editor that names the combinations customers cannot buy; the addresses of joined pages lead to the page that stays, with the option chosen (moved for good, 301). Without the file all of this is gone again. |
| `options.php` | Adds options and joins pages by a written list: `look`, `do`, `undo`. |
| `colours.php`, `colours.json` | Gives each colour of the paint lists its colour, so that WoodMart shows squares: `look`, `do`, `undo`. |
| `try.php` | Walks all of it on a practice shop. |

The lists of a real shop (product numbers, prices) stay outside this public repository.

```bash
wp eval-file options.php look list.json
wp eval-file options.php do   list.json /private/back_1.jsonl        # all; or a number after it for that many, then a pause in ms
wp eval-file options.php undo /private/back_1.jsonl
wp eval-file colours.php look colours.json
wp eval-file colours.php do   colours.json /private/colours_back.json
wp eval-file colours.php undo /private/colours_back.json
```

## A list

```json
[
  {"keep": 10, "choice": {"Paint colour": "Suede", "Size": "20 Litres"}, "price": 600, "price_as": "Size", "sku": "10-SUEDE-20L", "stock": 20},
  {"keep": 10, "choice": {"Paint colour": "Black", "Size": "20 Litres"}, "price": 600, "price_as": "Size", "from": 31, "new_value": 1},
  {"keep": 10, "choice": {"Paint colour": "Cream", "Size": "20 Litres"}, "from": 32},
  {"keep": 40, "from": 41}
]
```

1. A missing option. `price_as` names the list the price goes by: the option is made only while every option of that size costs exactly this. It takes the trade prices and the tax class of its size and the picture of its colour.
2. A single page becomes an option the shop does not have yet. The option takes over the page's SKU, so the same Item in ERPNext stands behind it.
3. A single page is joined to the option that is there. The option keeps its own price and SKU. If only the single page could be bought, its number of pieces goes to the option.
4. Two single pages of the same goods.

What happens to a page that goes: it becomes **private**, never deleted; its orders stay with it; its reviews move; products that named it ("goes well with", a better choice) name the page that stays.

Left alone, with the reason said: a page that is not on sale, a price that changed or is more than a quarter away from the other one, a SKU that is taken, a combination that is there already.

`undo` deletes only options that the program made and that nobody bought; a bought one is switched off instead.

## Before and after on a real shop

- Order: the plugin file, missing options, new options, joins, then the lists that need the options of an earlier one, then the colours. `look` before each `do`.
- A backup first, and the files for the way back outside the folder the web server shows. The copy of the shop first.
- An option without an Item in ERPNext stops its orders there. Whoever keeps ERPNext gets the SKUs beforehand. A page that is joined to an option (3) leaves its old Item behind: switch it off or move its stock, never delete it.
- Another list that opens and closes products by SKU has to know the new SKUs, or it closes them again.
- Pages kept by a page cache or Cloudflare show the old state until they are emptied.
- The colours are proposals made from the names. Somebody who sells the paint looks at them; a colour is corrected under **Products > Attributes > Configure terms**, and `do` never overwrites it.
- `colours.php` also switches on WoodMart's name of the chosen colour beside the squares, because a phone shows no hint.

## Tried

`try.php` makes a paint, single pages and a review, walks every word and what is refused, and removes them. Nineteen lines have to say ok. `SHOP_INSIDE` is the shop's address as the container itself reaches it.

```bash
docker cp sites/shop_options woo-shop:/tmp/shop_options
docker cp sites/shop_options/cetech-product-options.php woo-shop:/var/www/html/wp-content/mu-plugins/
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes -e SHOP_INSIDE=http://localhost woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/shop_options/try.php /tmp
```

The practice shop has no WoodMart, WPML, B2BKing or WP Rocket: the squares themselves, a second language and stored pages are looked at on the copy of the real shop.
