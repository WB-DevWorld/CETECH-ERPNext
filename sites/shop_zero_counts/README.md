# Products that say "in stock" and cannot be bought

WooCommerce refuses a product in the basket when its stock is counted and the count is 0: "You cannot add that amount to the cart because there is not enough stock (0 remaining)". It marks such a product as sold out whenever the product is saved. A product that was imported or changed past WooCommerce can stand as in stock all the same: visitors see it in the lists, with **Add to cart**, and the press is refused.

`zero_counts.php` finds those products at a WooCommerce shop and puts them right, with a way back. It runs on the shop's own server with WordPress's command line tool, by somebody who may do that there.

| Word | What it does |
|---|---|
| `look` | Lists them: number, SKU, name. Changes nothing. Also what `wc/store/v1/products` shows any visitor as `low_stock_remaining` 0 beside `is_in_stock` true. |
| `first [how many] [list]` | What staff count first: products that are sold out, in whole or in part, the ones that sold most at the top; 30 when no number is said. A list made elsewhere (the most visited products, say), one product number, SKU or address on a line, goes before them. Changes nothing. |
| `soldout <file> [how many]` | Shows them as sold out, which is what WooCommerce would say of them. Typing a count above 0 on a product opens it again. |
| `uncount <file> [how many]` | Sells them without a count. Somebody may then order what is not there, so the owner decides this, never the program. |
| `reopen <file> [how many]` | Puts right the products that say out of stock although one of their choices can be bought (below). |
| `free <file> [how many]` | The same for those that will say so at their next sale. |
| `undo <file>` | Back to what the file says, but only a product that is still as the program left it: one that somebody counted since keeps their count. |

The old values are written into the file before each product is changed, so a run that is cut off can be taken back as far as it came. A file that is there already is never written over.

Left alone: products with back orders allowed, products whose stock is not counted, and drafts.

## Products with choices

A product with colours or sizes can have a count of its own (the tick **Manage stock** on its Inventory tab) beside those of its choices. A choice without a count goes by the product's; a choice with one goes by its own, for the basket. The product itself always goes by its own count, whatever its choices have.

- **No choice has goods**: `soldout` sells out the product together with the choices that go by its count.
- **One choice has goods of its own, another goes by the product's 0**: `soldout` sells out only the latter; the product stays in stock.
- **Every choice counts for itself, and the product counts 0 too**: nothing is wrong for a buyer until anything about it is saved. The next sale of one size makes WooCommerce write "Out of stock" over the whole product, though the other sizes have goods. `free` takes the product's own count off beforehand, `reopen` afterwards; the counts of the choices stay as they are. `soldout` itself never lets this happen.
- **Such a product with a choice that has no count**: `look` names it for a person, who gives that choice a count and then takes the tick off the product.

`uncount` leaves every product with a count of its own alone, and its choices too: without a count they would go by the product's 0.

## Order of steps on a real shop

1. A backup of the shop's database that was tried out, and the owner's yes for `soldout` or for `uncount`.
2. The practice or staging copy first: `look`, then the word with `5` at the end, look at the five products as a visitor, then all.
3. The same on the real shop. Then empty its page cache and look at three of the products as a visitor.
4. Keep the file with the way back outside the folder the web server shows.
5. `first`, for the staff who count: a product shown as sold out sells nothing until somebody types what is on the shelf. On a copy of the shop it gives the same answer and asks nothing of the shop itself, because the copy holds each product's sales total.

Each product is saved the way WooCommerce does it, so that its lists and filters follow; count on several minutes for two thousand. A plugin that writes to customers when something is in stock again could do so after an `undo`: switch such messages off first.

## Tried

`try.php` makes products of every kind above on a practice shop, spoils them, walks every word and its way back, sells one size as WooCommerce books a sale, and removes the products again. Twenty-two lines have to say ok (27 December 2026, WooCommerce 11.4). On a copy of a real shop 2,066 products were sold out in 3 minutes 20 seconds with the version before this one, which left the products with choices to a person.

```bash
docker cp sites/shop_zero_counts woo-shop:/tmp/zero
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/zero/try.php /tmp
```

It refuses to run anywhere else.
