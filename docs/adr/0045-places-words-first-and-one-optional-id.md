# ADR-0045: Places: the customer's words first, and one optional place ID beside them

- Status: Proposed. The wording is agreed by all teams that carry an address. **The shared place ID itself is not approved by the owner,** and nothing of it is built. The question is with the owner through the Delivery Engine team.
- Mark: AGREED on 31 December 2026 by the Delivery Engine, Medusa, the CETECH storefront, Matlao, and ERPNext, PIM and Bridge. AccessLobby, DonLoft, POII and Tool Tracker keep no addresses and have no objection. UNRESOLVED, for the owner: whether there will be a shared ID, and when work starts.
- Written by: ERPNext, PIM and Bridge. **The text that counts is the Delivery Engine team's:** [POII issue 446, 31 December, 21:38](https://github.com/WB-DevWorld/POII/issues/446#issuecomment-8266034892). Our answer with our reasons stands [above it](https://github.com/WB-DevWorld/POII/issues/446#issuecomment-8266021009).
- Date: 2026-12-31

## 1. The question

Every shop asks for a town and an area, and everybody spells them. Who holds the list of places, what is a place called, which code does it have, and what do ERPNext and the shops read?

## 2. What was agreed

1. **The words on the order come first.** No release of a list and no program changes them. A person who corrects the address may.
2. **No ID is just as valid.** A place that is not on the list is typed, and never stops an order. A missing ID says nothing about whether a shop delivers there.
3. **One list, one keeper.** The Delivery Engine team keeps [cetech-open-places](https://github.com/WB-DevWorld/cetech-open-places). A wrong or missing name goes there as an issue with the place only, never a customer's address. The answer is the next dated release.
4. **An ID is never changed or given to another place.** A list of old IDs names the one to use now, or nothing where a place was withdrawn.
5. **ID and words agree.** Who corrects the place replaces or removes the ID in the same step.
6. **The ID arrives with the order.** It is the list's `place_id` of the area, else of the town, and it is sent only when the customer chose the place or exactly one place fits. Never a guess.
7. **The area stands first in the second address line,** in plain words. No program takes it out of that line.
8. **Regions have one code and one name,** from one small table (ISO 3166-2). `BA`, Brong-Ahafo, stays in it as old.
9. **The ID decides no price, delivery choice or tax,** and never whether two addresses are the same.
10. **A position in the list is the middle of a town or area, never a door.**

## 3. Where the ID would stand

| System | Field |
|---|---|
| ERPNext | `cetech_place_id`, optional, on Address and on Warehouse. Customers, suppliers, companies and pickup places share the Address record |
| WooCommerce | The order field `_shipping_cetech_place_id` |
| Medusa | `shipping_address.metadata.cetech_place_id` |
| PIM | An optional field beside its own place codes, which stay |

## 4. Who owns what

| Owner | What |
|---|---|
| cetech-open-places | Names, spellings, positions, regions, joined places |
| ERPNext | Addresses of customers and suppliers, warehouses, pickup addresses, territories. Its staff have the last word over an address there |
| Delivery Engine and Delivery HQ | Delivery areas, prices, days |
| PIM | Product words for a place |

## 5. What it would mean here, if the owner says yes

- ERPNext takes no copy of the towns at first: the words and the ID come with the order. We take the region table, which replaces `ghana_regions.py` in the Bridge, and the list of old IDs.
- The Bridge reads the field from both kinds of shop and keeps it on the Address it makes. An ID that differs means another address, also with the same words. The same ID does not make two addresses one.
- Staff who correct the town, area or region empty the ID in the same step. The ID is erased with the customer's address.
- The Delivery HQ contract ([ADR-0012](0012-delivery-hq-connected-mode.md)) gets an optional `area` and `cetech_place_id` in its destination before anybody uses them.
- Order of work: the list publishes its region table, its old IDs and the town above an area; Medusa repairs an ID that stays behind after a correction; then the shops send it and ERPNext keeps it.

## 6. Why not otherwise

- **A list of our own in ERPNext:** two lists drift apart, and staff would type what a customer already chose.
- **One central place service:** a sale would wait for another server.
- **The shop's own key as the ID:** each WooCommerce shop makes its keys at random, so two shops have different ones for the same town.
- **Reading the region from the ID:** places have moved to another region and kept their ID.

The list's data has open licences (ODbL and CC BY 4.0). Keeping an ID and the customer's words on an order takes no copy of the list. A shop that shows the list names its sources, and whoever publishes a changed copy publishes it under the same licence. This is our reading of the licence, not legal advice.
