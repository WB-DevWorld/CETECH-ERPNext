# Mobile Money by hand, without another plugin

A shop whose payment service or Mobile Money plugin is not on in time can still sell. WooCommerce has a manual method of its own (**Direct bank transfer**): the customer orders, sends the money, and the order waits **On hold** until a person has seen it arrive. `manual_mobile_money.php` gives that method the name and the words of Mobile Money, and takes them away again.

Only a way out. A plugin that asks the customer for the transaction ID is better, because staff then compare an ID and not only an amount and a name. Never have both on: two ways with one name confuse customers and staff, and the program refuses it.

| Word | What it does |
|---|---|
| `look` | Says which ways to pay are on, and how the manual method stands. Changes nothing. |
| `on <file> <number> <name>` | Switches the manual method on as **Mobile Money**, with the number and the name customers see when they send. Writes the old settings into the file first. Bank accounts written down there earlier are not shown. |
| `undo <file>` | Back to what the file says, unless somebody changed the method since. Orders that already wait for their money stay as they are. |

It refuses, and changes nothing, when the number is not a Ghana number (0 or +233 and nine digits), when a file with that name exists, when the manual method is on already, or when another way of paying with "Mobile Money" or "MoMo" in its name is on.

## On a real shop

1. The owner's yes, the number and the name from the owner, and a backup of the shop's database.
2. `look`. Cash on delivery stays as the owner decided.
3. `on`, with the file outside the folder that the web server shows.
4. Empty the shop's page cache. Then, as a guest on a phone, put a product in the basket and look at the checkout: Mobile Money is offered.
5. Staff look at each order **On hold**, compare the amount and the sender with the Mobile Money account, and only then set it to **Processing**. The store app leaves such an order alone until then (Bridge versions that have the wait for an order whose money nobody has seen, 0.37.3 among them).
6. When the real way of paying is on: `undo`.

## Tried

`try.php` walks every word and its way back on a practice shop, everything it refuses, and one order as the checkout books it: on hold, no day paid, its goods kept for it, the number on the page after the order and in the customer's e-mail. Twenty lines have to say ok (27 December 2026, WooCommerce 11.4). It puts the shop's own settings back and refuses to run anywhere else.

```bash
docker cp sites/shop_manual_mobile_money woo-shop:/tmp/momo
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/momo/try.php /tmp
```
