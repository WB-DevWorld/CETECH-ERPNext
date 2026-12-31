# Scripts run against a site

Moved here on 16 Dec 2026 from `cetech_pim/dev/practice_site`, `cetech_pim/dev/rebuild` and `cetech_commerce_bridge/dev/practice_site`. Only the scripts still in use came across; the one-off scripts of November's pilot stay in the apps' history.

This repository is public, so no real name is written here. Each script reads the real values from the server's environment (keep them in a file only root reads, such as `/etc/cetech/site.env`):

| Variable | Meaning |
|---|---|
| `SITE` | the site's name |
| `PROJECT` | the Dokploy compose project whose containers run it (`<project>-backend-1` and so on) |
| `BACKEND` | for `rebuild/` only: the backend container of the real site |
| `SHOP_URL_LIVE`, `SHOP_URL_STAGING` | for `rebuild/` only: the shop addresses put on the store records |

| File | What it does | Changes the site? |
|---|---|---|
| `rehearse_on_copy.sh` | Rehearses an upgrade on a throwaway copy made from a backup | No (the live stack is only read) |
| `upgrade_site.sh` | After a Deploy: backup, install the store app if missing, migrate, compare counts, run the checks | **Yes**, on the owner's word only |
| `restore_test.sh`, `restore_test.py` | Brings a copy back into a new, closed site on a throwaway bench, compares and times it: [the page](../docs/runbooks/RESTORE_TEST.md). `record`, on the real site, only reads and writes one small file beside the copy | No |
| `load_test/` | Fills a test site and lets twenty logins work on it: [its page](load_test/README.md). Refuses any other site | Only a test site |
| `staff_test/` | Makes a test site ready for staff: reads what is on it, then switches on what a private list names, refuses a site that could reach a real shop, real mail or real money, and keeps the way back: [its page](staff_test/README.md) | **Yes**, a test site only, after a backup |
| `page_check/` | Opens the staff pages in a browser and fails on a script error or on typed script that runs: [its page](page_check/README.md). Refuses any other site | Only a test site |
| `journeys/` | Builds a practice system with a real Medusa and walks orders, the till and wholesale into the books: [its page](journeys/README.md). Refuses any other site | Only a test site |
| `woo_journeys/` | Builds a practice system with a real WordPress and WooCommerce and walks a product to the shop and a guest's order back into the books: [its page](woo_journeys/README.md). Refuses any other site | Only a test site |
| `shop_orders_copy/` | Reads a WooCommerce shop's orders, refunds, customers and coupons with a Read key into a private folder, with counts and sums to check: [its page](shop_orders_copy/README.md). It only asks the shop | No: it reads a shop, and touches no site |
| `shop_copy_check/` | Checks a fresh copy of a live WooCommerce shop from outside: the copy answers and not the live shop, no real payment, nobody is told, the same products and prices: [its page](shop_copy_check/README.md). It only asks, and asks the live shop five things as a visitor | No: it reads two shops, and touches no site |
| `shop_products_check/` | Before a shop's first real order is read: would an order for each product a visitor can buy find its Item in ERPNext, and why not: [its page](shop_products_check/README.md). Reads a site and the shop's product export | No: it only reads |
| `shop_zero_counts/` | On a WooCommerce shop's own server: products that stand as in stock with a count of 0, so that a visitor sees Add to cart and is refused; shows them as sold out or sells them without a count, with a way back: [its page](shop_zero_counts/README.md) | Only with the owner's yes, after a backup |
| `shop_remove_unpublished/` | On a WooCommerce shop's own server: moves drafts and pending products to the shop's trash by a written list, with all it holds of them kept in a file first and a way back: [its page](shop_remove_unpublished/README.md) | Only with the owner's yes, on a copy of the shop first |
| `shop_weekly_batches/` | On a WooCommerce shop's own server: puts a list of products on sale batch by batch, each with the same count, and keeps the rest out of stock until their week, with a register and a way back: [its page](shop_weekly_batches/README.md) | Only with the owner's yes, after a backup |
| `shop_manual_mobile_money/` | On a WooCommerce shop's own server: switches WooCommerce's own manual way of paying on as Mobile Money with the owner's number, for a day when no other way to pay is on, with a way back: [its page](shop_manual_mobile_money/README.md) | Only with the owner's yes, after a backup |
| `sample_products/` | Made-up sample products for staff who test, one for each product family, loaded through the PIM and sent to a WooCommerce shop: [its page](sample_products/README.md) | Staging and practice sites only; refuses any other |
| `shop_guest_walk/` | From any computer with a browser: walks a WooCommerce shop as a customer without an account up to "Place order", which it never presses, and says what stopped it: [its page](shop_guest_walk/README.md) | Any shop, at an hour agreed with whoever works on it |
| `shop_card_messages/` | On a WooCommerce shop's own server, before its first card payment: asks Paystack for its signed ping and says whether the shop's Paystack plugin believed it; changes nothing, makes no order, shows no key: [its page](shop_card_messages/README.md) | Any shop with Paystack's plugin 5.9.0 or later |
| `shop_page_text/` | On a WordPress shop's own server: changes the words of one page by a written plan, with a way back: [its page](shop_page_text/README.md) | Only with the owner's yes to the new words, after a backup |
| `shop_options/` | On a WooCommerce shop's own server: makes options of a product that WooCommerce left out at 99, joins pages that are there twice and leads the old address to the page that stays, gives paint colours their squares, each with a way back: [its page](shop_options/README.md) | Only with the owner's yes, on a copy of the shop first |
| `paystack_try/` | On a **test copy** of a WooCommerce shop with Paystack's plugin in test mode: one test payment with nobody at a browser, to see that Paystack's message alone marks the order paid and that the goods leave the stock once | Only with the owner's yes, after a backup |
| `shop_warm/` | Asks a shop's pages one at a time after its page store was emptied, so that customers do not wait; stops when the shop gets slow: [its page](shop_warm/README.md) | Only with the owner's yes, reads only |
| `checks/` | Read-only checks run by the two scripts above (`check_after_migrate.py`, `check_send_list.py`, `try_examples_on_copy.py`, which refuses any site not named `rehearse*`) | No |
| `checks/read_baseline.py` | What a site is running, one fact a line, to compare before and after a deploy: versions, every tick box of the two apps, roles and their Home Pages, workers, and what a browser compares before it uses a page it kept. [The staff path on staging](../docs/runbooks/STAFF_PATH_ON_STAGING.md) uses it | No |
| `rebuild/` | Rebuilds the PIM site from production's backup in storage; see its README | Only `swap`, with `--confirm` |

Rules: production is never contacted (the source is its backup); nothing here holds a key; a change to a real site waits for the owner's word.
