# Would an order for each product of the shop find its stock item?

Run this before the first real order of a WooCommerce shop is read into ERPNext, and again after products were loaded, switched off or renamed. It only reads.

The store app finds the Item of an order line by the line's SKU. Where that Item is missing, switched off or a template, the whole order waits for a person under **Orders that need help**. That is safe, but on a shop's first day it should not be a surprise.

```bash
# in the bench's sites folder; the export is WooCommerce's own: Products, Export, all columns, all types
../env/bin/python -W ignore check_products.py <site> <product export.csv> --list <a private folder>/stops.csv
```

It counts the products and choices that a visitor can buy (published, with a price, in stock or on backorder), how many of them an order would find, how many of those have stock in ERPNext, and why the others would stop:

| What it says | What to do |
| --- | --- |
| no SKU at the shop | Give the product or the choice its SKU at the shop. A choice without one carries its product's SKU on the order |
| no Item in ERPNext with this code | Load or make the Item under exactly this code |
| the Item is switched off | A person decides: switch it on, or take the product off sale at the shop |
| the Item is a template | Give the choice its own SKU at the shop |
| the Item is not for selling | Tick Is Sales Item, or take the product off sale |
| the Item with this code is another product | **The one to settle first.** When a shop's products were loaded, a code that another product had already was given an ending (`-WEB`). An order carries the code without the ending and would book the wrong goods without stopping. Match the shop's product number to a PIM product that has the right Item (below), give the product another SKU at the shop, or watch for it by hand |

**A code that means another product, put right without touching the shop.** The store app asks first which PIM product the shop's product number is matched to, and looks at the SKU only when there is none. So: switch on the Item that is the shop's product (the `-WEB` one), add a PIM product with one version on that Item (it can stay a draft), and make a PIM External Entity Mapping for the shop: type product, External ID the shop's product **number**, Internal Name that PIM product. Tried on 27 December 2026 on the practice system: without the match the draft Sales Order booked the other goods, with it the right ones.

The export and the list hold the shop's products, prices and often its costs: they stay in a private folder.

Tried on 27 December 2026 on the practice system, with a made-up export of ten products and with a real shop's export of 9,568 lines. `test_check_products.py` holds the rules.
