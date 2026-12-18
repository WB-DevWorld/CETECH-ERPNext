# Connection register

One row for each connection between the CETECH site and anything outside it (ARCHITECTURE.md §5). **A connection is not switched on before its row is here.** Switching one on in production, or giving it a key, is Frank's decision; keys are typed by Frank only and never written in any repository.

Environments are named by role only (ADR-0008). Real addresses, buckets and keys live in Dokploy and in the site's own encrypted fields.

State on 17 Dec 2026.

| # | Connection | Owner | Direction | Trigger | Retries and failure | Alert | Personal data | State |
|---|---|---|---|---|---|---|---|---|
| 1 | PIM and Bridge, inside the site | PIM (public surface), Bridge (caller) | Python calls in one process | Each call | Raised in the caller's transaction | — | Staff names on records | On. Bridge uses only `cetech_pim/api.py` and the two hooks (contracts/README.md) |
| 2 | Bridge to the staging shop: catalogue, products, orders read | Bridge | In (read) | By hand; daily "changed since" comparison; hourly order read when switched on | Each reading logged as an Import Run; a failed run is kept as Failed | Hourly alert check tells every PIM Manager in the bell when a count goes up | Orders and customers: names, emails, phones, addresses | On for products with a read-only key; order read off by default |
| 3 | Bridge to the staging shop: send list (products, stock, prices) | Bridge | Out (write) | Send list round every few minutes | 1, 5, 15, 60, 240 minutes, then stops for a person | Overview counts and hourly alert | None in product data | Off: needs a Live store, a read-write key from Frank and his word |
| 4 | Bridge to the live shop | Bridge | Both | — | — | — | Yes | Off. Nothing touches the live shop without Frank's word |
| 5 | Shop webhooks into the Bridge | Bridge | In | Shop event | Kept, checked as genuine, repeats dropped; missed ones caught by row 2's "changed since" read | Overview counts | As row 2 | Off: no receiver registered |
| 6 | Bridge to the delivery engine | Bridge | Out | Delivery Note events | Through the send list | As row 3 | Delivery addresses | Off: not built against the plugin |
| 7 | Google product feed | Bridge | Out (a file the feed reader fetches) | Scheduled build | Rebuilt next round | — | None | Off by default |
| 8 | AI write-ups (Anthropic, OpenAI) | PIM | Out (product facts), in (draft text) | A PIM Manager starts a run | Run marked failed; nothing written to the product without a person | — | None: prices and staff notes are not sent | Off; monthly and per-run spending caps |
| 9 | Off-site backups to object storage | Site (`offsite_backups`, S3 Backup Settings) | Out | Daily (production: a Dokploy schedule) | Next night | Bucket lifecycle; checked by hand | Whole database | On in production; staging needs its own bucket and key from Frank |
| 10 | Outgoing email | Site | Out | Frappe email queue | Frappe's own retries | Email queue | Recipients' addresses | Production has no outgoing account yet; staging email muted |
| 12 | Bridge to the Medusa commerce core: products, prices and sales channels out (from the PIM's approved listings, one sales surface per company), stock out, paid orders in, fulfilment back (ADR-0009) | Bridge (`medusa/`) | Both | Send list for products, stock and fulfilments; order reading when switched on | As row 3 for stock; each order kept by Medusa id, never a second Sales Order; each product found again by its PIM code (`external_id`), never made twice; nothing deleted at Medusa | Overview counts and hourly alert | Orders and customers: names, emails, phones, addresses | Off. Stock and orders built (Bridge 0.14.2); fulfilment back (Bridge PR 34) and products (Bridge PR 36) built, off by default, waiting for Frank. Needs a Medusa key from Frank and his word |
| 13 | Payment records for paid online orders (ADR-0010) | Bridge | Inside the site (draft Payment Entry) | With each draft Sales Order of a paid order | A failure leaves the order waiting for a person | As row 2 | Payer's reference | Off by default per connection; not built yet |
| 11 | Image registry | CETECH-ERPNext workflows; Dokploy | Out (publish), in (pull) | Suite image workflow; Frank's Deploy | Workflow fails; nothing deployed | GitHub | None | On |

When a row's state changes, change it here in the same pull request as the switch or the code.
