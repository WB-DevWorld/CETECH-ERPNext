# Product kinds: which details each kind of product needs, and where they go

What a product needs on its page depends on what it is. This page says how the PIM asks for the right details for every kind of product, how those details reach a shop, and what is still missing. The owner asked for it on 24 December 2026, for all of Google's product categories.

[PRODUCT_PAGE_DATA.md](PRODUCT_PAGE_DATA.md) lists the places on the page. This page fills one of them, the specifications, for each kind of product. The matrix shared between the teams is [Complicated-Storefront issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121).

**VERIFIED** on 24 December 2026 by reading and testing the code, except where a line says otherwise.

## The lists

They are files in the PIM, so every site has the same ones. The files are the truth, and this page does not repeat them.

| List | Where | Holds |
|---|---|---|
| Dictionary of details | [`data/product_kinds/details.json`](https://github.com/WB-DevWorld/cetech_pim/blob/main/cetech_pim/data/product_kinds/details.json) | 303 details in 24 groups: code, name, type, units, choices, a help line, and the field in Google's file where there is one |
| Kinds of product | [`data/product_kinds/kinds.json`](https://github.com/WB-DevWorld/cetech_pim/blob/main/cetech_pim/data/product_kinds/kinds.json) | 146 kinds. Together they cover all 5,595 categories of Google's list |

Each kind names its details as **must have** (`required`) or **good to have** (`recommended`). A detail in neither list is not asked. A kind also names what its versions differ by (`versions`), the photos and documents to collect, what goods sold used need as well (`used`), and how it may travel.

A PIM Manager picks a kind on the Product Families list with **Ready-made kinds**. The PIM shows it first, then makes the family and any details that are missing. Everything can be changed afterwards. The code is `cetech_pim/services/product_kinds.py` (PIM decision D52).

## What a storefront reads

| What | Field | Note |
|---|---|---|
| Every detail | `metadata.cetech_specifications`: a list of `{code, name, value, unit}` | Read by `code`. Names and choices can be reworded, codes stay |
| What the buyer chooses | The product's options and variants | Such as colour, size, pack size |

Codes that a storefront may want to treat in a special way:

| Code | Means |
|---|---|
| `condition`, `condition_grade`, `known_faults` | New, refurbished, used or open box; how good it looks; faults and repairs. Show them near the price |
| `age_limit` | Lowest age to buy, 18 or 21. Showing it is not a check of the age |
| `net_amount`, `net_weight`, `net_volume` | What is inside. This is not the weight of the parcel |
| `size_label`, `size_system` | The size on the label, and whose sizes they are |
| `warranty` | The length in words, such as 2 years. None means there is none |
| `country_of_origin` | Made in |
| `regulator_number` | Food and drugs registration number |

A site that made its own detail with another code before the lists came keeps its own. A storefront hides what it does not get and never fills it with an example.

## Who owns what is missing

| Missing | Who acts | What happens meanwhile |
|---|---|---|
| A must-have detail | The person who prepares the product in the PIM | The product cannot be approved |
| A good-to-have detail | The same person | The page leaves it out |
| Price or stock | Shop and stock staff in ERPNext | It is not sold |
| A barcode | Whoever receives the goods | Only a warning. Many goods have none, and Google asks for one only when the maker gave one |
| A detail no kind asks for | A PIM Manager adds it to the family | No code is needed |
| A place to show it | The storefront team | It stays in the list of specifications |

## What the systems do not do yet

| # | Gap | Now | Plan |
|---|---|---|---|
| 1 | Details that differ per version without being a choice, such as the power of each size | One value for the product | PIM and Bridge, to build; to be sent on the variant |
| 2 | Goods, service or download | Everything is sent as goods | PIM and Bridge, to build. The Medusa team found that a service sent as goods is refused at checkout |
| 3 | A single used piece | The Bridge keeps 2 of each item back, so one piece shows as none. **Units Kept Back by Family** on the store connection changes it | Set it to 0 for families of used goods |
| 4 | Half a yard, 0.5 kg | The Medusa team found that a part quantity is rounded to a whole one | Keep stock and prices in a whole small unit. A warning in the PIM, to build |
| 5 | Rules by country: not sold here, further details, a second registration number | **Can It Be Sent Abroad?** on the family and pack (D49) | To build |
| 6 | Customs code | In ERPNext at most, not sent | To build with row 5 |
| 7 | Sets of different products | ERPNext's Product Bundle is not read | To build |
| 8 | Batches, expiry dates, serial numbers | ERPNext has them, set by hand on each Item. Medusa has none, so expired stock must be left out before the figure is sent | To build: set by kind |
| 9 | Smallest order and steps | `cetech_order_rule` `{min, step}` on the variant is the shape the Medusa team proposed | Not sent until Medusa's basket enforces it |
| 10 | Which vehicle a part fits | Written as text | A table, once parts are a real business |
| 11 | Shopify, Adobe Commerce, Jumia, Jiji | No connection exists | The owner chooses |

A used piece needs its own code, because Medusa takes each barcode once.

Jobs, property and other adverts are not products here. Medicine, alcohol, tobacco, weapons and live animals can be described, but selling them needs the owner's decision and the rules of each country.

## Google's file

The Bridge fills condition, gender, age group, sizes, amount inside, highlights and further details from these codes ([GOOGLE_FEED.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/GOOGLE_FEED.md), Bridge pull request 113).

## Changes

| Date | What |
|---|---|
| 24 Dec 2026 | First version |
