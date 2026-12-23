# Delivery HQ contract (proposed, version 0.1)

The calls between Delivery HQ (the one delivery authority, ADR-0012) and its clients: the Commerce Bridge, the Medusa connector and the WooCommerce "Managed by HQ" add-on. The machine-readable form is [`openapi.yaml`](openapi.yaml); worked examples are in [`examples/`](examples/).

- **Owner of the HQ side:** the Delivery Engine team. This file is the proposal they start from; once they publish their own OpenAPI file, that file wins and this one points at it.
- **Status:** proposed. Nothing in production calls it. Not part of the 26 December 2026 launch.
- **Base path:** `/wp-json/cetech-de/v1/hq` while HQ runs as an engine instance (it extends the `cetech-de/v1` namespace that the engine already has). Clients keep the base URL as a setting, so the path can change without a code change.

## The rule behind it
HQ decides what delivery costs and promises. Clients show, carry and check its answers; they never compute a price. The Bridge, ERPNext and the PIM never price a delivery.

## Calls

| Call | Who calls | What for |
|---|---|---|
| `GET /options` | Shop connector (product page) | Delivery and pickup choices for one product at one destination, with price and promise. Cacheable for a few minutes. |
| `POST /quotes` | Shop connector (cart, checkout) | Prices a whole cart: delivery groups, offers, prices, promise dates, a quote reference and an expiry. |
| `POST /quotes/{quote_id}/confirm` | Shop connector when the order is placed; the Bridge at order intake if the connector could not | Freezes the order's delivery record in HQ. Says whether the charged amount matches the quote. |
| `GET /records/{channel}/{store_order_id}` | Bridge | Reads the frozen delivery record of one order. |
| `POST /records/{record_id}/events` | Bridge | A dispatch status from ERPNext for one delivery group (ladder below), and later the real cost. |
| `PUT /masters/{kind}` | Bridge | Places and product facts that HQ reads but does not own: `origins`, `pickup_points`, `holidays`, `products`. Whole-set upsert, idempotent. |
| `GET /rule-sets/current` | WooCommerce add-on | The last published rule set, for quoting offline when HQ is slow or down. |

## Identities
- **channel**: one per Bridge store connection (a WooCommerce shop, a Medusa sales surface, the till). The Bridge's connection name is the channel code.
- **market**: a country or group of countries with one currency and language. Set in HQ.
- **product_code**: the ERPNext Item code (PIM product code). The only product key.
- **origin_id / pickup_point_id**: the ERPNext Warehouse name.
- **quote_id**: HQ's. Opaque to clients. Carried on the shop's order (WooCommerce order field; Medusa shipping method `data.hq_quote_id`).
- **record_id**: HQ's frozen order record. Its body keeps the shape of the engine's order snapshot (version 3, `delivery_quote` included), read today by the Bridge (`cetech_commerce_bridge/docs/DELIVERY_ENGINE_FIELDS.md`).

## Money
Amounts are decimal strings with exactly the currency's minor digits (`"30.00"`), never floats. Every amount carries `currency` (ISO 4217). `tax_inclusive` says whether the delivery price includes tax. Conversion between currencies happens when HQ publishes a rule set, never during a quote.

## Status ladder (events)
`packed`, `ready_for_collection`, `handed_to_courier`, `out_for_delivery`, `delivered`, `collected`, `failed_attempt`, `returned_to_origin`, `cancelled`. Each event names its `group_id`, `at` (UTC), and an `event_id` that HQ uses to drop repeats.

## Security
- Each client has its own key (`Authorization: Bearer`), scoped to its channel(s). The Bridge's key may also write masters and events.
- Calls that change something (`confirm`, `events`, `masters`) also carry `X-HQ-Timestamp` and `X-HQ-Signature` = base64 HMAC-SHA256(secret, timestamp + "." + body). HQ refuses a timestamp more than 5 minutes off.
- No personal data is sent to `/options`. `/quotes` takes the destination's place fields; the recipient's name and phone are sent only on `confirm`.

## Errors
`application/problem+json` with `type`, `title`, `status`, `detail` and a stable `code` (list in `openapi.yaml`). A quote for a cart HQ cannot fully price is not an error: it answers `200` with `status: partly_priced` or `not_deliverable` and lists the lines and reasons.

## Speed and fallback
- HQ should answer `/options` and `/quotes` in a few hundred milliseconds. Clients give up after 3 seconds.
- On timeout or a 5xx: the WooCommerce add-on prices from `/rule-sets/current` and marks the quote `offline` (HQ confirms it later); the Medusa connector uses its fixed backup options; bulky goods wait for HQ.
- A quote expires (`expires_at`). Checkout asks again for an expired quote or one whose cart changed (`cart_hash`).

## Conformance
Every client and HQ must pass the cases in `examples/`. The amounts there are made-up test values, not CETECH's prices.

## Changes
- 0.1 (23 Dec 2026): first proposal, from the connected-mode design (ADR-0012).
