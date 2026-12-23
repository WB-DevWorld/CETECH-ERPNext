# Contracts

Each contract between the two CETECH apps, or between an app and something outside, and the file that owns it. The owner's file is the truth; this page only points at it. Changing a contract follows ARCHITECTURE.md §6 and §9: a changelog line, and for a breaking change an issue here first.

| Contract | Owner | Defined in | Consumers | Version |
|---|---|---|---|---|
| Publication snapshot payload | PIM | `cetech_pim/publication/__init__.py` (`CONTRACT_VERSION`), `contract.py`, `canonical.py` | Bridge | 1.4 |
| PIM public functions | PIM | `cetech_pim/api.py` (`__all__`); test helpers `cetech_pim/testing.py` (planned) | Bridge | Started 16 Dec 2026 |
| Hook `pim_publication_adapters` | PIM declares, Bridge fills | `cetech_pim/publication/adapter.py` | Bridge | — |
| Hook `pim_store_systems` | PIM declares, Bridge fills | `cetech_pim/services/external.py` (D28) | Bridge | — |
| Store identity table (`PIM External Entity Mapping`) | PIM, written only by `record_external_identity` | `cetech_pim/publication/identity.py` | Bridge | — |
| WooCommerce, B2BKing, WoodMart, delivery engine | Bridge | `cetech_commerce_bridge/docs/` | — | — |
| Delivery HQ (proposed 0.1, ADR-0012) | Delivery Engine team (HQ side); clients: Bridge, Medusa connector, WooCommerce add-on | `docs/contracts/delivery-hq/` (`openapi.yaml`, conformance `examples/`) | Bridge, Medusa connector, WooCommerce add-on | 0.1 |
| Release manifest | CETECH-ERPNext | `release/manifests/*.json`, checked by `scripts/validate.py` | Suite image and Integration workflows, Dokploy | — |

Guards that keep these honest:

- The Bridge has a test that fails if it imports anything from the PIM outside `cetech_pim.api` (`tests/test_pim_public_surface.py`).
- The PIM has a test that fails if `api.py` defines code of its own or names something that does not exist (`cetech_pim/tests/test_public_api.py`).
- The Bridge has a test that fails if the PIM ever imports the Bridge or names a store (`tests/test_bridge_app.py`).
