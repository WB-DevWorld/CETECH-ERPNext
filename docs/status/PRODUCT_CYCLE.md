# The product cycle, from a customer's request to the hand-over

What the owner asked for on 26 December 2026: one product, from the moment a customer asks for something we do not have, through buying, receiving, the product's stages in the PIM, the shops and the till, to the order that is delivered or collected. This page says what does each step, which switch it sits behind, and how far it is proven. Whoever changes a step keeps its row true ([how](../knowledge/DOCUMENTATION_MAINTENANCE.md)).

## How far, in words that are never mixed

- **Built**: the code is written and its own tests pass.
- **In main**: merged into the main branch of its repository. That is not a release.
- **Walked**: done from end to end on the practice system ([`sites/journeys`](../../sites/journeys/README.md)), as the staff who do it, with a real Medusa and ERPNext's own books.
- **On staging** and **on production**: said only when it was put there and looked at there.

**State on 26 December 2026.** Everything on this page is built and in main of its repository. The one piece that waited for the owner's merge was merged by him that day, after the releases: see "Merged by the owner after the releases". It was released that day as PIM 0.37.0 and Commerce Bridge 0.31.0, which are for staging first. The test run of their image then failed in one of the store app's tests: the test leaned on a unit that the other app's tests had made differently, and nothing in the product was wrong. With that test repaired, Commerce Bridge 0.31.1 was released the same day; it also holds the two pieces under "Added after the walk", and it is the version for staging. Its image passed its test run that day: both apps' own tests on the one image, none failed, and the page check in a browser (run 51933424511 of this repository's Integration workflow). Two repairs came after 0.31.1 and are unreleased: the last two lines of "What walking it found". **On staging since 26 December 2026, 13:07 UTC:** PIM 0.37.0 with Commerce Bridge 0.31.1, put there and checked by the launch work, which then switched on most of this page's functions there (saved and read back; nobody had tried them on screen, and the timed jobs on staging were off). The door for customers' requests could not be switched on there: see "What staging found". **Walked:** 296 of 296 checks in 34 journeys, twice, with the Commerce Bridge's main as it stands with its pull request 156 (`709113e`), and the PIM's main (`bc17de7`) with its pull request 136, which changes tests and words only. The walks before it: 286 of 286 in 33 journeys, twice, with the same PIM and the Commerce Bridge's main (`a731da6`); 277 of 277 in 32 journeys on a practice system built afresh (PIM 0.37.0 `249e963`, Commerce Bridge `1073650`), 269 of 269 in 32 journeys (Commerce Bridge `35e9b72` with its pull request 154), 254 of 254 in 31 journeys after the releases (Commerce Bridge `08d14b8` with its pull request 153), and 233 of 233 in 29 journeys on the mains as they stood before the releases (PIM `58accb4`, Commerce Bridge `d75b1a7`). **On staging: nothing. On production: nothing.** Staging could not be reached that day.

Every new function starts off, or acts only when a person uses it. With every new box left as it is, a shop is sent exactly what it was sent before.

## Step by step

| Step | Who does it, and where | What does it | Starts | Walked in |
|---|---|---|---|---|
| A customer asks for something we do not have | Sales, stock or buying staff write a Customer Request in the store app. An online shop sends its customers' requests to a door of its own | Commerce Bridge `customer_requests.py` (decision D75); contract page `docs/CUSTOMER_REQUESTS.md` there | The staff form: there for whoever has the role. The shops' door: off | `a_customer_asks_for_goods_we_have_none_of`, `a_customer_asks_for_a_product_new_to_us`, `the_shops_door_for_what_customers_ask`, `two_shops_of_one_store_each_have_their_own_door`, `a_shop_adds_up_what_its_customers_asked_for` |
| Stock that runs low asks for more | ERPNext's own daily look at re-order levels | ERPNext; [`erpnext/buying`](../../erpnext/buying/README.md), steps `reorder` and `levels` | The script is dry until `--apply` | `stock_that_runs_low_asks_for_more` |
| Buying | A buyer asks suppliers, a head of buying approves, accounts pay. At the market: one cash bill that takes the goods in | ERPNext's own Material Request, Supplier Quotation, Purchase Order, Purchase Receipt and Purchase Invoice; the set-up script's steps `market` and `check` | As ERPNext is set up | `goods_are_bought_for_a_request`, `bought_at_the_market_for_cash` |
| Receiving, checking and units | A storekeeper takes goods into "Goods Received, To Check", checks them, and moves them to the shelf. Bought by the carton, kept in pieces | ERPNext; the script's steps `warehouses`, `units` and `inspect`. The store app refuses that warehouse as a shop's shelf. PIM `services/items.py` writes how many pieces are in a pack to the units of an Item it made (D77, the second part) | As ERPNext is set up. The PIM writing units: off | `goods_are_bought_for_a_request`, `a_carton_is_twelve_packs`, `the_pim_tells_erpnext_how_many_are_in_a_carton` |
| Stage 1: photos, papers, what the pack says | An Editor starts from photos and the barcode. AI reads the pack where it is switched on. A person corrects and checks one source text | PIM `services/check_in.py`, `check_in_measures.py`, `source_text.py`, `ai/library.py` (D37, D57, D72) | The AI: off. The rest: there | `what_the_pack_says_is_checked_by_a_person`, with the AI off |
| Stage 2: general details, versions, units, prices, codes | An Editor completes the product. The Item code is given when a version is first saved, the company's SKU at the press **General details are done**. The same product twice is shown before it is made | PIM `company_skus.py`, `details_done.py`, `twins.py`, `unit_pictures.py` (D73, D77); prices from the landed cost (D71) | There. Prices from cost: off | `a_customer_asks_for_a_product_new_to_us`, `the_price_follows_the_landed_cost`, `a_picture_shows_the_carton` |
| The till sells it before any online shop has it | **Can the till sell it?** says yes, or what is missing | PIM `services/till.py`; ERPNext's till | There | `the_till_sells_it_before_the_web`, `a_day_at_the_till` |
| Stage 3: words for each market, shop and language | An Editor writes or copies words and search phrases for a place or for one shop; a Manager checks them. No earlier stage is repeated | PIM `local_text.py`, `search_phrases.py` (D37, D74); Commerce Bridge `shop_words.py` (D80) | Writing: there. Sending each shop its own words: off | `words_for_one_shop_and_not_the_other`, `each_shop_its_own_words_and_where_wholesale_begins` |
| Delivery, set up for a shop and a market | A PIM Manager writes down a shop's delivery and pick-up choices and checks them; a product may wish otherwise for one shop | Commerce Bridge `delivery_setup.py`, `medusa/delivery_choices.py` (D76) | Holding new products until a set-up is checked: off | `a_new_product_waits_for_the_delivery_set_up` |
| Stage 4: pictures refined by AI | An Editor picks photos, a prompt of the library, and keeps or drops each result. The photo itself is always kept | PIM `refined_pictures.py`, `ai/refining.py` (D78) | Off | **Not walked**: no AI provider on the practice system |
| Publishing to the shops | By itself once a product is approved and made ready | Commerce Bridge sending, as before | As each shop's connection is set | `products_reach_the_right_shops` |
| One product, several companies | Each company that sells an item has its own SKU. An order line with a company's SKU finds its Item | PIM `company_skus.py` (D73); Commerce Bridge `company_skus.py`, several sellers (ADR-0014) | Sending SKUs and several sellers: off | `a_basket_of_two_companies`, `companies_kept_apart`, `two_companies_sell_one_product_each_under_its_own_sku`: who sells in each shop, each company's SKU beside its seller, an order from each shop in its seller's books, one stock count, and the goods passing to the second company before it hands its order over. An order line that carries a company's SKU: **tests only**, no shop sends one |
| The order and its payment | The shop takes the order and the payment; the store app reads it into a draft Sales Order. A paid order can submit itself | Commerce Bridge orders and payments; `paid_orders.py` (D79) | Submitting by itself: off, by the owner's choice | `paystack_says_it_three_times`, `mobile_money_waits_for_staff`, `the_last_piece`, `a_paid_order_submits_itself` |
| Packing, delivery or collection | Staff pack and make the Delivery Note. For an order the customer collects, a person presses **Ready to Collect**; the hand-over is the Delivery Note | ERPNext; Commerce Bridge `collection.py`, `medusa/collection.py` (D79) | Telling the shop: off | `an_order_sent_in_parts_adds_up`, `an_order_the_customer_collects` |

The decisions (D37 to D80) are rows of `docs/DECISIONS.md` in the PIM's repository.

## What walking it found

Each of these was found by doing the step at a real system, not by a test of its own, and each is repaired and walked again unless it says otherwise.

- A Medusa shop that is paid for several companies could not be given its Company for Orders, so its door for customers' requests answered 417 for ever. Older than this work.
- Goods on a Material Request that were then bought at the market with a cash bill went on counting as coming.
- A refused hand-over told staff to "say It arrived", a step the page does not offer for a refused change. It now names Try again now, which reads the order first and sends nothing twice.
- The send list keeps 240 characters of a refusal, so a longer line was cut in the middle of a word.
- ERPNext submits a Sales Order whatever the shelf holds and refuses only the Delivery Note. A paid order that submits itself now looks at the shelf first.
- A quantity price left open before the last one holds again where a later one ends, so more pieces cost more each. It is sent as the rules mean it and counted for staff. Found by the storefront team's own walk.
- A receipt line cannot be changed from cartons to pieces, and a part of a carton is refused. What works: take the whole carton in, then move broken pieces aside. Not repaired: it is ERPNext's rule, and the buying page says so.
- A replacement piece cannot be received until the broken one is returned. ERPNext's rule as well.
- For an order nobody collects, staff are told to cancel the Sales Order and then the order at the shop. Once they had, the store order asked them to "Cancel or change the Sales Order", which was cancelled already. It now says so, and names what is left: a payment if one was booked, then Dealt With by Hand. Found by the third walk.
- A product approved for the shops of two companies, and then put on its Not Sold On list for one of them, was still left out of a Medusa shop as "listed for two companies", with the advice to take it off one surface. So its later changes never reached the shop. The Not Sold On list now counts as taking it off, and the round's words say what is still to do. Found by the fourth walk; it concerns a shop with Several Companies May Sell the Same Product unticked, which is every shop today (Commerce Bridge pull request 154).

## Added after the walk

Two pieces came from the other teams' answers after the second walk and after the releases. Both are built and in main of the Commerce Bridge, and go out with Commerce Bridge 0.31.1. The second is **walked** since the third walk; the first is tried by its own tests on a bench only.

- **An order past a last day that the Delivery Engine named says "ask the shop before putting the goods back."** The engine's day is read once, and its team wrote that staff at the shop can keep a ready pick-up longer afterwards (issue 205 of this repository). Words only. Following a moved day is not built.
- **A shop can finish a line whose last pieces never come.** A line an online shop adds up for its own customers is marked as arrived only when all its pieces are here. Where the last pieces came broken and nobody sends new ones, the shop may have served its customers from the rest. Its call `told` is now also taken for such a line once its goods are ordered and some have come into its warehouse. Asked by the storefront team after its own walk (issue 206 of this repository). Walked on the practice system by both ways of buying: through a Purchase Order of which three of five came, and with goods bought at the market, where the buyer is told on the Material Request. The storefront team walked it on its own system too.

## What staging found

On 26 December 2026 the launch work put PIM 0.37.0 with Commerce Bridge 0.31.1 on staging and switched this page's functions on there one by one. One could not be switched on. It is repaired in the Commerce Bridge's pull request 156, merged that day (main `709113e`), for the release after 0.31.1.

- **The door for customers' requests knew one login and one company for a whole store.** The staging Medusa store holds two shops, built by two teams, and is paid for three companies. Giving it the one Company for Orders that the door asked for was refused, because the connection's sales surfaces all sell for one company while accounts of two more are listed; the advice in the refusal could not be followed, since those two sell from their stock locations alone. And had it been saved, both teams would have held the same key and every request would have gone into one company's books.
- **The repair.** Each shop's line under Sales Channel for Each Medusa Sales Channel names its own login and the shop or store its requests are for; the company is the one that shop or store belongs to, and the store itself needs none. A shop reads, changes, finishes and takes back its own lines only. On a Medusa store an account of another company is no longer refused. Nothing changes in what a shop sends. **Built and walked** on the practice system (`two_shops_of_one_store_each_have_their_own_door`); not on staging.

## What the owner's walk of staging found, and the guided staff path

On 26 December 2026 the owner walked staging himself and found that every function above was there and that staff still had to guess: what to do next, which of many buttons and links to press, and how to go back. The checks on this page had called functions; nobody had walked the screens as the staff who use them. The launch moved for it, and has no date until he has walked the repaired pages on staging.

What was built for it that day, and how far each part is. Nothing of it is released or on staging when this is written.

| Part | Where | How far |
| --- | --- | --- |
| A product's page as Step 1 to 4 and Review and publish: one step at a time, one main button named by what it does, "Back to Step n" and a separate "Return to My Work", the step in the address, Step 3 one shop and market at a time | cetech_pim pull request 139 (decision D81) | Built. Walked in a browser on the practice system as an Editor, a Reviewer and a Manager, with made-up toothbrush products |
| From a customer's request to the goods: each person's lists on the first page, a request's own page, a box on Material Request, Purchase Order and Purchase Receipt | cetech_commerce_bridge pull request 163 | Built. The first page walked as storekeeper, buyer, head of buying, sales and accounts |
| Each person's part of an order from paid to handed over, and two answers for the PIM's page (how a shop delivers, how far a product is at each shop) | the same pull request | Built. Looked at in a browser with made-up orders |
| The first page each staff role meets after sign-in, and the made-up toothbrush for the walks | [`erpnext/staff/first_pages.py`](../../erpnext/staff/README.md), [the page for staging](../runbooks/STAFF_PATH_ON_STAGING.md), [`sites/journeys/toothbrush.py`](../../sites/journeys/README.md) | Applied on the practice system. Not run on staging |
| The owner's tests of the path: C (safe movement) and G (real navigation) as scripts that press only what a person sees | [`sites/journeys/walk`](../../sites/journeys/walk/README.md) | C: 27 of 27 on the final page. G: last run before the final repairs, 21 of 26. Tests A, B, D, E and F have no script yet |

Still wrong and known: goods to receive and buying requests that no customer's request stands behind are on nobody's first page; a till cashier has no way to the till from sign-in; an order the shop cancelled after its Sales Order offers the wrong main button; a reviewer gets no notification, My Work shows the product; a login without a PIM role that opens a product's link gets Frappe's own refusal. An unaided trial by real staff has not been run.

## Not proven

- Anything on production. On staging: the versions are there and most functions are switched on (the launch work's report of 26 December), but none was tried on screen there, the timed jobs were off, and the door for customers' requests is off until the release after 0.31.1. The first walk on screen there is planned with the CETECH web shop's team, from 29 December 2026: [Walking the product cycle on staging](../runbooks/CYCLE_WALK_ON_STAGING.md).
- A real AI provider: reading the pack, writing words, refining pictures. All three were tried against stand-ins only.
- A real Delivery Engine, for an order the customer collects at a WooCommerce shop.
- Medusa letting the store app's key mark a fulfilment delivered: it answered 403 (issue 204 of this repository). Until then staff mark it in Medusa and press Try again now.
- Several companies selling one product, beyond the store app's own half. Walked on the practice system: who sells in each shop, each company's SKU beside its seller, an order from each shop, one stock count, the goods passing from the company that owns them to the one that sold them before it hands its order over, and the box unticked again. It was walked both ways: by hand, with the owning company's Sales Invoice and the Purchase Invoice made from it (`erpnext/companies/README.md`), where the store app only writes on the order that the goods are to come from the shop company's own shelf; and with Supplies the shop per online order ticked on the owning company, where the store app orders the goods from it when the order is submitted. Not proven: what a shopper is shown (Medusa's own half, its pull request 54, was not in the Medusa the practice system runs), one payment for a basket with two sellers, and a seller in US dollars.
- An order past a last day that the Delivery Engine named, and a day that staff at the shop moved later. An order past a last day the store app counts is walked, at the Medusa shop, with the days written back by the journey: the clock itself is not walked.
- Real staff doing each step without help.

## Merged by the owner after the releases

The PIM writing a pack's number of pieces to the units of its ERPNext Item (D77, the second part). It widens the standing rule on what the PIM may write to an Item by one row, and touches the test that guards that rule, so it was a pull request of its own that only the owner merges (cetech_pim pull request 134). He merged it on 26 December 2026. PIM 0.37.0 was released without it, so it goes out with the next PIM release. Its box in PIM Settings, **The PIM Also Writes the Units of Its Items**, starts unticked, and unticked it writes nothing. **Built and walked** on the practice system; not on staging.

## Waits for the owner's word

Who approves a purchase and from what amount. Which goods are inspected when they arrive. Whether damaged pieces are billed. How many days each shop keeps an order for collection. Whether part of the delivery fee is given back on a part return. A key for an AI service, with one that can edit pictures.

## Waits for other teams

- Medusa's team: the key's right to mark a fulfilment delivered. Its team answered on 26 December that the repair is built and goes in after the opening, and writes on issue 204 of this repository when it is on its staging. Until then staff mark it in Medusa and press Try again now, as the walks did.
- The Delivery Engine's team: a package that holds its last day to collect (`collect_by`) on its staging shop. It then walks one pick-up order through all four steps with us, and asks for the released Commerce Bridge on our staging first, which is 0.31.1 or later (issue 205 of this repository).
- The shops' teams: building against the door for customers' requests, and reading each shop's own words, the delivery wish and where wholesale begins.
- Medusa's team: its own half of several sellers (its pull request 54), which reads the list of sellers and each company's SKU. Until it is in, the two boxes stay unticked on every shop.
- The Delivery Engine's team: a staging engine that records pick-ups, to walk one order through its four steps.
