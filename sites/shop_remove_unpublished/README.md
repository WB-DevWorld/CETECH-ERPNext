# Moving a shop's drafts and pending products to its trash

A WooCommerce shop can gather hundreds of products that nobody ever published. Once they stand in ERPNext, `remove_unpublished.php` takes them out of the shop's product list: by a written list, into the shop's own trash, with a way back. It runs on the shop's own server with WordPress's command line tool, by somebody who may do that there. It deletes nothing for good itself and never touches a picture.

The **list** is a private file made from WooCommerce's own product export. It never goes into a repository. The first line is the time of the export in UTC; then one product on a line with the state it had. Sizes and colours are not listed: they go with their product.

```
# as of 2026-01-31 18:00:00
product_id,state
101,pending
102,draft
```

| Word | What it does |
|---|---|
| `look <list>` | How many may go, and which stay and why. Changes nothing. |
| `do <list> <file> [how many] [pause]` | Writes all the shop holds of a product and its choices into `<file>`, then moves them to the trash. `pause` is in thousandths of a second after each product. |
| `undo <file> [pause]` | Back out of the trash, each with the state, address, days and text it had. Needs the products to be in the trash still. |

## What stays, whatever the list says

Everything is asked again at the moment a product is moved. Left alone and named is a product that

- is not a draft or pending as the list says, so also each one that was published since;
- was changed since the export, or has a choice that was;
- carries the hidden note `_cetech_new_arrival`: a new product that ERPNext sent;
- is named by an order, because the shop gives an order's line its SKU from the product;
- has a menu entry, or is another language (WPML) of a product on sale.

A product on sale that names one of them as a better choice is reported and does not keep it back: shoppers never saw it there.

## What to know before

- **The trash is not for ever.** WordPress empties it by itself after 30 days, and then `undo` has nothing to bring back. The file still holds every text and detail, and so does the shop's backup.
- **Pictures stay** in the shop's media library, also after the trash was emptied, because WordPress leaves them. A plugin may do otherwise ("delete pictures with the product"): on a copy of the shop, delete one product with a picture for good and see that the picture's address still answers. ERPNext's Items may show the shop's pictures by their address.
- Other plugins hear of every product that goes (search, page cache, shared stock, messages to other systems). That is seen on a copy of the shop only.
- The file for the way back lies outside the folder the web server shows. It may hold costs.

## Order of steps on a real shop

1. The owner's yes, an hour agreed with whoever else works on the shop, and a backup that was tried out.
2. On a copy of the shop first, all of the following, `undo` too.
3. `look`. Read which stay and why.
4. `do` for 20, look at the shop as a guest and in its product list, then the rest a few hundred at a time with a pause and a **new file each time**. It stops by itself when one product takes longer than 20 seconds. A run that was cut off is said again.
5. `undo` with every file, the newest first, if anything is wrong.

## Tried

`try.php` makes products of every kind on a practice shop, walks every word, stops in the middle of a product with choices, takes everything back, compares each value, empties one from the trash and removes the rest. Every line has to say ok.

```bash
docker cp sites/shop_remove_unpublished woo-shop:/tmp/remove
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/remove/try.php /tmp
```

On 31 December 2026 (WooCommerce 11.4) it also moved a real shop's list, about 900 products with 600 choices and their real names and texts, on a practice shop without that shop's theme and plugins: 78 seconds there, 22 seconds back, and no name, text, state, address or day differed afterwards. No real shop has had it yet, and a real shop is slower.
