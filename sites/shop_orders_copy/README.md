# A second copy of a WooCommerce shop's orders

`copy_orders.py` reads a shop's orders with a **Read** key and keeps them in files that need no WordPress to open. It only asks. Nothing at the shop is changed, and it follows the shop nowhere else: a shop that sends it on to another address is refused, so that the key goes to the shop alone.

**Why.** Before a shop's orders are removed (a restart, a move to another shop), the business still needs them: for refunds and returns, for customers who ask, and for the accounts. The shop's own backup is the first copy. This is a second one, made by somebody else and in another form, with counts and sums to check it by. ERPNext is no copy of a shop's old orders: it reads only the orders placed after reading was switched on.

**It is not the shop's backup.** It keeps orders, refunds, order notes, customer accounts and coupons, as WooCommerce's API gives them. It does not keep pictures, pages, settings, or what other plugins store in tables of their own (a delivery plugin's deliveries, a wholesale plugin's price lists).

## Run it

```bash
python sites/shop_orders_copy/copy_orders.py https://<the shop's address> --out <a private folder>
python sites/shop_orders_copy/copy_orders.py --check <a private folder>/orders_copy_<day>_<time>
```

It asks for the Consumer key and the Consumer secret without showing them, or reads them from `WOO_KEY` and `WOO_SECRET`. They are never arguments and are written to no file. The key needs **Read** and a user who may see orders and customers (an administrator or a shop manager). Python's own library is all it needs.

- `--notes` also keeps the notes on each order. It asks the shop once for each order, so it is slow: leave it out for a first copy of a large shop.
- `--after` and `--before` keep only the orders placed between two moments.
- About 100 orders go with each question. A shop of 15,000 orders takes some minutes without `--notes`.

It ends with **0** when every count agrees with what the shop said it has, **1** when one does not (the shop changed while it was read: run it again), **2** when it was refused, with the reason in words. A challenge page from the service that guards the shop is named for what it is: the shop's owner has to let the machine's address through first.

On a live shop it is run on the owner's word, with a key the owner types himself.

## What it keeps

A new folder `orders_copy_<day>_<time>`, for its owner alone:

| File | What |
|---|---|
| `orders.jsonl` | Every order that is not in the shop's bin, one line each, exactly as the shop gives it: lines, taxes, delivery, payment method, payment reference, addresses, what plugins keep on it |
| `binned.jsonl` | The orders in the shop's bin |
| `refunds.jsonl` | Every refund, with its lines and the order it belongs to |
| `notes.jsonl` | With `--notes`: the notes on each order |
| `customers.jsonl` | Every customer account, with what plugins keep on it (a wholesale group, say) |
| `coupons.jsonl` | Every coupon |
| `orders.csv`, `order_lines.csv`, `refunds.csv` | The same for a spreadsheet. What a customer typed is never run as a formula |
| `SUMMARY.json` | For each list: how many were kept and how many the shop said it has. Orders by state, by payment method, by how they were made (the checkout, the shop's admin, a till, another program), how many are sales at the shop's own till (by the till's mark: `pos-rest-api` for WooCommerce's Point of Sale, `_is_vitepos` for the plugin Vitepos) and by month with their sums, the money refunded, the first and last order, and each file's sha256 |

## Check it

1. It ended with "Every count agrees with what the shop said it has."
2. `--check` on the folder says "The copy is whole." It reads the files again and compares each with the sha256 in `SUMMARY.json`. Run it again after the folder is copied anywhere.
3. A person compares two months of `SUMMARY.json` (orders and sum) with the shop's own report for those months.

## Keep it

The files hold customers' names, addresses and phone numbers. So:

- `--out` is refused inside a git repository. A copy never goes into one, or into a chat or a message.
- Keep it in two private places, and run `--check` on each.
- The owner decides how long it is kept: as long as refunds, returns and the accounts need it, and no longer.

## How it was tried

- `test_copy_orders.py`: sixteen tests against a stand-in shop on the same machine. Among them: it only ever asks, the key is written nowhere, nothing personal is printed, a changed file is found, a shop that says it has more than it gave ends with 1, a challenge page and a wrong key are named, a folder inside a git repository is refused.
- On the practice shop of [the WooCommerce journeys](../woo_journeys/README.md) (WooCommerce 11.4.1), 26 December 2026: 14 orders with a sum of 1,061.00, 1 refund, 67 notes and 1 customer, the same as the shop's own database held when counted there.
- Not yet run against the staging shop or the live shop.
