# Delivery HQ contract

The calls between Delivery HQ (the one delivery authority, ADR-0012) and its clients: the Commerce Bridge, the Medusa connector and the WooCommerce "Managed by HQ" add-on.

- **The contract is the Delivery Engine team's file, version 0.2:** [`hq/contract/delivery-hq-v1.openapi.json`](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/blob/master/hq/contract/delivery-hq-v1.openapi.json), with its reasons in [`hq/README.md`](https://github.com/WB-DevWorld/cetech-woocommerce-delivery-engine/blob/master/hq/README.md). It is on their `master` since 24 December 2026. Where anything on this page differs from that file, that file wins.
- **Agreed 24 Dec 2026** (issue 120): the four changes from 0.1 are accepted: `payable` on every quote, the signature covering method and path, `confirm` carrying `destination` and `lines`, and `origin_id` in the product facts.
- [`openapi.yaml`](openapi.yaml) beside this page is the first proposal, 0.1, kept for history. The cases in [`examples/`](examples/) are still the agreed conformance cases.
- **Status:** HQ is built, off and not deployed. Nothing in production calls it. Not part of the 26 December 2026 launch.
- **Base path:** `/wp-json/cetech-de/v1/hq`. Clients keep the base URL as a setting.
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
- Calls that change something (`confirm`, `events`, `masters`) also carry `X-HQ-Timestamp` and `X-HQ-Signature` = base64 HMAC-SHA256(secret, timestamp + "\n" + METHOD + "\n" + path + "\n" + body), the path starting at `/quotes`, `/records` or `/masters` (0.2). HQ refuses a timestamp more than 5 minutes off.
- No personal data is sent to `/options`. `/quotes` takes the destination's place fields; the recipient's name and phone are sent only on `confirm`.

## Errors
`application/problem+json` with `type`, `title`, `status`, `detail` and a stable `code` (list in `openapi.yaml`). A quote for a cart HQ cannot fully price is not an error: it answers `200` with `status: partly_priced` or `not_deliverable`, `payable: false`, and lists the lines and reasons. **A client reads `payable` first**: a total of `0.00` with `payable: false` never means free delivery (0.2).

## Speed and fallback
- HQ should answer `/options` and `/quotes` in a few hundred milliseconds. Clients give up after 3 seconds.
- On timeout or a 5xx: the WooCommerce add-on prices from `/rule-sets/current` and marks the quote `offline` (HQ confirms it later); the Medusa connector uses its fixed backup options; bulky goods wait for HQ.
- A quote expires (`expires_at`). Checkout asks again for an expired quote or one whose cart changed (`cart_hash`).

## Conformance
Every client and HQ must pass the cases in `examples/`. The amounts there are made-up test values, not CETECH's prices.

## Selling company (agreed 24 Dec 2026, contract 0.3 in the Delivery Engine team's branch, not merged yet)
Since ADR-0014 one Medusa order can hold goods of two sellers, and the Bridge makes one Sales Order for each company. So the seller is given per line, not per quote.
- `QuoteLine.seller` (optional string): the ERPNext Company name that sells the line. The Bridge maps it from Medusa's seller word (`metadata.cetech_seller` or `cetech_sellers`); it is mapped, not copied. It is part of `cart_hash`, so a seller that changes after the quote gives `cart_changed`. Left out: the channel's default seller.
- `QuoteGroup.charged_by` (string, set by HQ): the ERPNext Company that books the group's delivery charge. If the channel has a delivery company set, HQ uses it. If not, it uses the owner of the group's origin, when that owner sells a line in the group. Failing that, it uses the lines' one seller. Otherwise `charged_by` is left out and the quote stays payable: the price is certain, only the bookkeeping is open. The Bridge then lets the whole order wait for a person before any Sales Order is made, as it already does today for a Medusa delivery charge with no clear company (`split_by_company` in `medusa/orders.py`). HQ's set-up warns staff when a channel has several sellers and no delivery company. Without a delivery company set, this is what the Bridge does with Medusa shipping methods today (`split_by_company` in `medusa/orders.py`).
- On `confirm`, send the same `seller` as in the quote, or leave it out in both; otherwise HQ reports `cart_changed`. HQ does not check the name, so a new company can't stop a checkout: the Bridge finds a wrong name when it looks for the company.
- `cart_subtotal` (0.3): the goods after discounts, without delivery, for free delivery from an order value. When it is sent with the quote, send it on `confirm` too, with `lines` and `destination`.
- The frozen record carries `seller` per line and `charged_by` per group. The Bridge puts each group's delivery line on that company's Sales Order. Tax on it comes from that company's template in ERPNext, never from HQ.
- `Origin.company` stays the owner of the warehouse.

**Wanted, not existing yet:** a channel "delivery company" setting in HQ. Also, a delivery-only Sales Order in the Bridge for when `charged_by` sells no line in the order. Today a charge above nought in that case waits for a person.

**Open, for Frank:** who owns the delivery money when one company delivers another company's goods. The fulfilment blueprint (20 Dec, proposed) says Consolidated Businesses. Today, a Matlao basket with only CETECH Ghana's goods books the charge on CETECH Ghana. The contract works either way: the answer only decides whether the delivery company is set.

## Who fills in the product facts (proposed, for Frank to confirm)
- **Packed weight and size:** PIM Editors, on the simple product page when a product is checked in (PIM D40, kept on PIM Offer Logistics), read from the packaging; a Reviewer checks them with the product.
- **Delivery class:** the family's **logistics profile** in the PIM (Motorbike Parcel, Car, Bulky Truck Load), set by the PIM Manager or Reviewer for each family. The Bridge sends it as `motorbike_parcel`, `car` or `bulky_truck_load`. HQ's rule set prices these three codes.
- **Battery, flammable, fragile:** the Reviewer or Manager, on the family or the pack, as today.
- **Origin:** not a PIM field. Places belong to ERPNext (ADR-0012, CM4): the Item's default warehouse in ERPNext (Item Defaults), set by stores staff. The Bridge sends it as `origin_id` when that warehouse is listed on Delivery HQ Settings.

## Changes
- 0.3 (24 Dec 2026, their branch, not merged): `seller` per line, `charged_by` per group (missing rather than refused), `cart_subtotal`. Products in a master set are refused one by one: `refused` is always in the answer (missing means an older HQ), each entry with `product_code`, `code` (`unknown_field`, `unknown_value`, `invalid_value`), `field` and `reason`. A record without `product_code` still refuses the whole set. The mark `dangerous` (acid, poison, pressure, explosives) is accepted from their PR 304: check that HQ is new enough before sending it.
- 0.2 (24 Dec 2026): the Delivery Engine team's file becomes the contract; their four changes accepted.
- 0.1 (23 Dec 2026): first proposal, from the connected-mode design (ADR-0012).
