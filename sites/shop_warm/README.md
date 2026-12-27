# Filling a shop's page store before customers come

A WooCommerce shop with a page store answers a stored page in under a second and builds a fresh one in several. After the store was emptied, the first visitor of every page waits. `fill_page_store.py` is that first visitor: the front page and a list of important addresses first, then everything the shop's own sitemap names.

```bash
python3 fill_page_store.py https://shop.example/gh/ --look                                  # how many pages
python3 fill_page_store.py https://shop.example/gh/ --first first.txt --minutes 60 > asked.csv
```

It asks one page at a time with a pause of 1.5 seconds and only reads. It leaves out basket, checkout, account and every address with a question mark. After each 20 pages it asks the front page, and it stops when that takes more than 5 seconds, after three refusals or faults in a row, or when its minutes are over. `asked.csv` holds number, state, seconds and address.

It runs on a live shop only with the owner's yes and while no other team works there. If the shop's page store fills itself (WP Rocket's "Activate preloading"), that is enough: look first whether it does.

Tests: `python3 -m unittest sites/shop_warm/test_fill_page_store.py`.
