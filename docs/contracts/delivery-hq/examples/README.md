# Conformance cases

Each case is one JSON file: a request, the test rule set it assumes, and the answer every HQ must give and every client must accept. Amounts are made-up test values in the test currency `XTS` (ISO 4217's code for testing), not real prices.

Test rule set used by all cases (`rule_set_version: "test-1"`):

| Offer | Fulfilment | Area | Price (XTS) | Promise |
|---|---|---|---|---|
| `std` Standard | delivery | Zone A | 10.00 per group | next working day |
| `exp` Express | delivery | Zone A | 20.00 per group | same day if ordered before the cut-off |
| `pick` Pickup | store_pickup | any | 0.00 | ready same day |
| — | delivery | outside Zone A | not priced (`outside_area`) | — |

Products: `T-SMALL` (delivery class `small_parcel`), `T-BULKY` (class `truck_load`, needs a staff quote), `T-NOFACTS` (no packed weight: `missing_product_facts`).

| Case | What it checks |
|---|---|
| `01_one_line_standard.json` | One line, default offer, priced |
| `02_mixed_delivery_and_pickup.json` | Two lines, one delivery and one pickup: two groups, one charge per group |
| `03_outside_area.json` | Destination outside every area: `not_deliverable`, no amount |
| `04_bulky_needs_staff_quote.json` | Bulky line: `partly_priced`, reason `needs_staff_quote` |
| `05_confirm_mismatch.json` | Order charged less than the quote: `match: false`, `amount_differs` |
