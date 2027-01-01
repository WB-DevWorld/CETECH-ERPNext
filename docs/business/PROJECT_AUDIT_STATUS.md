# Audit status

The whole-project audit the owner ordered on 31 December 2026, 15:53 Accra time. This page says how far it is, what was read in full, what was only sampled and what was not read, so that anybody can go on from here without starting again. Whatever stands under *Sampled* or *Not read* may hold something that these pages do not know.

| Phase | What | State on 31 Dec 2026 | Result |
|---|---|---|---|
| 1 | Inventory | Done | This page; the [index](../../PROJECT_KNOWLEDGE_INDEX.md); the full list is private |
| 2 | Business | Done from the owner's words and documents since 15 December | [Companies and storefronts](COMPANIES_AND_STOREFRONTS.md) |
| 3 | Decisions | Done for the same time; older ones second-hand | [Register](DECISION_REGISTER.md), BD-01 to BD-71 |
| 4 | Systems and who owns what | Done; existing pages checked and corrected | [Architecture](../ARCHITECTURE.md), [Connections](../CONNECTIONS.md), [Workflows](WORKFLOWS.md#which-system-is-responsible) |
| 5 | Workflows | Done as meant; the state of each step comes from the records of walks, which this audit did not repeat | [Workflows](WORKFLOWS.md) |
| 6 | Wanted and real | 49 requirements, each with how far it was really seen | [Wanted and real](WANTED_AND_REAL.md) |
| 7 | Between the systems | Done from our code and, in parts, the other teams' public code | The same page, last part |
| 8 | One knowledge base | Done | [Start here](README.md) |
| 9 | Every session reads it first | `CLAUDE.md` and `AGENTS.md` in this repository; the PIM's too (164); the store app's in Bridge 235 | |
| 10 | Gaps | 19, G-01 to G-19; G-15 is closed | The same page |
| 11 | Kept alive | From now on | Daily, and in full every third day |

**Of the 49 requirements** 14 are verified and implemented, 15 are implemented and not verified, 18 are partly implemented, and 2 are not implemented. *Verified* means by us on a practice system or on staging, never by staff at work.

## Checked against

CETECH-ERPNext `3bed847`, cetech_pim `cd87f9d` (0.44.0), cetech_commerce_bridge `77423d7` (0.39.0 and what was merged after it).

| | PIM | Bridge |
|---|---|---|
| Record types | 72 | 60 |
| Switches that start off | 63 | 78 |
| Lines of Python, about | 43,500 | 78,000 |
| Test functions | 1,557 | 2,866 |

## Read in full

| Where | What |
|---|---|
| CETECH-ERPNext (157 pages, 130 Python files) | `docs/business/`, `docs/ARCHITECTURE.md`, `docs/CONNECTIONS.md`, `docs/status/` (PRODUCT_CYCLE, LAUNCH_READINESS, PROJECT_STATUS), ADR-0014, the three pages about the journeys in `sites/`, `docs/contracts/`, `docs/plans/`, and the README pages of `erpnext/` for companies, tax, consolidated, receipts, buying, staff and prices |
| CETECH-ERPNext, fourth pass | The bodies of ADR 0016 to 0044; every page in `docs/runbooks/` |
| cetech_pim (24 pages, 492 Python files) | `docs/DECISIONS.md`, D1 to D82, and the log in `CLAUDE.md`; `docs/HOW_IT_WORKS.md`; the staff guide |
| Code, against the register (fourth pass, goes on) | PIM `services/`: company_skus, sku_codes, where_sold, stop_selling, readiness, ready_for_shops, details_done, till, listings, offers; twins, shop_media, product_path, source_text, not_taken, asked_for, check_in_measures, ai/library; `itemproduct_pricing/`: costs, engine, history. Bridge: company_skus, shop_words, off_sale, payments, paid_orders, order_parts, order_rounding, customer_details, customer_requests, bulk_prices, agreed_prices, regions, tills, till_returns; `medusa/`: sellers, stops, promise, orders, stock, quantity_prices, sale_prices; `woocommerce/`: stops, stock, prices, auto_send; `woocommerce/`: transform, comparison, quantity_tiers; `medusa/`: shared_payments, packs, trade_customers; `guided/`: between, market, late; sending/outbox, signin/only, signin/flow, paystack/check; `dispatch/`: money, cash; the rules of `company_settings/`. **All do what the register says**, but for G-01, which was known. One fault found: K-40 |
| cetech_commerce_bridge (61 pages, 539 Python files) | `docs/`: STOCK, MARKETS, DELIVERY_HQ, SHOP_CONTRACT, ORDERS, MEDUSA, MEDUSA_WEBHOOKS, CUSTOMER_REQUESTS, COMPANY_SETTINGS and its page for shops, STORE_CONNECTION, SENDING_PRODUCTS, SEND_LIST, INCOMING_LIST, INTAKE, IMPORTING_PRODUCTS, PICTURE_STORE, PRODUCT_DETAILS, FOR_THE_PIM, STAFF_GUIDE, ORDER_TAGS, SALES_CHANNELS, DAILY_SALES_AND_PROFIT, DISPATCH, WATCHING, WOOCOMMERCE_PLAN, ENGINEERING_NOTES; and the log in `CLAUDE.md` |
| Other teams, public | The Medusa team's page on sellers and currencies; the Delivery Engine's page on its link to the Bridge |
| The owner's messages since 15 December (about 456) | All short ones. Of the long ones: his two requirement documents, the messages on moving to the new system, the till, fulfilment, both WooCommerce shops and the weekly groups |

## Sampled

| Where | What was seen of it |
|---|---|
| CETECH-ERPNext | ADR 0009 to 0013 and 0015: status and decision. The README pages of `erpnext/pim` and `erpnext/bridge`: all but the end. **Every page and program of `erpnext/`, `sites/`, `base/`, `image/`, `storage/` and `docs/`: searched for the owner's decisions, not read** |
| cetech_pim | The code that gives and shows codes, companies, sellers, taxes and prices. All pages and code: searched for the owner's decisions |
| cetech_commerce_bridge | `docs/`: JOBS (all, long lines cut), TRADE_PRICES, WHOLESALE, QUANTITY_PRICES, PRICES, DELIVERY_SETUP, SIGN_IN, GOOGLE_FEED and PERSONAL_DATA (most of each), DELIVERY_ENGINE_FIELDS (the first part). The code that sends stock, prices and codes, that compares with the shop, and that books orders. All pages and code: searched for the owner's decisions |
| Code, the main part of each | PIM: review, logistics, batches, google_categories, how AI proposals are accepted, the price catalogue, unit_pictures, local_text, refined_pictures, check_in, ai/caller, items. Bridge: both_ways, supply_orders, collection, erasing, delivery_setup, markets, new_products, arrivals; Medusa: products, trade_prices, collection; WooCommerce: orders; the rider's page; what shops read of the company settings; sender, b2bking, sending/worker, medusa/comparison, the Google file; tax_lines; guided: orders, for_orders, product_shops, bring, came_back, invoices, withdrawn, counting, turns. Nothing against the register |
| Code, only what each module says of itself at its top: its purpose, its rules, what it refuses | Bridge: the other pages of `guided/`, `dispatch/board`, `picture_store/`, `receiving/`, bringing in and publishing at WooCommerce, price lines, WoodMart, the Delivery Engine's steps, local words, product details. PIM: simple, media, kind_setup, product_import, quality, evidence, google_chooser, from_items, description_html, voice_notes, cut_out, size_drawings, check_in_many, ai: proposals, prompts, refining. **Whether the code below does what is written there was not checked in this pass.** Nothing against the register |
| Other teams' public code | Medusa: decision register, how a shop sees a product. New CETECH storefront: sellers, catalogue, its data page, roadmap. Matlao and AccessLobby: by search. Delivery Engine: the start of its status page |
| The owner's messages | Six long ones only in their main part (every kind of product; the data platform; connected delivery; 18, 22 and 23 December), and long texts of other teams that he passed on |
| Staging | Read on 31 December by the thread that works there: versions, companies, switches, what was tried with AI, products sent. Nothing was pressed for this audit |
| Production | Read on 31 December, before its update of 1 January, by the thread that works there: versions, companies, switches, connections, counts. Compared with these pages; what it showed is private. Nothing was changed |
| cetech_pim `docs/history/` and cetech_commerce_bridge `docs/history/` | The parts on aims, rules, verified facts, plan and decisions, and every sentence that names the owner. The rest of the long log: not read |
| Private working papers | Company settings, several sellers, the product cycle, the update and the launch, the staff test, the audits, other teams' answers: most of them read; since the fourth pass also the go-live papers of the shops, the shop copy, the staff's test sheets and several answers of other teams. Usability, robots and older trial sheets: by list only |

## Not read

- **Production after its updates around the turn of the year.** It is to be read again then.
- **Most code, line by line**, in all three repositories, and the tests; what was read is named above. No test was run for this audit; the figures of the last release stand in its manifest.
- CETECH-ERPNext: most README pages under `sites/`, `deploy/`, `scripts/`, `storage/`.
- cetech_pim: the change log, most of `docs/history/`, `docs/WORDING.md`, `dev/`.
- cetech_commerce_bridge: `docs/quality/`, most of `docs/history/`, the change log and the test sheets; they are known from the log and the search only.
- Code of DonLoft, POII and the tool tracker; the archived old platform repository.
- **Conversations before 15 December.** Their main decisions are known second-hand, from the handover paper of 17 December (BD-50 to BD-53) and from what the code and its pages say (BD-61, BD-62).
- The books of several companies over a whole month: nobody has done this.

## Next

1. Prove on staging what is built for G-01, G-16, G-17, G-20 and G-21 (Bridge 237 and 241, PIM 165), before codes on a live shop are replaced and before stock or prices are ever sent to a WooCommerce shop.
2. Compare with production again after its next update, and correct the pages.
3. In the full review every third day: take one item from *Sampled* or *Not read*, read it from top to bottom, and move it up here.
4. Look at the switches again and give each an owner (G-08).
5. Ask the shops' teams about receipts (G-11) and to show the seller's SKU.

## Reviews

| Day | By | Read | Changed |
|---|---|---|---|
| 31 Dec 2026 | Knowledge base thread | The first half of the above | First version of all pages in this folder |
| 31 Dec 2026, second pass | Knowledge base thread | The rest of the above: the PIM's decisions to the end, more of the Bridge, other teams' public code, a reading of staging | *How far seen* for every requirement; G-16 to G-18; BD-54 to BD-66; who sells on the new CETECH shop corrected |
| 31 Dec 2026, third pass | Knowledge base thread | 22 more pages of the Bridge, 14 of this repository, private working papers, the first reading of production | BD-67 to BD-71, G-19, six more open questions for the owner. No requirement changed its state |
| 31 Dec 2026, fourth pass (goes on) | Knowledge base thread | The long-term design's 29 records, all runbooks, both long staff guides, the PIM's long manual, working papers, the aims and rules in the old logs, about 100 modules of code in full or in their main part, what about 55 more say of themselves, the shops' go-live papers and the staff's test sheets | No requirement changed. K-40, K-41; G-01 reaches Google's product file too; two more open questions for the owner in the register; outdated lines in ten pages of the three repositories |
| 31 Dec 2026, evening | Knowledge base thread | The owner's decision on prices, against D71 and the Bridge's code that sends prices, quantity steps and group prices and books an order's charges | BD-72, G-20, two requirements |
| 1 Jan 2027, evening | Knowledge base thread | The owner's words and answers since the last row, and every pull request's text | BD-74; the versions that hold the repairs (PIM 0.45.0, Bridge 0.40.0). No gap closed: staging has not had them yet |
