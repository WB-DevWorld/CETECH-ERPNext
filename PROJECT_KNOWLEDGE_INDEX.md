# Project knowledge index

The way in to everything this project knows. Every decision, discovery, procedure and lesson can be reached from here. A document that is not on this page fails the check on the pull request that adds it.

**Kept by:** everyone, with each change ([the rules](docs/knowledge/DOCUMENTATION_MAINTENANCE.md)). **Last full review:** 31 December 2026.

## Start here

| You are | Read |
|---|---|
| **Anyone, before significant work or an answer** | [The business, and how to answer a question about it](docs/business/README.md). A session of Claude comes there from [CLAUDE.md](CLAUDE.md) |
| New, or taking over | [Handover](docs/knowledge/HANDOVER.md), then [Project overview](docs/overview/PROJECT_OVERVIEW.md) |
| About to write code | [AGENTS.md](AGENTS.md), [Development guide](docs/engineering/DEVELOPMENT_GUIDE.md) |
| An AI agent | [AGENTS.md](AGENTS.md), [Guide for AI agents](docs/knowledge/AI_AGENT_GUIDE.md) |
| Running the site, or something is wrong | [Operations guide](docs/operations/OPERATIONS_GUIDE.md) |
| Building something similar | [Reusable patterns](docs/knowledge/REUSABLE_PATTERNS.md), [What we would do differently](docs/knowledge/WHAT_WE_WOULD_DO_DIFFERENTLY.md) |
| Asking "where do we stand today?" | [Project status](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/project-thread-fnelpr/docs/status/PROJECT_STATUS.md) for the whole project (its [copy on main](docs/status/PROJECT_STATUS.md) can be older); [Launch status](https://github.com/WB-DevWorld/CETECH-ERPNext/blob/claude/launch-status/docs/status/LAUNCH_STATUS.md) (its [copy on main](docs/status/LAUNCH_STATUS.md) can be older) |

## The project

| Document | Answers |
|---|---|
| [README](README.md) | What this repository holds |
| [Project overview](docs/overview/PROJECT_OVERVIEW.md) | Vision, objectives, users, scope |
| [Glossary](docs/overview/GLOSSARY.md) | What a word means here |
| [Project history](docs/knowledge/PROJECT_HISTORY.md) | What was done, when, why, and what came of it (H numbers) |
| [Setting up ERPNext](docs/plans/ERPNEXT_SETUP.md) | The plan of 16 December for the whole business |

## The business

| Document | Answers |
|---|---|
| [Start here](docs/business/README.md) | The three records, which one wins, five questions before you answer |
| [Companies and storefronts](docs/business/COMPANIES_AND_STOREFRONTS.md) | Who sells, who supplies, through which shop; the four codes of a product |
| [Decision register](docs/business/DECISION_REGISTER.md) | Every decision of the owner, with reason and state (BD numbers); what is open |
| [The nine workflows](docs/business/WORKFLOWS.md) | From a request to after the sale: who, for which company, by what rule, who is next |
| [Wanted and real](docs/business/WANTED_AND_REAL.md) | What was asked for beside what exists; the gaps by urgency (G numbers) |
| [Tax](docs/business/TAX.md) | Ghana's tax rules that touch these systems, sales to other countries, and how ERPNext handles each; what waits for the accountant |
| [Audit status](docs/business/PROJECT_AUDIT_STATUS.md) | What was looked at, against which version, and what was not |

## Architecture and design

| Document | Answers |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Repositories, boundaries, who owns each fact, what waits for the owner. **The page that wins** |
| [How information moves](docs/engineering/DATA_FLOWS.md) | Product, stock, order, failure and release, as diagrams |
| [Technology and dependencies](docs/engineering/TECH_STACK.md) | What it is built with, pinned where, updated how |
| [Contracts](docs/contracts/README.md) | What one part may expect of another; [Delivery HQ](docs/contracts/delivery-hq/README.md) and [its examples](docs/contracts/delivery-hq/examples/README.md); [every item on a shop's product page](docs/contracts/PRODUCT_PAGE_DATA.md) and where it comes from; [which details each kind of product needs](docs/contracts/PRODUCT_KINDS.md) |
| [Connections](docs/CONNECTIONS.md) | Everything outside the site we talk to |
| [Technical decisions, looked at again](docs/knowledge/TECHNICAL_DECISIONS.md) | Why, what else, what it cost, would we again |

**Made from the code, never by hand:** [record types](docs/reference/DATA_MODEL.md) (the database), [public functions and routes](docs/reference/INTERFACES.md) (the API), [hooks and jobs](docs/reference/HOOKS_AND_JOBS.md), [switches](docs/reference/SWITCHES.md).

**Architecture decisions:**
[0001 three repositories](docs/adr/0001-three-repositories.md) ·
[0002 one place for the architecture](docs/adr/0002-canonical-architecture-in-cetech-erpnext.md) ·
[0003 two app repositories](docs/adr/0003-keep-two-app-repositories-no-monorepo.md) ·
[0004 suite image and manifest](docs/adr/0004-suite-image-and-release-manifest.md) ·
[0005 the PIM's public surface](docs/adr/0005-pim-public-surface.md) ·
[0006 AGENTS.md](docs/adr/0006-agents-md.md) ·
[0007 ownership on GitHub](docs/adr/0007-ownership-on-github-free.md) ·
[0008 public and safe](docs/adr/0008-public-and-safe.md) ·
[0009 Medusa](docs/adr/0009-medusa-as-a-bridge-store-kind.md) ·
[0010 payment records](docs/adr/0010-payment-records-for-paid-online-orders.md) ·
[0011 the shop company sells](docs/adr/0011-shop-company-sells.md) ·
[0012 Delivery HQ](docs/adr/0012-delivery-hq-connected-mode.md) ·
[0013 dispatch in the Bridge](docs/adr/0013-dispatch-in-the-bridge.md) ·
[0014 several sellers](docs/adr/0014-several-sellers-of-one-product.md) ·
[0015 staff sign-in with AccessLobby](docs/adr/0015-staff-sign-in-with-accesslobby.md).
**Proposed on 24 December 2026, not approved yet:** [the list with their marks](docs/adr/README.md) ([0016](docs/adr/0016-what-must-be-right-from-the-first-day.md), [0017](docs/adr/0017-one-writer-for-each-fact.md), [0018](docs/adr/0018-the-levels-of-a-product.md), [0019](docs/adr/0019-lasting-ids-and-joins-that-can-be-undone.md), [0020](docs/adr/0020-a-value-is-a-claim-with-a-source.md), [0021](docs/adr/0021-nobody-looked-is-a-value.md), [0022](docs/adr/0022-outside-codes-are-labels-and-a-kind-is-a-form.md), [0023](docs/adr/0023-ready-for-what-where-and-who-decides.md), [0024](docs/adr/0024-ai-values-and-human-checks.md), [0025](docs/adr/0025-who-sells-and-who-buys.md), [0026](docs/adr/0026-the-offer-and-how-it-enters-an-engine.md), [0027](docs/adr/0027-who-may-promise-the-last-piece.md), [0028](docs/adr/0028-what-an-online-shop-engine-owns.md), [0029](docs/adr/0029-finding-browsing-and-price.md), [0030](docs/adr/0030-keeping-channels-in-step.md), [0031](docs/adr/0031-what-a-channel-can-hold.md), [0032](docs/adr/0032-delivery-answers-are-worked-out.md), [0033](docs/adr/0033-dangerous-goods-are-a-record-of-the-pack.md), [0034](docs/adr/0034-customs-codes-are-decisions.md), [0035](docs/adr/0035-product-files-proof-and-public-addresses.md), [0036](docs/adr/0036-contributed-content-and-rights.md), [0037](docs/adr/0037-keeping-businesses-apart.md), [0038](docs/adr/0038-acting-for-a-business.md), [0039](docs/adr/0039-a-restore-is-an-event.md), [0040](docs/adr/0040-countries-markets-and-law.md), [0041](docs/adr/0041-search-engines-and-ai-buyers.md), [0042](docs/adr/0042-goods-of-strangers.md), [0043](docs/adr/0043-a-product-shown-in-a-post.md), [0044](docs/adr/0044-a-batch-can-be-called-back.md)), and [the target architecture and the way there](docs/plans/TARGET_ARCHITECTURE.md).

**Accepted on 31 December 2026, not built yet:** [0045](docs/adr/0045-places-words-first-and-one-optional-id.md), places: the customer's words first, and one optional place ID beside them.
**Proposed on 1 January 2027, not approved:** [0046](docs/adr/0046-the-tax-decision-of-a-sale.md), which tax a sale gets is decided by its route.
Product decisions (D numbers) are in the PIM's [DECISIONS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md).

## Development

| Document | Answers |
|---|---|
| [Development guide](docs/engineering/DEVELOPMENT_GUIDE.md) | Set-up, coding standards, tests, CI and CD, release, troubleshooting |
| [What ERPNext, Frappe and WooCommerce really do](docs/engineering/ERPNEXT_AND_SHOP_FACTS.md) | Before you write code or steps that lean on one of them: facts found by trying |
| [Contributing](CONTRIBUTING.md) | The five steps; [what a pull request says](.github/pull_request_template.md) |
| [Base image](base/full/README.md) | How Frappe and the other apps are pinned and built |
| [ERPNext set-up scripts](erpnext/README.md) | [Bridge](erpnext/bridge/README.md), [buying](erpnext/buying/README.md), [companies](erpnext/companies/README.md), [consolidated businesses](erpnext/consolidated/README.md), [PIM](erpnext/pim/README.md), [receipts](erpnext/receipts/README.md), [staff's first page](erpnext/staff/README.md), [tax](erpnext/tax/README.md) |

## Operations and security

| Document | Answers |
|---|---|
| [Operations guide](docs/operations/OPERATIONS_GUIDE.md) | Watching, faults, incidents, updates |
| [Backup and recovery](docs/operations/BACKUP_AND_RECOVERY.md) | What is copied, how it comes back, what is proven |
| [Restore test](docs/runbooks/RESTORE_TEST.md) | Bringing a copy back each quarter: how, who, and what came of it |
| [If the key holder is away](docs/runbooks/SECOND_KEY_HOLDER.md) | What a second person needs, the envelope and the mandate. No values |
| [Monthly update](docs/runbooks/MONTHLY_UPDATE.md) | Frappe, ERPNext and the other apps, month by month |
| [Security](SECURITY.md) | Reporting, and how the project protects itself |
| [Secrets](docs/SECRETS.md) | Where keys live, Redis and database access |
| [Staging](deploy/staging/README.md), [production](deploy/production/README.md) | The Compose files and how they are deployed |
| [Site scripts](sites/README.md), [rebuild](sites/rebuild/README.md) | Rehearse, upgrade, check |
| [Storage report](storage/README.md) | What uses storage on a server, what may go, and what never goes |
| [Production update for the launch](docs/runbooks/PRODUCTION_UPDATE_2026-12.md) | The update of December 2026, step by step |
| [Opening day: rules for the people at the shop](docs/runbooks/OPENING_DAY_2026-12-28.md) | Till, web orders and products from the first day of selling: seventeen short rules, each with its reason, and which ones an older version needs |
| [What we keep from cetech-platform](docs/runbooks/FROM_CETECH_PLATFORM.md) | Rules for releases, restores and live upgrades |

## Quality, plans and what is not right yet

| Document | Answers |
|---|---|
| [Known issues and debt](docs/knowledge/KNOWN_ISSUES_AND_TECHNICAL_DEBT.md) | K numbers |
| [Recommendations](docs/knowledge/RECOMMENDATIONS.md) | What to do next, in order (R numbers): roadmap and backlog |
| [Risks](docs/knowledge/RISKS.md) | What could go wrong and what lowers it |
| [Load test](sites/load_test/README.md) | Twenty staff at once on 10,000 products: how, and the figures |
| [A test site made ready for staff](sites/staff_test/README.md) | Everything that is built switched on from a private list, after the site was checked for ways out to a real shop, mail or money, with a way back |
| [Page check](sites/page_check/README.md) | The staff pages in a real browser, on every suite image |
| [Journeys](sites/journeys/README.md) | Whole orders, a day at the till, buying, one product from a customer's request to the hand-over, an order the customer collects and more, with a real Medusa, into the books |
| [WooCommerce journeys](sites/woo_journeys/README.md) | A product from the PIM to a real WooCommerce shop, a guest's order back into the books, payment references, cancel, refund, a changed order, the same order twice, a shop that is down |
| [A second copy of a shop's orders](sites/shop_orders_copy/README.md) | Orders, refunds, customers and coupons of a WooCommerce shop read with a Read key into private files, with counts and sums to check; for before a shop's orders are removed |
| [Checking a copy of a live shop from outside](sites/shop_copy_check/README.md) | A read-only program for a fresh copy of a live WooCommerce shop: is it the copy that answers, can it take real money, whom does it tell, does it show the live shop's products and prices, what runs on it; and what it cannot see |
| [Would each product's order find its Item](sites/shop_products_check/README.md) | A read-only count, before a WooCommerce shop's first real order is read: which products a visitor can buy have no Item in ERPNext, or one that is switched off or a template |
| [Products that say in stock and cannot be bought](sites/shop_zero_counts/README.md) | Finds a WooCommerce shop's products that stand as in stock with a count of 0, and puts them right with a way back |
| [Taking a shop's unpublished products out of it](sites/shop_remove_unpublished/README.md) | Drafts and pending products moved to a WooCommerce shop's trash by a list, never one that was published, changed, ordered or newly sent since; what it keeps first and how it all comes back |
| [Missing options, colour squares and pages that are there twice](sites/shop_options/README.md) | Why a WooCommerce product stops at 99 options and how the missing ones are made, one page for goods that had two with the old address leading to it, squares for paint colours; each with a way back |
| [Putting a shop's products on sale batch by batch](sites/shop_weekly_batches/README.md) | A WooCommerce shop opens with a first group of products and the next follows every week: one count for each size and colour, nothing opened twice, the rest out of stock until its turn, a register and a way back |
| [Mobile Money by hand, without another plugin](sites/shop_manual_mobile_money/README.md) | The way out for a WooCommerce shop that has no way to pay on its first day: WooCommerce's own manual method with a number and a name, and its way back |
| [Sample products for staff who test](sites/sample_products/README.md) | Before staff test on staging: one full product for each family, in ERPNext, the PIM and the WooCommerce shop; the order of the steps and the way back |
| [Walking a shop as a customer without an account](sites/shop_guest_walk/README.md) | After each step on a WooCommerce shop: list, product, basket and checkout for one town in a real browser, with pictures; never places an order |
| [Changing the words of a shop's page, with a way back](sites/shop_page_text/README.md) | A page customers rely on before paying (returns, delivery, payment) changed by a plan that was read beforehand, without WordPress cutting the theme's blocks |
| [One test payment with nobody at a browser](sites/paystack_try/README.md) | Shows on a test copy of a WooCommerce shop with Paystack's plugin whether an order is marked paid from Paystack's message alone |
| [Do Paystack's own messages reach the shop](sites/shop_card_messages/README.md) | Before a WooCommerce shop's first card payment: Paystack's signed ping in live mode, without an order or a card, and whether the plugin believed it |
| [Filling a shop's page store](sites/shop_warm/README.md) | Asks a shop's pages one at a time before customers come, after its page store was emptied |
| [Prices from one plain sheet, and the samples for staff](erpnext/prices/README.md) | One line is one price: product, who buys, from how many, the price of one; how it becomes Item Prices and Pricing Rules, five samples each for CETECH Ghana and FLAIROC, and what a WooCommerce shop shows |
| [Walks](sites/journeys/walk/README.md) | What a member of staff meets on the way, in a real browser: found by words, presses counted, a picture after each; the owner's tests A to G, and the same tasks counted on two versions |
| [Launch readiness](docs/status/LAUNCH_READINESS.md) | What of our part is proven, how, and what is open |
| [The product cycle](docs/status/PRODUCT_CYCLE.md) | One product from a customer's request to the hand-over: what does each step, its switch, how far it is proven, and what waits on whom |
| [Staff test](docs/runbooks/STAFF_TEST.md) | Five people, twenty real products: what to say, watch and count |
| [Walking the product cycle on staging](docs/runbooks/CYCLE_WALK_ON_STAGING.md) | One test product from nothing to a collected order, with a shop's team: every value, and what to see after each step |
| [Walking the WooCommerce shop on staging](docs/runbooks/WOOCOMMERCE_SHOP_ON_STAGING.md) | An order from the staging shop into ERPNext, and a product from the PIM to the shop with price and stock: every value, and what to see after each step |
| [The live shop's orders into ERPNext: reading only](docs/runbooks/LIVE_SHOP_ORDER_READING.md) | The connection with everything off, the owner's key, order reading, the daily check for staff, and what a restart of the shop changes |
| [Checking a fresh copy of the live shop on staging](docs/runbooks/SHOP_COPY_ON_STAGING.md) | The owner's request for a copy of the live shop on staging, point by point: who checks each, how, and what is right. Recommended, not yet done |
| [The staff path on staging](docs/runbooks/STAFF_PATH_ON_STAGING.md) | The owner's proof of guided progression: the baseline to record before and after a deploy, the hand-off from Step 2 into Step 3, tests A to G in short, what to write down, and the unaided staff trial. Recommended, not yet walked |
| [Batches and expiry dates](docs/plans/BATCHES_AND_EXPIRY.md) | Which goods get a batch, why, and what is still to decide |
| [Standards](docs/quality/STANDARDS.md) | How we stand against ISO, OWASP, WCAG and others |
| [Speed](docs/quality/SPEED.md) | How fast a shop and an app should be, how to measure it, and what went well and badly with us |
| [Moving the repositories](docs/MIGRATION.md) | What was moved in December, and what is left |

## What we learned

| Document | Answers |
|---|---|
| [Lessons learned](docs/knowledge/LESSONS_LEARNED.md) | L numbers; the big ones in full |
| [What the other teams teach us](docs/knowledge/FROM_OTHER_TEAMS.md) | Where all nine teams write their lessons, and what we took. New lessons between teams: [the shared page](https://github.com/WB-DevWorld/POII/issues/446) |
| [What we would do differently](docs/knowledge/WHAT_WE_WOULD_DO_DIFFERENTLY.md) | W numbers |
| [Retrospective](docs/knowledge/PROJECT_RETROSPECTIVE.md) | Our honest review, area by area |
| [Reusable patterns](docs/knowledge/REUSABLE_PATTERNS.md) | What to take along |
| [Handover](docs/knowledge/HANDOVER.md) | For other teams |
| [How this is kept](docs/knowledge/README.md) | What was reviewed and what was not; the table of reviews |
| [Documentation maintenance](docs/knowledge/DOCUMENTATION_MAINTENANCE.md) | The rules and labels |

## The two apps

| | PIM | Commerce Bridge |
|---|---|---|
| What it is | [README](https://github.com/WB-DevWorld/cetech_pim/blob/main/README.md) | [README](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/README.md) |
| Rules | [AGENTS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/AGENTS.md) | [AGENTS.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/AGENTS.md) |
| Releases | [CHANGELOG](https://github.com/WB-DevWorld/cetech_pim/blob/main/CHANGELOG.md) | [CHANGELOG](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/CHANGELOG.md) |
| For staff | [Staff guide](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/PILOT_STAFF_GUIDE.md), [wording rules](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/WORDING.md) | [Staff guide](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/STAFF_GUIDE.md) |
| Quality | [Standard](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/STANDARD.md), [gate](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/QUALITY-GATE.md), [audit](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/EXPERIENCE-AUDIT.md) | [Audit](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/quality/EXPERIENCE-AUDIT.md) |
| Open work | [Issues](https://github.com/WB-DevWorld/cetech_pim/issues) | [Job list](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/JOBS.md), [issues](https://github.com/WB-DevWorld/cetech_commerce_bridge/issues) |
| One page for each subject | [Decisions](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) | [The docs folder](https://github.com/WB-DevWorld/cetech_commerce_bridge/tree/main/docs): sending, stock, prices, orders, Medusa, pictures, delivery, markets, watching, [engineering notes](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/ENGINEERING_NOTES.md) |

What we shared with the storefront team is in their repository, under [`docs/from-erpnext-team`](https://github.com/WB-DevWorld/Complicated-Storefront/tree/main/docs/from-erpnext-team).

## If you look for a usual name

| Usual name | Here |
|---|---|
| VISION_AND_OBJECTIVES, SCOPE | Project overview |
| STATUS | Launch status; `release/manifests/` for versions |
| SYSTEM_DESIGN, INTEGRATIONS | Architecture, How information moves, Connections |
| DATABASE_DESIGN, API_DOCUMENTATION | The four pages made from the code |
| ARCHITECTURAL_DECISIONS, KEY_DECISIONS | ADRs, D numbers, Technical decisions |
| CODING_STANDARDS, TESTING_STRATEGY, CI_CD, BUILD_AND_DEPLOYMENT, TROUBLESHOOTING | Development guide (sections 4, 5, 7, 8, 9) |
| DEPENDENCY_MANAGEMENT | Technology and dependencies |
| SECURITY_AND_PRIVACY | Security; the Bridge's [PERSONAL_DATA.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/PERSONAL_DATA.md) |
| MONITORING_AND_LOGGING, INCIDENT_RESPONSE | Operations guide |
| DISASTER_RECOVERY | Backup and recovery |
| ROADMAP, BACKLOG, FUTURE_RECOMMENDATIONS | Recommendations; the apps' open work |
| RISKS_AND_MITIGATIONS, TECHNICAL_DEBT | Risks; Known issues |
| COMPANY_AND_ENTITY_REGISTER, STOREFRONT_REGISTER, BUSINESS_RELATIONSHIP_MAP, SKU rules | Companies and storefronts |
| PROJECT_DECISION_REGISTER | Decision register |
| REQUIREMENTS_TRACEABILITY_MATRIX, GAP_ANALYSIS, INTEGRATION_AUDIT | Wanted and real |
| RESPONSIBILITY_MATRIX, DATA_OWNERSHIP, INTEGRATION_REGISTER | Workflows (end); Architecture section 4; Connections |
| CHANGELOG, RELEASE_NOTES | Each app's CHANGELOG. This repository has none: its releases are the manifests |
| BEST_PRACTICES | Handover ("Adopt on the first day"), Reusable patterns |
| TEAM_KNOWLEDGE_TRANSFER | Handover |
| REFERENCES | This page |

They were not made as separate files on purpose: one fact in two places is soon two facts.

## History: true then, not now

[Notes on the first images](docs/history/FRAPPIE_PROD_2026-11.md) ·
[Four servers](docs/ARCHITECTURE_four_servers.md) ·
[First images tested](docs/IMAGES.md) ·
[Building those images](docs/RELEASE.md) ·
[Preflight list](docs/DEPLOYMENT_PREFLIGHT.md) ·
[Planning the staging hosts](docs/OVH_STAGING_PROVISIONING.md) ·
[First staging run](docs/STAGING_FIRST_RUN.md).
The apps keep their old logs under their own `docs/history/`.

## Kept privately

Some knowledge may not be in a public repository. The owner and the project's agents have it in the project's private files and memory: addresses and access, business and tax arrangements, prices and stock, names of staff, open security matters, the founding papers of October and November, and records of the staff trials.
