# Glossary

The words this project uses, in plain terms. On screen, staff see simpler words where these differ; the rules for that are in the PIM's [WORDING.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/WORDING.md).

## Products

| Word | Meaning |
|---|---|
| Family | A kind of product, such as cordless drills. It decides which questions the product page asks |
| Product (Product Model) | One product as a customer thinks of it, with all its sizes and colours |
| SKU | One thing you can put on a shelf: a product in one size and colour. Linked to exactly one ERPNext Item |
| PIM code | The permanent code of an SKU or a pack. It says nothing about the goods, so it never needs changing (D21, D32) |
| Offer | A way to sell an SKU: one piece, a box of 50, a metre |
| Listing | One product in one place of sale and one language, with its own approval |
| Sales surface | A place of sale, such as one web shop or the counter |
| Snapshot, sealed copy | An unchangeable copy of what was approved. Shops are only ever given sealed copies |
| Local text | Different words for one country, city or shop |
| Check-in | Starting a product from photos of the goods |

## Shops and orders

| Word | Meaning |
|---|---|
| Store, External Instance | One web shop the Bridge talks to |
| Store Connection | The page with that shop's key and its switches |
| Send list | Every change meant for a shop, kept until the shop confirms it ([SEND_LIST.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/SEND_LIST.md)) |
| Incoming list | Every message from a shop, kept until it is dealt with |
| Store Order | A shop's order as the Bridge read it, before it becomes a draft Sales Order |
| Difference | Something the shop and the PIM disagree about, found by the daily comparison |
| Live, Dry Run, Disabled | Whether the Bridge may send to a shop. Only Live sends |
| Switch, "off by default" | New behaviour that does nothing until a person ticks it. All of them are in [SWITCHES.md](../reference/SWITCHES.md) |
| Medusa | A commerce engine other teams run. For the Bridge it is a second kind of store |
| WooCommerce, B2BKing, WoodMart | The older web shop's software, its wholesale plugin and its theme |

## Business

| Word | Meaning |
|---|---|
| The owner | The one person who approves production, money, keys and business rules |
| Consolidated Businesses | The shop company: it sells to the customer. Other companies supply it ([ADR-0011](../adr/0011-shop-company-sells.md)) |
| Cost centre | Which shop or business a sale or an Item belongs to |
| Sales channel | Where a sale came from (web, till, desk). A dimension of its own, not a cost centre (L-21) |
| Lowest price, floor | The price below which a sale needs an approval (D34) |

## Building and running

| Word | Meaning |
|---|---|
| Frappe, ERPNext | The framework and the business system everything stands on |
| Bench, site | A Frappe installation, and one database with its files inside it |
| DocType, record type | A kind of record in Frappe |
| Migrate | Bringing a site's database up to the code's version |
| Suite image | One container image with Frappe, ERPNext, the other apps and both of ours |
| Manifest | The file that says which versions and which image an environment should run |
| Digest, fingerprint | The exact identity of an image. A tag can move; a digest cannot |
| Candidate | The manifest staging follows |
| Rehearsal | Running an update on a throwaway copy of real data first |
| Gated file | A file whose change waits for the owner ([ARCHITECTURE.md](../ARCHITECTURE.md) section 12.3) |
| ADR | A short record of one architecture decision |
| D-number | A product decision, in the PIM's [DECISIONS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) |
| H, L, W, R, K | Numbers in [the knowledge pages](../knowledge/README.md): history, lessons, what we would do differently, recommendations, known issues |
