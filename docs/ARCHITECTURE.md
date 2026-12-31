# CETECH ERPNext architecture (canonical)

Status: **canonical** (adopted 15 Dec 2026, ADR-0001 and ADR-0002; Frank: "plan approved"). Every repository's `AGENTS.md` points here. Where a repository disagrees with this file about a boundary, this file wins and the disagreement is a bug.

---

## 1. The picture

CETECH runs **one Frappe site** (one database) on Frappe 16 with ERPNext and the other Frappe apps, plus two custom CETECH apps. Insights is a second Frappe site on its own server with read-only access. Outside are the WooCommerce shops, the Medusa commerce core (a second store kind, ADR-0009; built elsewhere) and the services the shops use.

```mermaid
flowchart LR
  subgraph SUITE["CETECH ERPNext site (Frappe 16, one database)"]
    ERP["ERPNext, HRMS, CRM, Helpdesk, Learning, Raven, Payments, Telephony<br/>(upstream, pinned by commit, configured by scripts)"]
    PIM["CETECH-ERPNext-Pim app<br/>product knowledge, approval, CT codes"]
    BR["CETECH ERPNext Commerce Bridge app<br/>everything about one kind of store"]
    PIM -->|"creates Item (identity only, D14)"| ERP
    BR -->|"reads stock, prices; makes draft Sales Orders, Customers, Delivery Notes"| ERP
    BR -->|"reads approved snapshots; calls the PIM's public functions"| PIM
  end
  INS["Insights site (own server, own database)"] -. "read only" .-> SUITE
  SHOP["WooCommerce shop<br/>staging shop / live shop"]
  ENG["Delivery Engine plugin"]
  MED["Medusa commerce core<br/>(built elsewhere; ADR-0009)"]
  BR <-->|"REST over HTTPS, one key per store"| SHOP
  BR <-. "planned: stock, draft Sales Orders" .-> MED
  BR -. "planned" .-> ENG
```

Three facts drive the rest:

1. **The two CETECH apps are Frappe apps in the same process, not services.** They talk by Python calls, hooks and shared tables. A "contract" between them is a stable set of functions and hooks plus a versioned payload, not HTTP.
2. **ERPNext and the other upstream apps carry no CETECH code.** They are pinned by version and commit and configured by scripts in CETECH-ERPNext. Behaviour changes live in the CETECH apps as hooks (§7).
3. **One repository builds and deploys everything** (CETECH-ERPNext). The apps release code; the suite repository decides which versions run where.

## 2. Repositories

| Repository | Kind | Owns | Must not contain |
|---|---|---|---|
| `WB-DevWorld/CETECH-ERPNext` | Suite, infrastructure, architecture | This file, ADRs, the connection register, contract index, plans. The pinned Frappe 16 base and the suite image with both apps. The release manifests. Dokploy Compose for the four servers (application, workers, database, insights) and for staging. Server scripts: rehearse, upgrade, checks, backup, rebuild. ERPNext configuration as code (set-up scripts, fixtures, go-live set-up). The laptop development stack. | Application code of the CETECH apps. Site data, backups, keys, passwords. |
| `WB-DevWorld/CETECH-ERPNext-Pim` (today `cetech_pim`) | Frappe app `cetech_pim` | Families, attributes, products, items (SKUs), offers, listings, media, text and translations, review and approval, CT codes, the sealed publication snapshot and its contract, AI write-ups, Item creation (identity only), PIM roles, lowest prices (its own module, D34), product decisions (D1 and up). | Anything that names a store. Prices, stock, orders, customers. Images, Dockerfiles, server scripts. |
| `WB-DevWorld/CETECH_ERPNext_Commerce_Bridge` (today `cetech_commerce_bridge`) | Frappe app `cetech_commerce_bridge` | Everything about one kind of store: connections and keys, store ids, take-in, send and incoming lists, store plans, stock, prices, orders, customers, delivery, Google feed, markets, comparisons. One folder per store kind. The shop-side helper plugins. | Rules true of every store (they belong in the PIM's contract). Writes to PIM tables except through the PIM's public functions. Images, Dockerfiles, server scripts. |

The Frappe app names (`cetech_pim`, `cetech_commerce_bridge`) stay as they are. Renaming a Frappe app changes module paths and installed-app records on every site; the repository name can change without it.

Future apps (`cetech_dispatch`, `cetech_cx`, from the 4 Dec integration plan) would each be a fourth app repository with the same template. Until Frank asks for one, nothing is created.

## 3. Dependency rules

```mermaid
flowchart TB
  ERP["ERPNext (upstream, pinned)"]
  PIM["cetech_pim"]
  BR["cetech_commerce_bridge"]
  SUITE["CETECH-ERPNext (builds, deploys, configures, documents)"]
  PIM --> ERP
  BR --> PIM
  BR --> ERP
  SUITE -. "packages by tag, never imports" .-> PIM
  SUITE -. "packages by tag, never imports" .-> BR
  SUITE -. "configures" .-> ERP
```

1. Arrows point one way. The PIM never imports the Bridge and names no store (`cetech_commerce_bridge/tests/test_bridge_app.py` holds this; keep it).
2. The Bridge uses the PIM **only** through `cetech_pim/api.py` (ADR-0005); its tests may also use the PIM's test base and factories. `cetech_commerce_bridge/tests/test_pim_public_surface.py` fails on any other import (none today). The Bridge still reads a few PIM records by name (for example `woocommerce/plan.py`) and writes none.
3. The apps never contain build or deploy files. CETECH-ERPNext knows the apps only by tag.
4. Upstream apps are never patched. Changes go through hooks in a CETECH app and are listed in §7.

## 4. Systems of record

One writer for each kind of information; everyone else copies. Sources: the 11 Dec launch plan §5, the 4 Dec integration plan §8, decisions D1, D14, D21, D24.

| Information | Owner (writes) | Copies | How | When they disagree |
|---|---|---|---|---|
| Product text, specifications, translations, categories | PIM | Shop | Approved snapshot, Bridge send list | PIM wins on the next send; the daily comparison lists the difference |
| Pictures, documents, videos | PIM | Shop | Links the shop fetches | As above |
| PIM code (`PIM-`, older ones `CT-`), Item identity (code, name, group, unit, brand) | PIM | ERPNext Item | `cetech_pim/services/items.py` | PIM wins; codes never reused |
| Company SKU: which company sells the item (D73) | PIM, `PIM Company SKU` | The shop's SKU and the order line. **Not so yet**: shops get the version's code ([G-01](business/WANTED_AND_REAL.md#the-gaps-most-urgent-first)) | `cetech_pim.api` | The PIM wins; one for each company and item, for good |
| Item master beyond identity | ERPNext | PIM reads code and name | Same database | ERPNext wins |
| Prices, price lists, tiers, wholesale groups | ERPNext | Shop | Bridge, hourly, off by default | ERPNext wins |
| Stock | ERPNext | Shop | Bridge: changed items within about two minutes, all figures hourly; off by default | ERPNext wins; the shop never writes stock |
| Order as placed | Shop | ERPNext draft Sales Order | Bridge reads, then webhooks | Source id kept; never a second order |
| Payment outcome | Payment method at the shop | ERPNext draft Payment Entry, submitted by a person | With the order, off by default per connection | ADR-0010 (Frank, 17 Dec; replaces "no Payment Entry" of 20 Nov) |
| Web customers | Shop | ERPNext Customer, Contact, Address | Bridge, duplicate check | Match by email or phone |
| Fulfilment and dispatch | ERPNext | Shop, Delivery Engine | Bridge document events | ERPNext wins |
| Which shop record is which PIM record | PIM table `PIM External Entity Mapping`, written only by `record_external_identity` | Bridge | Bridge calls the PIM | One reference per record per store; a clash stops for a person |
| Integration state (lists, attempts, differences) | Bridge | Staff screens | — | — |
| Who sells to the customer, and which business owns what | ERPNext: Consolidated Businesses (the shop) sells at the till and online (online, a product may have several sellers once that is switched on, ADR-0014); seven businesses and CETECH Ghana are companies that supply it (CETECH Ghana also keeps its own till); two are cost centres of it | Bridge (orders go to the shop), PIM (owning business per item) | ADR-0011 | ADR-0011 wins |
| Which versions run where | CETECH-ERPNext release manifest | Dokploy | Frank's Deploy | The manifest wins |

## 5. Integration principles

- REST between systems (API rules of 14 Dec). Events out as signed webhooks; missed events caught by a "changed since" read. No GraphQL.
- Inside the site, apps call each other in Python, never over HTTP.
- Every outgoing change goes through the Bridge's send list: lasting record, every attempt logged, retries at 1, 5, 15, 60 and 240 minutes, then a person. Every incoming message is kept, checked, de-duplicated, then handled.
- Nothing is sent to a live store unless its External Instance is Live and its connection allows sending with a read-write key. Keys are typed by Frank only.
- `docs/CONNECTIONS.md` in CETECH-ERPNext has one row per connection (owner, direction, trigger, retries, alert, personal data). A connection is not switched on before its row exists.

## 6. Contracts between the two apps

| Contract | Owner | Defined in | Consumers |
|---|---|---|---|
| Publication snapshot payload, version 1.5 (from cetech_pim PR 50) | PIM | `cetech_pim/publication/__init__.py` (`CONTRACT_VERSION`), `contract.py`, `canonical.py` | Bridge |
| Hook `pim_publication_adapters` | PIM declares, Bridge fills | `cetech_pim/publication/adapter.py` | Bridge |
| Hook `pim_store_systems` | PIM declares, Bridge fills | D28 | Bridge |
| PIM public functions (proposed) | PIM | `cetech_pim/api.py`, `cetech_pim/testing.py` | Bridge |
| Store-facing contracts (WooCommerce, B2BKing, WoodMart, engine, Medusa) | Bridge | `cetech_commerce_bridge/docs/` | — |

Rules: a function, hook or payload field the Bridge uses is public; changing it needs a changelog line, and if it breaks something, an ADR and the procedure in §9. After a breaking change the PIM keeps reading the old snapshot version for one release. The Bridge has a test that fails if it imports anything outside the public surface.

## 7. Changes to ERPNext behaviour

The main ones, with the reason to know them. The full list, made from the code, is [reference/HOOKS_AND_JOBS.md](reference/HOOKS_AND_JOBS.md).

| Change | App | Where |
|---|---|---|
| Item made by the PIM (identity only, off by default) | PIM | `services/items.py` (D14) |
| Item and File permission hooks (deny only) | PIM | `hooks.py` |
| Three stock and cost routes and two delete routes overridden | PIM | `hooks.py` `override_whitelisted_methods` |
| Sign-in lands on the PIM | PIM | `hooks.py` `on_login`, `doc_events.User` |
| Staff sign-in with AccessLobby: a button on the sign-in page, a check of each request of a session opened that way (off by default) | Bridge | `signin/`, `hooks.py` `before_request`, `on_logout`, `page_renderer`, `update_website_context` ([ADR-0015](adr/0015-staff-sign-in-with-accesslobby.md)) |
| Delivery Note submit, cancel and delete tell the store | Bridge | `doc_events."Delivery Note"` |
| Draft Sales Order, Customer, Contact, Address, Delivery Note created | Bridge | `woocommerce/orders.py`, `delivery.py` |
| Desk Sales Invoice refused for a cashier-only user (till sales untouched) | Bridge | `tills.py`, `doc_events."Sales Invoice".validate` |
| A price below the floor refused or sent for approval; purchases feed the cost used for it (off by default) | PIM | `itemproduct_pricing/` (D34) |
| An Item needs a cost centre (off by default) | PIM | `services/item_cost_centre.py` (D35) |
| Orders and invoices carry storefront, platform and store order number | Bridge | `order_tags.py` |
| Stock changes, orders and till sales are noted for the shops | Bridge | `woocommerce/stock.py` |
| Sales between our own companies are not rounded | Bridge | `internal_rounding.py` |
| Supply orders, payments and a delivery plan follow a submitted Sales Order (each off by default) | Bridge | `supply_orders.py`, `payments.py`, `dispatch/` (ADR-0010, 0011, 0013) |
| Accounts, price lists, groups, go-live set-up | CETECH-ERPNext | `erpnext/` (moved from the two apps) |

A new row is a cross-repository change (§9).

## 8. Build, release, deploy

```mermaid
flowchart LR
  BASE["CETECH-ERPNext: base image<br/>Frappe 16 + upstream apps pinned by commit"] --> IMG["suite image<br/>+ cetech_pim tag + bridge tag"]
  IMG --> MAN["release manifest<br/>base digest, app tags, image digest"]
  MAN --> STG["staging (own Dokploy project, on the staging server)<br/>rehearse, checks"]
  STG --> PROD["production (Dokploy prodserver, four OVH servers)<br/>Frank presses Deploy"]
  PROD --> UP["upgrade script + checks, run from the app server"]
```

- The apps tag releases. They build no image.
- CETECH-ERPNext builds the suite image from a manifest that names the base digest and both app tags, and runs both app suites on that image. This ends today's lockstep, where every PIM release forces a Bridge release only to move `dev/image/BASE_IMAGE`.
- The same image digest runs on the application and worker servers (CETECH-ERPNext's existing rule). Insights has its own image.
- Environments: laptop stack (development); **staging**, its own Dokploy project on the staging server, four Compose services mirroring the four production servers; **production**, Dokploy at the production Dokploy deploying to `frappe-stg-app`, `frappe-stg-worker`, `frappe-stg-db`, `frappe-stg-insights`. A manifest goes to production only after it ran clean on staging with a copy of production's data. Frank presses Deploy.
- No automatic migrations in production (CETECH-ERPNext's existing rule). The upgrade script runs after Deploy, from the application server only.

## 9. Changes that touch more than one repository

1. An issue in CETECH-ERPNext titled `[change] ...`: which repositories, which rows of §4, §6 or §7, breaking or not.
2. The owner of the contract merges first, keeping the old version readable.
3. The other app follows in its own pull request, linking the issue.
4. CETECH-ERPNext builds a candidate manifest and runs both suites and the site checks.
5. Release order: owner app, other app, manifest, staging, production. Going back: the previous manifest plus the backup taken before the upgrade.
6. An ADR if an owner, a boundary or a dependency direction moved.

## 10. Agents

| Agent | Writes in | Reads |
|---|---|---|
| Suite agent | CETECH-ERPNext (images, Compose, scripts, ERPNext configuration, docs) | All three |
| PIM agent | CETECH-ERPNext-Pim | All three |
| Bridge agent | CETECH_ERPNext_Commerce_Bridge | All three |

Every agent, on any tool or model:
1. Reads its repository's `AGENTS.md`, then this file.
2. Changes only its own repository. Anything another repository needs is an issue (§9).
3. Never changes a public function, hook, payload field or a row of §4 or §7 without that issue.
4. Works on a branch `<agent>/<topic>`, one pull request per slice, tests green before asking to merge.
5. Nothing reaches production or a live shop without Frank's word. `main` and staging: section 12.
6. Records decisions as ADRs in CETECH-ERPNext, not in progress logs.

Enforcement on GitHub Free is described in ADR-0007.

## 11. Decisions

ADRs: `CETECH-ERPNext/docs/adr/`. Records 0016 to 0044 are proposals; until one is accepted, this page wins ([list and marks](adr/README.md), [target and way there](plans/TARGET_ARCHITECTURE.md)). Product decisions (D1 and up) stay in the PIM repository (`docs/DECISIONS.md`) because they are product rules.

## 12. Continuous development, integration, testing, delivery and deployment

Frank, 15 Dec: "Get it to be able to work, implement and merge on its own as much as possible. Only important things for me to decide or approve." The aim is that whatever is on `main` works and can be used even if the project pauses.

### 12.1 The loop

```mermaid
flowchart LR
  BR["branch claude/* or agent/*"] --> PR["pull request"]
  PR --> CI["CI: lint, app tests, JS tests<br/>(+ both suites on the candidate image in CETECH-ERPNext)"]
  CI -->|green, no gated path| AM["merged automatically"]
  CI -->|green, gated path| FR["waits for Frank"]
  AM --> TAG["app: version tag when the changelog has a release"]
  TAG --> MAN["CETECH-ERPNext: candidate manifest, suite image, integration tests"]
  MAN --> STG["staging deployed and checked automatically"]
  STG --> PROD["production: Frank presses Deploy"]
```

| Principle | How it is met |
|---|---|
| Continuous development | Small slices on short branches; every slice has its tests, changelog line and guide line (rule 11 of the PIM). |
| Continuous integration | Every pull request and every push to `main` runs CI in its repository. `main` is never red for long: a red `main` is the first job of whoever broke it. |
| Continuous testing | App suites (Python, JS, lint, wording list) in each app; both suites together on the real candidate image in CETECH-ERPNext; read-only site checks after every staging deploy. |
| Continuous delivery | A release pull request that bumps an app's `__version__` and changelog is tagged by the app's `release-tag.yml` once CI passes on `main` (Frank, 21 Dec 2026). The tag goes into the candidate manifest, and the Suite image is built. Every green manifest is deployable. |
| Continuous deployment | Staging is deployed from each green manifest automatically, then rehearsal checks run. Production is deployed from a manifest that passed staging, on Frank's Deploy. |

### 12.2 Merging without Frank

GitHub Free cannot protect branches on private repositories, so merging is done by a workflow (`auto-merge.yml` in each repository) that merges a pull request only when:
1. it comes from a branch of the same repository named `claude/*`, `pim/*`, `bridge/*` or `suite/*`,
2. every check on its last commit passed,
3. it is not a draft and has no `needs-frank` label,
4. it changes no gated path (12.3).

Otherwise it waits and the agent tells Frank in one line.

`release/manifests/candidate.json` is an exception to the `release/` gate (Frank, 21 Dec 2026): it only ever reaches staging, so its pull requests merge when green, and the workflow then starts the Suite image build and, when the image changed, the Staging deploy. `release/manifests/production.json` records what production runs and stays gated.

### 12.3 What still needs Frank (gated)

| Gate | Why |
|---|---|
| Production deploy, and anything run on the production servers | Real customers and money |
| Frappe, ERPNext or other suite app upgrade on production (today 16.54 to 16.60, with the two CETECH apps installed) | Rehearsed on staging with a copy of production's data first |
| Switching on anything that writes to a shop, sends email or messages, or takes payments | Reaches customers |
| Keys, passwords, tokens, Dokploy and GitHub settings, repository visibility, renames, archiving | Security and access |
| Business rules and product decisions (the D table), prices, deleting real data | Owner decisions |
| Changes to `tests/test_safety_boundary.py`, permission hooks, `deploy/production/`, `release/manifests/production.json` | They hold the rules above |

Everything else (code, tests, docs, staging, app releases, image builds) proceeds on its own and is reported afterwards in plain English: done, next, left.

### 12.4 What Frank sets once

- A Dokploy API token for the **staging** project, stored as a secret in CETECH-ERPNext, so staging can be deployed by the workflow.
- Read keys so CETECH-ERPNext's workflows can read both app repositories (deploy keys, like `PIM_READ_KEY` today).
- GitHub Actions minutes: CETECH-ERPNext is public (ADR-0008), so its builds, image work and integration runs use free public minutes. The two app repositories are public too since December 2026 (the owner's choice, confirmed 22 Dec), so their CI is free as well; keep it to their own suites, because the queue is shared. If that runs out: a self-hosted runner on the staging server (free) or a paid budget.
