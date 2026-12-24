# Project overview

What this project is, why it exists, who it serves and where its edges are. For the state of things on a given day, read [the launch status page](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md) and [`release/manifests/`](../../release/manifests); this page does not repeat them.

Labels used here and in every page linked from [PROJECT_KNOWLEDGE_INDEX.md](../../PROJECT_KNOWLEDGE_INDEX.md) are explained in [DOCUMENTATION_MAINTENANCE.md](../knowledge/DOCUMENTATION_MAINTENANCE.md#labels).

## The problem it solves

HISTORICAL, from the project's founding notes of October and November 2026:

- What the company knew about a product lived in people's heads, in spreadsheets and in one web shop, and those places disagreed.
- ERPNext handles stock, prices and accounts well. It has no place for product knowledge: specifications by family, texts in several languages, picture roles, an approval by a second person.
- A product had no lasting identity across the counter, the web shop and other places of sale.
- Hardware is sold in pieces, packs, metres and rolls, and mistakes in units cost money.
- Good product pages depended on whoever happened to write them.

## The answer

One ERPNext site keeps stock, prices, orders and accounts. Two apps of our own stand beside it:

| Part | What a person gets from it |
|---|---|
| **CETECH PIM** (`cetech_pim`) | One page for each product: words, pictures, sizes, translations, checked by a second person, then sealed so that every shop shows the same approved facts |
| **Commerce Bridge** (`cetech_commerce_bridge`) | The link to each web shop: products, stock and prices go out; orders, customers and payments come in as drafts that a person confirms |
| **The suite** (`CETECH-ERPNext`, this repository) | The image that holds everything, the set-up of ERPNext as scripts, the releases, and the documents |

The picture of how they fit is in [ARCHITECTURE.md](../ARCHITECTURE.md) section 1. How information moves is in [DATA_FLOWS.md](../engineering/DATA_FLOWS.md).

## Vision and objectives

**Vision** (the owner's words over several months, put together): describe a product once, correctly, and sell it anywhere: at the counter, in several web shops, on a shared marketplace, in many countries and languages, without typing it again and without selling what is not there.

| Objective | How we would know it is met | State, 24 Dec 2026 |
|---|---|---|
| Staff who are not technical can add a product alone | A member of staff finishes five tasks without help | UNKNOWN. Built and walked by script; no staff member watched yet (K-01) |
| Only approved facts reach a shop | Nothing can be sent without a sealed, approved copy | VERIFIED by tests in both apps |
| No overselling between counter and web | Stock from the same ledger, changed items sent within about a minute | Built and tested; its use on a busy day is UNKNOWN (K-02) |
| Every web order becomes one correct draft, never two | Repeats and late messages do no harm | VERIFIED by tests; practice orders on staging in part |
| A second kind of shop costs days, not months | Medusa was added beside WooCommerce with the same lists and approval | VERIFIED: H-11 |
| Upgrades of ERPNext stay routine | Upstream code never changed; upgrades rehearsed on a copy | VERIFIED: 69 to 71 seconds to migrate in both rehearsals of December |

## Who uses it

| Role | Does |
|---|---|
| PIM Editor | Adds products and pictures, answers the page's questions, sends for checking |
| PIM Reviewer | Checks what someone else wrote; passes or sends back |
| PIM Manager | Sets up families, places of sale and shops; settles what the Bridge asks |
| PIM Viewer | Reads |
| Pricing Approver | Says yes or no to a price below the lowest allowed price |
| Sales, till, stock and accounts staff | Work in ERPNext as before; confirm the drafts the Bridge makes |
| Riders | A page by link, without a login, for one delivery run (off by default) |
| System Manager | Connections, keys and switches |

A person never approves their own work. That rule is in the server's code, not only on the screen.

## Scope

**In scope:** product knowledge and approval; sending products, stock and prices to WooCommerce and Medusa shops; reading their orders, customers and payments; packing and delivery steps on our side; lowest-price rules; set-up of ERPNext; the image, releases and rehearsals.

**Out of scope, and whose it is:**

| Not ours | Owner |
|---|---|
| The Medusa commerce core and its shops' checkout | The Medusa team |
| The storefronts customers see | The storefront teams |
| The Delivery Engine | Its own team; the agreed format is in [contracts/delivery-hq](../contracts/delivery-hq/README.md) |
| Changes to ERPNext or Frappe code | Upstream. We use hooks and settings only |

**Limits we accept:** one database for all companies; no change is sent to a live shop until a person switches it on; drafts for every record of money.

## The project in numbers

VERIFIED by counting on 24 December 2026 at the commits named in [the reference pages](../reference/DATA_MODEL.md):

| | PIM | Bridge |
|---|---|---|
| Version on `main` | 0.31.0 | 0.24.0 |
| Commits | 477 | 430 |
| Release tags | 37 | 40 |
| Python tests | 918 | 1,410 |
| Lines of Python, tests included | about 59,500 | about 71,400 |

The first commit was on 16 October 2026. The full story is in [PROJECT_HISTORY.md](../knowledge/PROJECT_HISTORY.md).
