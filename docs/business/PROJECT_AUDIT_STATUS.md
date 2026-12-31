# Audit status

The whole-project audit the owner ordered on 31 December 2026, 15:53 Accra time. This page says how far it is, what was read in full, what was only sampled and what was not read, so that anybody can go on from here without starting again. Whatever stands under *Sampled* or *Not read* may hold something that these pages do not know.

| Phase | What | State on 31 Dec 2026 | Result |
|---|---|---|---|
| 1 | Inventory | Done | This page; the [index](../../PROJECT_KNOWLEDGE_INDEX.md); the full list is private |
| 2 | Business | Done from the owner's words and documents since 15 December | [Companies and storefronts](COMPANIES_AND_STOREFRONTS.md) |
| 3 | Decisions | Done for the same time; older ones second-hand | [Register](DECISION_REGISTER.md), BD-01 to BD-66 |
| 4 | Systems and who owns what | Done; existing pages checked and corrected | [Architecture](../ARCHITECTURE.md), [Connections](../CONNECTIONS.md), [Workflows](WORKFLOWS.md#which-system-is-responsible) |
| 5 | Workflows | Done as meant; the state of each step comes from the records of walks, which this audit did not repeat | [Workflows](WORKFLOWS.md) |
| 6 | Wanted and real | 47 requirements, each with how far it was really seen | [Wanted and real](WANTED_AND_REAL.md) |
| 7 | Between the systems | Done from our code and, in parts, the other teams' public code | The same page, last part |
| 8 | One knowledge base | Done | [Start here](README.md) |
| 9 | Every session reads it first | `CLAUDE.md` and `AGENTS.md` in this repository; the two apps' in pull requests PIM 164 and Bridge 235 | |
| 10 | Gaps | 18, G-01 to G-18; G-15 is closed | The same page |
| 11 | Kept alive | From now on | Daily, and in full every third day |

**Of the 47 requirements** 13 are verified and implemented, 13 are implemented and not verified, 18 are partly implemented, 1 is implemented differently from the decision (G-01), and 2 are not implemented. *Verified* means by us on a practice system or on staging, never by staff at work.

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
| CETECH-ERPNext (157 pages, 130 Python files) | `docs/business/`, `docs/ARCHITECTURE.md`, `docs/CONNECTIONS.md`, `docs/status/` (PRODUCT_CYCLE, LAUNCH_READINESS, PROJECT_STATUS), ADR-0014, the three pages about the journeys in `sites/` |
| cetech_pim (24 pages, 492 Python files) | `docs/DECISIONS.md`, D1 to D82, and the log in `CLAUDE.md` |
| cetech_commerce_bridge (61 pages, 539 Python files) | `docs/STOCK.md`, `MARKETS.md`, `DELIVERY_HQ.md`, `SHOP_CONTRACT.md`, and the log in `CLAUDE.md` |
| Other teams, public | The Medusa team's page on sellers and currencies; the Delivery Engine's page on its link to the Bridge |
| The owner's messages since 15 December (about 456) | All short ones. Of the long ones: his two requirement documents, the messages on moving to the new system, the till, fulfilment, both WooCommerce shops and the weekly groups |

## Sampled

| Where | What was seen of it |
|---|---|
| CETECH-ERPNext | ADR 0009 to 0013 and 0015: status and decision. ADR 0016 to 0044: only the status, which is "proposed" for each. **Every page and program of `erpnext/`, `sites/`, `base/`, `image/`, `storage/` and `docs/`: searched for the owner's decisions, not read** |
| cetech_pim | The code that gives and shows codes, companies, sellers, taxes and prices. All pages and code: searched for the owner's decisions |
| cetech_commerce_bridge | `docs/`: JOBS (all, long lines cut), TRADE_PRICES, WHOLESALE (most), MEDUSA and ORDERS (the first two fifths), QUANTITY_PRICES, DELIVERY_SETUP, CUSTOMER_REQUESTS, PRICES, SIGN_IN (the first part of each). The code that sends stock, prices and codes, that compares with the shop, and that books orders. All pages and code: searched for the owner's decisions |
| Other teams' public code | Medusa: decision register, how a shop sees a product. New CETECH storefront: sellers, catalogue, its data page, roadmap. Matlao and AccessLobby: by search. Delivery Engine: the start of its status page |
| The owner's messages | Six long ones only in their main part (every kind of product; the data platform; connected delivery; 18, 22 and 23 December), and long texts of other teams that he passed on |
| Staging | Read on 31 December by the thread that works there: versions, companies, switches, what was tried with AI, products sent. Nothing was pressed for this audit |

## Not read

- **Production.** The last full reading is of 27 December, with older versions. A new reading was asked for on 31 December.
- **Most code, line by line**, in all three repositories, and the tests. No test was run for this audit; the figures of the last release stand in its manifest.
- CETECH-ERPNext: the bodies of ADR 0016 to 0044, most README pages under `erpnext/` and `sites/`, `deploy/`, `scripts/`, `storage/`.
- cetech_pim: `docs/HOW_IT_WORKS.md`, the staff guide, the change log, `docs/history/`, `dev/`.
- cetech_commerce_bridge: STAFF_GUIDE, INTAKE, SEND_LIST, SENDING_PRODUCTS, GOOGLE_FEED, STORE_CONNECTION, the company settings pages, PICTURE_STORE, FOR_THE_PIM, DISPATCH and the test sheets; they are known from the log and the search only.
- Code of DonLoft, POII and the tool tracker; the archived old platform repository.
- Most of the project's private working papers: by list only, except those on companies, shops, staff and the live state.
- **Conversations before 15 December.** Their main decisions are known second-hand, from the handover paper of 17 December (BD-50 to BD-53) and from what the code and its pages say (BD-61, BD-62).
- The books of several companies over a whole month: nobody has done this.

## Next

1. Repair G-01, on staging first; then G-16 and G-17 before stock is ever sent to a WooCommerce shop.
2. Compare with production, now and again after its update of 1 January, and correct the pages.
3. In the full review every third day: take one item from *Sampled* or *Not read*, read it from top to bottom, and move it up here.
4. Look at the switches again and give each an owner (G-08).
5. Ask the shops' teams about receipts (G-11) and to show the seller's SKU.

## Reviews

| Day | By | Read | Changed |
|---|---|---|---|
| 31 Dec 2026 | Knowledge base thread | The first half of the above | First version of all pages in this folder |
| 31 Dec 2026, second pass | Knowledge base thread | The rest of the above: the PIM's decisions to the end, more of the Bridge, other teams' public code, a reading of staging | *How far seen* for every requirement; G-16 to G-18; BD-54 to BD-66; who sells on the new CETECH shop corrected |
