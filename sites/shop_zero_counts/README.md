# Products that say "in stock" and cannot be bought

WooCommerce refuses a product in the basket when its stock is counted and the count is 0: "You cannot add that amount to the cart because there is not enough stock (0 remaining)". It marks such a product as sold out whenever the product is saved. A product that was imported or changed past WooCommerce can stand as in stock all the same: visitors see it in the lists, with **Add to cart**, and the press is refused.

`zero_counts.php` finds those products at a WooCommerce shop and puts them right, with a way back. It runs on the shop's own server with WordPress's command line tool, by somebody who may do that there.

| Word | What it does |
|---|---|
| `look` | Lists them: number, SKU, name. Changes nothing. Also what `wc/store/v1/products` shows any visitor as `low_stock_remaining` 0 beside `is_in_stock` true. |
| `soldout <file> [how many]` | Shows them as sold out, which is what WooCommerce would say of them. Typing a count above 0 on a product opens it again. |
| `uncount <file> [how many]` | Sells them without a count. Somebody may then order what is not there, so the owner decides this, never the program. |
| `undo <file>` | Back to what the file says, but only a product that is still as the program left it: one that somebody counted since keeps their count. |

The old values are written into the file before each product is changed, so a run that is cut off can be taken back as far as it came. A file that is there already is never written over.

Left alone: products with back orders allowed, products whose stock is not counted, drafts, and a main product that counts the stock of its choices (`look` names those; they are changed by hand).

## Order of steps on a real shop

1. A backup of the shop's database that was tried out, and the owner's yes for `soldout` or for `uncount`.
2. The practice or staging copy first: `look`, then the word with `5` at the end, look at the five products as a visitor, then all.
3. The same on the real shop. Then empty its page cache and look at three of the products as a visitor.
4. Keep the file with the way back outside the folder the web server shows.

Each product is saved the way WooCommerce does it, so that its lists and filters follow; count on several minutes for two thousand. A plugin that writes to customers when something is in stock again could do so after an `undo`: switch such messages off first.

## Tried

`try.php` makes six products on a practice shop, spoils two of them, walks all four words and removes the products again. Eight lines have to say ok (27 December 2026, WooCommerce 11.4):

```bash
docker cp sites/shop_zero_counts woo-shop:/tmp/zero
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/zero/try.php /tmp
```

It refuses to run anywhere else.
