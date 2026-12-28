# Product kinds: which details each kind of product needs, and where they go

What a product needs on its page depends on what it is. This page says how the PIM asks for the right details for every kind of product, how those details reach a shop, and what is still missing. The owner asked for it on 24 December 2026, for all of Google's product categories.

[PRODUCT_PAGE_DATA.md](PRODUCT_PAGE_DATA.md) lists the places on the page. This page fills one of them, the specifications, for each kind of product. The matrix shared between the teams is [Complicated-Storefront issue 121](https://github.com/WB-DevWorld/Complicated-Storefront/issues/121).

**VERIFIED** on 24 December 2026 by reading and testing the code, except where a line says otherwise.

## The lists

They are files in the PIM, so every site has the same ones. The files are the truth, and this page does not repeat them.

| List | Where | Holds |
|---|---|---|
| Dictionary of details | [`data/product_kinds/details.json`](https://github.com/WB-DevWorld/cetech_pim/blob/main/cetech_pim/data/product_kinds/details.json) | 314 details in 24 groups: code, name, type, units, choices, a help line, and the field in Google's file where there is one |
| Kinds of product | [`data/product_kinds/kinds.json`](https://github.com/WB-DevWorld/cetech_pim/blob/main/cetech_pim/data/product_kinds/kinds.json) | 157 kinds. Together they cover all 5,595 categories of Google's list |

Each kind names its details as **must have** (`required`) or **good to have** (`recommended`). A detail in neither list is not asked. A kind also names what its versions differ by (`versions`), the photos and documents to collect, what goods sold used need as well (`used`), and how it may travel.

A PIM Manager picks a kind on the Product Families list with **Ready-made kinds**. The PIM shows it first, then makes the family and any details that are missing. Everything can be changed afterwards. The code is `cetech_pim/services/product_kinds.py` (PIM decision D52).

## What a storefront reads

| What | Field | Note |
|---|---|---|
| Every detail | `metadata.cetech_specifications`: a list of `{code, name, value, unit}` | Read by `code`. Names and choices can be reworded, codes stay |
| What the buyer chooses | The product's options and variants | Such as colour, size, pack size |

**A WooCommerce shop** reads them with the plugin CETECH Product Details: the same codes as fields on the product, asked by the same kinds and shown in sections on its page. The store app sends them as `cetech_details` when **Send Product Details** is ticked. On no shop yet (28 December 2026). How it works: [PRODUCT_DETAILS.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PRODUCT_DETAILS.md) in the store app.

Codes that a storefront may want to treat in a special way:

| Code | Means |
|---|---|
| `condition`, `condition_grade`, `known_faults` | New, refurbished, used or open box; how good it looks; faults and repairs. Show them near the price |
| `age_limit` | Lowest age to buy, 18 or 21. Showing it is not a check of the age |
| `net_amount`, `net_weight`, `net_volume` | What is inside. This is not the weight of the parcel |
| `size_label`, `size_system` | The size on the label, and whose sizes they are |
| `warranty` | The length, such as 2 years: a choice from a list (edition 2026-12-25.2), and words on a site that had it as text before. None means there is none |
| `warranty_by` | Who gives it: `maker`, `seller` or `maker_and_seller`. Empty means that nobody asked: then show no warranty |
| `country_of_origin` | Made in |
| `regulator_number`, `regulator` | Registration number, and the office that gave it |
| `colour_family` | One or more plain colours, for filters only. The page shows `colour`, the maker's own name |
| `vin` | The last 6 characters of a chassis number. The PIM never asks for the full number |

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
| 3 | A single used piece | The Bridge keeps 2 of each item back, so one piece shows as none. **Units Kept Back by Family** can change it, but a family may hold new and used goods | To build: nothing kept back when the product's condition is used |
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

## What the teams agreed

**RECOMMENDED**, agreed by the teams as engineers. **The owner has not approved it yet**, and what is his to decide is listed at the end. Agreed on 24 December 2026 in [issue 157](https://github.com/WB-DevWorld/CETECH-ERPNext/issues/157) between the PIM and Bridge, storefront, Medusa, Matlao and Delivery Engine teams. AccessLobby, POII and Tool Tracker hold no products and checked the result from outside. DonLoft has no objection, and its points on picture files are in [DonLoft issue 122](https://github.com/WB-DevWorld/DonLoft/issues/122). Corrections are welcome there until Friday 25 December, 18:00 Ghana time. Everything here is for after the opening. What a shop does with the data is in [Complicated-Storefront issue 124](https://github.com/WB-DevWorld/Complicated-Storefront/issues/124).

### Key findings

1. The lists can describe goods from every Google category. Real shop staff have not used them yet.
2. Describing is ahead of selling: services, sets, expiry dates, part quantities, single used pieces and rules by country are not finished from end to end.
3. The largest risk is missing or wrong data, not missing fields.
4. A must-have that does not fit is as harmful as a missing one, because staff can only answer it with something untrue. Matlao's team found this in our first version.

### Decisions

| # | Decision | Why |
|---|---|---|
| P1 | One dictionary, in the PIM, read by code. The names of a shop or marketplace are translated from it | The storefront team gave up its own list of 59 kinds |
| P2 | A missing barcode is a warning, and "has none" and "not known yet" are different answers. The PIM checks the last digit | Many goods have none, and a wrong one is worse than none |
| P3 | A version carries `metadata.cetech_specifications` with only what differs. The version wins, `value: null` means it does not apply, and an empty list means nothing differs | Whole lists on every version would make shops slow |
| P4 | Goods, service and download are marked first. Selling services comes later | A service sent as goods is refused at checkout |
| P5 | Nothing is kept back for used goods, by condition. One place sells a single piece, the till or the web | Two places can sell the same piece in the same minute |
| P6 | Goods by length or weight have a small ERPNext stock unit with an even price. The version says the unit sold, the usual unit and how many make one. Delivery is priced for each delivery, never for each unit | Medusa rounds part quantities. ERPNext does not change a stock unit once stock has moved |
| P7 | The PIM holds the rule on where goods may be sold. Medusa compares the address before payment, also for collection. Delivery HQ is not used to block a sale | "We don't bring it there" is not "it may not be sold there" |
| P8 | Goods with a lowest age stay off every shop until there is a check at the door | A sign-in or a tick box proves no age |
| P9 | Words in other languages come from the PIM's dictionary | One translation for all shops |
| P10 | Expired stock is left out in ERPNext before the figure is sent | Medusa has no batches |
| P11 | A missing weight never hides goods from flat-price delivery. No weight is sent rather than a guess | Delivery HQ asks for weight only where a delivery class needs it, and does not price by it today |
| P12 | Marks sit on the family and a product inherits them: by the piece, by length or weight, service, download, lowest age, used, ask first. A product may differ in *used* and in how it is sold. On *lowest age* and *ask first* it may only be stricter | Some families are mixed, but a safety mark must not be loosened product by product |

Delivery HQ decides how goods travel and what that costs. The Bridge sends it the way of carrying as `delivery_class`: `motorbike_parcel`, `car` or `bulky_truck_load`. Its `flags` are `[]` when somebody looked and none applies, and are left out when nobody looked. The PIM's battery and flammable boxes cannot tell these two apart today.

### The second round

The outside check brought 28 points (P13 to P18, T1 to T6, R1 to R6, DE1 to DE8, with P1 to P12 unchanged). The lists and the sending are repaired in cetech_pim pull request 110 and cetech_commerce_bridge pulls 115 and 117. Medusa and Matlao answered on the same evening, and nobody objects to a point.

**A rule for new must-haves:** the law asks for it, its absence can hurt somebody, or the twenty products or real returns show that buyers go wrong without it. Everything else is good to have. A category that needs a must moves to a kind that fits. A must is never added to a mixed kind that has no true answer for it.

| # | Decision | State |
|---|---|---|
| P13, T4 | Seven new kinds for goods that can hurt somebody: gas parts, batteries, chargers and power strips, fire extinguishers and alarms, electric shavers and dryers, condoms, needles and home tests, collectible weapons. Drinks name their allergens | Built |
| P14, DE4 | Fragile, battery and flammable have three answers: yes, no, nobody looked. A known yes is always sent, and an empty box is never sent as no | Sending built. The three answers in the PIM are to build |
| P15, T5 | A colour family beside the maker's colour name. Matlao uses it for its filter only, and guesses none from the name | Built |
| P16 | Only new goods sold by the piece go to a WooCommerce shop. Neither the Bridge nor the delivery plugin checks place, lowest age or marks there | A rule for staff until the marks are built |
| P17 | Can it be returned: yes, no, only unopened, nobody looked. A no never means no help with faulty or wrong goods | To build. The rule is the owner's. Medusa copies the mark to the order line, and Matlao shows "nobody looked" as its normal returns rule |
| P18 | Only the last 6 characters of a chassis number are asked for | Built |
| T1 | The present WooCommerce shop shows its own product number as the barcode. No import reads that field | The owner decides whether to empty it |
| T2, R5 | For each new channel we write down what it needs, how it splits versions and what it takes | When a channel is chosen |
| T3 | Nothing is sold to the European Union until the maker's name and address are recorded | A rule until the owner wants to sell there |
| R1, R2, R4 | Amount inside gives the unit price in Google's file. Three wrong hints to Google's fields are gone. A registration number names its office | Built |
| R3 | Ghana's energy label is good to have in five more kinds | Built |
| R6 | Weights from the old shop count as missing | A rule for staff |
| DE1 | The family's way of carrying is a start, and a pack may have its own | To build |
| DE2, DE7 | Delivery HQ gets a record for each piece and pack under the code it is sold by. Pickup Only becomes `collection_only` | Built, preview only |
| DE3 | More pieces than one trip carries: charge by the trip, and a quote by staff above a highest number | Delivery Engine and storefront |
| DE5 | A mark `dangerous`, worked out from the dangers | Delivery HQ's code accepts it since 24 December (acid, poison, pressure or explosives), and the service runs nowhere yet. An older copy refuses the whole set because of it, so the Bridge first checks that the service is new enough. The sending is to build |
| DE6 | The battery box means lithium, and is ticked only where practically the whole kind has one | Built |
| DE8 | Nobody asks Delivery HQ about services, tickets and downloads | With the marks |

**A third round, on the same evening:**

- **Eight more categories move** (Tool Tracker): extension cords, diving regulators, pool heaters, sauna heaters, electric knives, wood stoves and rugby headgear go to kinds that ask for what can hurt somebody, and lighters and matches get a kind of their own. In cetech_pim pull request 112, which waits until the opening is over. Hunting knives keep having no lowest age here until somebody who knows the law says otherwise.
- **A product that Delivery HQ can't read is refused alone** (Delivery Engine). The rest of the set is taken, the answer stays `200` and lists `refused` with `product_code` and `reason`, and a short code and the field's name for programs. The refused product then has no delivery price and no collection, and its old facts are never used. **The Bridge must show the list to staff.** Nothing is sent to Delivery HQ yet, so this goes into the first version of the sending: an answer with refusals is recorded as *partly taken*, never as done, and the same product shows up until it is accepted. If the answer has no `refused` field, the Bridge says that it doesn't know.
- `null` or a missing mark in `cetech_handling` means "nobody looked" for every shop, and never "no" (Medusa tried it, Matlao agrees).

No seller, business or buyer counts as verified because of an AccessLobby account today. "Verified purchase" comes from the order.

### How the disagreements ended

| Question | Views | Ended as |
|---|---|---|
| Must-haves that do not fit | Matlao: a nail clipper was asked for a registration number, and a hair remover not for ingredients | Matlao was right. Kinds went from 131 to 146, 525 categories moved, and tests guard it (cetech_pim pull request 107) |
| Used goods | We proposed a setting by family | We withdrew it, because a family can hold new and used goods |
| "Doesn't apply" on safety and legal details | Storefront: allow it with a reason and a second person | Not allowed there: the product needs another kind. The storefront team withdrew its proposal |
| "The maker doesn't say" | Storefront asked for every must-have in order, and we feared heavy lists | Only the codes answered that way are sent, and the page says "Ask us about …" |
| Must-haves added later | Storefront: do not take products off sale for them | Staff get a warning. Only a lowest age takes a product off sale until it is answered |
| Allergens for every drink | AccessLobby: withdraw it, because water is a drink too | Kept, because *None* is a true answer, and malt drinks hold barley. The twenty products test it |
| A full chassis number | AccessLobby: mark it for staff only | The PIM does not ask for the full number at all, so nothing can leak |
| Rows of new points | POII: reading names can go on for ever | The rule for new must-haves above. New ideas wait for the twenty products |
| Who rules on delivery | Medusa had proposed a rule of its own | Medusa withdrew it in favour of Delivery HQ |

### Who does what

No dates are promised. The order is agreed.

| Step | Who | Expected outcome |
|---|---|---|
| 0. Three answers for battery, flammable and fragile | PIM | Staff can say no, and nobody mistakes an empty box for one |
| 1. Twenty real products of five kinds on staging, with a wig and a hair relaxer among them | Shop staff with the PIM team. Matlao corrects the two hair kinds | We know the time each takes, and questions nobody can answer are cut |
| 2. Marks, a list per channel, way of carrying, specifications in the family's order | PIM and Bridge | No shop gets goods it cannot sell. Matlao takes only new goods sold by the piece, with at most 40 values of one choice |
| 2a. Rules for marked goods: offers they never get, or a quote by staff | Delivery Engine | Flammable goods are not offered a rider by accident |
| 3. Details by version, "doesn't apply" and "the maker doesn't say" | PIM and Bridge, then the storefronts | Each size shows its own power or weight |
| 4. Used goods | PIM and Bridge. Medusa keeps condition and faults on the order | A single used piece can be sold, and the buyer has its faults in writing |
| 5. Units and countries | PIM and Bridge. Medusa builds quantity rules and the check before payment | No order that cannot be cut, sent or lawfully sold |
| 6. Sets, batches and serial numbers by kind | ERPNext and Bridge | Expired stock is never offered |
| 7. New channels, one at a time | The owner chooses | One dictionary feeds each of them |

Also agreed: a PIM warning above about 100 versions, which blocks nothing.

### Still open

| Point | Waits on |
|---|---|
| A length that is really several pieces, such as 36 yards in three pieces of 12. Whole pieces only until then | All teams |
| Whether the old shop's false barcodes are emptied | The owner |
| Which goods can't be returned | The owner |
| Who prepares the twenty products | The owner |
| Whether goods with a lowest age or a licence are sold, and whether riders check a document | The owner |
| Which ways of carrying are offered, at what price, and whether flammable goods or goods with a battery go by rider | The owner |
| When Delivery HQ is switched on, and which new channel comes first | The owner |

## Google's file

The Bridge fills condition, gender, age group, sizes, amount inside, highlights and further details from these codes ([GOOGLE_FEED.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/GOOGLE_FEED.md), Bridge pull request 113).

## Changes

| Date | What |
|---|---|
| 24 Dec 2026 | First version |
| 24 Dec 2026 | Lists corrected to 146 kinds and 303 details (cetech_pim pull request 107). What the teams agreed in issue 157 |
| 24 Dec 2026 | Second round: 153 kinds and 307 details (cetech_pim pull request 110) |
| 24 Dec 2026 | Third round: eight more categories, products refused one by one by Delivery HQ, the answers of Medusa and Matlao |
| 24 Dec 2026 | 154 kinds; only real parts must say which makes and models they fit; a family remembers the edition of the list it came from (cetech_pim pull request 115) |
| 24 Dec 2026 | 308 details: who gives the warranty (cetech_pim pull request 122) |
| 25 Dec 2026 | 314 details: 51 that were typed as text are picked from a list, so that a shop can filter by them (PIM D69). A detail may come with several choices, one entry for each |
| 25 Dec 2026 | Matlao's second count: from at least 165 categories with a must-have that doesn't fit to 28, and its objection is closed. 157 kinds: hair pieces apart from wigs, cookers and water heaters by what they run on, and goods for hunting and archery that are no weapons (cetech_pim pull request 126). Still open: hand-driven coffee grinders and popcorn makers are asked for a power in watts, until "doesn't apply" is built |
