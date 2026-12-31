# Putting a shop's products on sale batch by batch

A WooCommerce shop starts with a first group of products in stock, and the next group follows every week, until a whole list has been on sale. `weekly_batches.php` does one step at a time, with `batches.php` beside it. It runs on the shop's own server with WordPress's command line tool, by somebody who may do that there. It deletes nothing and changes no name, price, picture, address, category or publishing state.

The **plan** is a private file with one product on a line, `batch,product_id`. It never goes into a repository. A line `0,<number>` names a size, colour or product whose price is not right yet: `open` keeps it closed, and opens it when the line is gone and the batch is said again.

| Word | What it does |
|---|---|
| `look <plan>` | For each batch: how many products, opened, on hold, can be bought now, cannot be opened and why. Also how many products outside the plan can be bought. Changes nothing. |
| `open <plan> <batch> <count> <file> [how many] [pause]` | Each product of the batch, or **each** of its enabled sizes and colours, is counted, has that count and is in stock. |
| `hold <plan> plan\|everything <file> [how many] [pause]` | Out of stock until its batch comes: the later batches of the plan, or with `everything` also every published product outside the plan. Batch 1 and what was opened are never touched. |
| `check <plan> <batch\|waiting> <count> <report.csv>` | Reads every product back and writes the lines of the register: price, planned and real count, stock status, when it was opened, result, notes. Changes nothing. |
| `undo <file> [more files]` | Back to the values in the files, but only what is still as the program left it. Name **all** the files of the steps that are to be undone in one go; their order does not matter. |

`<file>` is the way back. Each product's old values are written into it before the product is changed; an earlier file is never written over. `pause` is in thousandths of a second after each product. `LEAVE_OPEN=123,456` before the command passes those products over in `hold`.

## What it takes care of

- **Nothing is opened twice.** Each opened product, size and colour carries a hidden note (`_cetech_batch_opened`). Running a batch again passes over it, so sold pieces never come back and a count that staff typed stays.
- **Nothing is ever opened without a price above 0**, because WooCommerce sells a product at 0.00 when somebody typed 0. A product without a price, or with only such sizes, is closed and named; a single size without one is closed and the others open. Say `open` for the batch again once the price is there.
- **A run that was cut off goes on where it stopped**, `undo` too: say the same again, with a new file name for `open` and `hold`. A note says "unfinished" until the stock of its product is saved. A run stops by itself when one product takes longer than 20 seconds.
- **On hold means that counting is switched off**, not that the count is 0. WooCommerce would call a product with a count above 0 in stock again as soon as anybody saves it. The old count stands in the file and in a hidden note (`_cetech_batch_held`). "Out of stock" beside a count above 0 is closed in the same way; a count of 0 is left as it is.
- **A count above 0 that staff typed on a product on hold opens it before its week**, and its batch then leaves that count alone. `hold` names such a product and does not take the count away. Batch 1 is different: it sets every count, because the owner decided so.
- **Products with choices** go by the counts of their choices alone. With a count of its own as well, the product would close all of them at the next sale.
- Choices that are switched off stay as they are. Products that are not published are named and left.

## Order of steps on a real shop

1. The owner's yes, a backup that was tried out, and an hour agreed with whoever else works on the shop.
2. On a copy of the shop first, all of the following.
3. `look`, then `open ... 1`, then `check ... 1`. The shop may stay like this: the first batch is open and everything else is as before.
4. `hold`, a few hundred at a time with a pause, then `check ... waiting` and `look`: no other batch, and nothing outside the plan, can be bought.
5. Empty the page cache once at the end. Opened products renew their own stored page where the shop uses WP Rocket; for products on hold, and for the lists, the one emptying at the end does it.
6. Keep the files outside the folder the web server shows.

## Tried

`try.php` makes products of every kind on a practice shop, walks every word, sells some, cuts a run off, takes everything back and removes the products. Every line has to say ok.

```bash
docker cp sites/shop_weekly_batches woo-shop:/tmp/batches
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/batches/try.php /tmp
```

Try it with what the real shop has. Many shops keep what they read between requests (Redis), and then a run that is killed can leave an old copy behind; each step therefore starts from the database. `try_cut.php` with `-e WRITTEN=1` cuts off right after a write, before that memory has heard of it.

`try_cut.php`, run the same way, stops the steps on a product at every single write to the database, says them again and compares with a run that was left alone. A number behind it takes one of its eight kinds of product only, so that they can run side by side; all of them take a few minutes.

On 30 December 2026 (WooCommerce 11.4) it was also walked with the stock figures of a real shop, about 9,500 products and choices, on a practice shop without that shop's theme and plugins: 99 products with 1,143 choices opened in half a minute, about 2,600 products closed in under three minutes, with the run killed half way and said again, and everything taken back from all three files in one go. No value differed afterwards. A real shop is slower.
