# Contracts

Each contract between the two CETECH apps, or between an app and something outside, and the file that owns it. The owner's file is the truth; this page only points at it. Changing a contract follows ARCHITECTURE.md §6 and §9: a changelog line, and for a breaking change an issue here first.

| Contract | Owner | Defined in | Consumers | Version |
|---|---|---|---|---|
| Publication snapshot payload | PIM | `cetech_pim/publication/__init__.py` (`CONTRACT_VERSION`), `contract.py`, `canonical.py` | Bridge | 1.5 |
| PIM public functions | PIM | `cetech_pim/api.py` (`__all__`); test helpers `cetech_pim/testing.py` (planned). Listed in [INTERFACES.md](../reference/INTERFACES.md) | Bridge | By the PIM's changelog |
| Hook `pim_publication_adapters` | PIM declares, Bridge fills | `cetech_pim/publication/adapter.py` | Bridge | — |
| Hook `pim_store_systems` | PIM declares, Bridge fills | `cetech_pim/services/external.py` (D28) | Bridge | — |
| Store identity table (`PIM External Entity Mapping`) | PIM, written only by `record_external_identity` | `cetech_pim/publication/identity.py` | Bridge | — |
| WooCommerce, B2BKing, WoodMart, delivery engine | Bridge | `cetech_commerce_bridge/docs/` | — | — |
| What any new shop must do, with its acceptance cases | Bridge | [`SHOP_CONTRACT.md`](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/SHOP_CONTRACT.md), held by `tests/test_shop_contract.py` | Shop teams | — |
| Fields on a Medusa product that storefronts may read | Bridge | [`MEDUSA.md`](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/MEDUSA.md) | Medusa and storefront teams | — |
| Every item on a shop's product page: owner, field, state and what is missing | Each team for its own rows; the page is here | [PRODUCT_PAGE_DATA.md](PRODUCT_PAGE_DATA.md) | Storefront and Medusa teams | — |
| Which details each kind of product needs, for all of Google's categories | PIM | [PRODUCT_KINDS.md](PRODUCT_KINDS.md); the lists are in `cetech_pim/data/product_kinds/` | Bridge, storefront and Medusa teams | By the PIM's changelog |
| Delivery HQ (ADR-0012) | Delivery Engine team | Their `hq/contract/delivery-hq-v1.openapi.json`; pointer, conformance `examples/` and open proposals in `docs/contracts/delivery-hq/` | Bridge, Medusa connector, WooCommerce add-on | 0.2 |
| Release manifest | CETECH-ERPNext | `release/manifests/*.json`, checked by `scripts/validate.py` | Suite image and Integration workflows, Dokploy | — |

Guards that keep these honest:

- The Bridge has a test that fails if it imports anything from the PIM outside `cetech_pim.api` (`tests/test_pim_public_surface.py`).
- The PIM has a test that fails if `api.py` defines code of its own or names something that does not exist (`cetech_pim/tests/test_public_api.py`).
- The Bridge has a test that fails if the PIM ever imports the Bridge or names a store (`tests/test_bridge_app.py`).
