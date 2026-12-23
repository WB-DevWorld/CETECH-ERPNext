# ADR-0012: One delivery authority (Delivery HQ); shops, ERPNext, PIM and the Bridge around it

- Status: Accepted (Frank, 23 Dec 2026: "I approve everything", in the project thread that designed connected mode). Not part of the 26 December launch.
- Date: 2026-12-23
- Review behind it: "Delivery Engine connected mode: where the delivery authority lives" (Claude Doc, 20 Dec 2026), decisions CM1 to CM6.

## Context
The Delivery Engine is a WooCommerce plugin (standalone mode). The business now sells through several shop platforms (WooCommerce, Medusa and its storefronts) and runs stock, dispatch and accounts in ERPNext. Delivery rules, prices and promises must be the same on every channel and must not be written twice.

Two ways were weighed: (A) a central delivery engine with the shops as clients, and (B) delivery built into ERPNext and the Bridge. Every product that serves several shop platforms uses A (one rules service, thin connectors, a fallback at the shop), and Shopify, Medusa, WooCommerce and Commerce Layer each have a built-in slot for an outside delivery price. B would mean rewriting the engine in Python and would only work for businesses running ERPNext with this Bridge.

The engine's rules layer is already almost free of WordPress (read 20 Dec 2026: `src/Domain`, 244 PHP files, about 9 WordPress calls), so it can run centrally without a rewrite.

## Decision
1. **CM1. Option A.** One delivery authority, called Delivery HQ, built on the existing Delivery Engine core, not a new service in another language.
2. **CM2. One core.** The standalone plugin, Delivery HQ and the connected WooCommerce add-on run the same framework-free core. The engine's own Product Constitution (section 2) is to be amended by the Delivery Engine team to allow this, and to name ERPNext, PIM and the Bridge as the connected peers. This repository does not change the engine's repository.
3. **CM3. Where HQ runs first.** A dedicated engine instance, not a shop that customers buy from, so no storefront is the authority for the others.
4. **CM4. One place to edit each thing.** Delivery rules (areas, offers, rate cards, surcharges, promise rules, product price exceptions) in HQ. Product facts (packed weight and size, delivery class, fulfilment availability, origin and supplier) in the PIM. Places and people (warehouses, pickup points, holidays, couriers, riders) in ERPNext. Other screens show these values read-only.
5. **CM5. Who tells each shop about status.** WooCommerce through the engine plugin (decided 5 Dec 2026); Medusa through the Bridge.
6. **CM6. Medusa.** One calculated shipping option that carries the HQ quote reference; each product's choice is kept on its cart line. To be agreed with the Medusa team.

## Consequences
- The contract between HQ and its clients is `docs/contracts/delivery-hq/` (proposed, version 0.1). The Delivery Engine team owns the HQ side; the Bridge, the Medusa connector and the WooCommerce add-on are its clients.
- The Bridge never prices a delivery (unchanged since 5 Dec 2026). It sends HQ the places and product facts it reads from ERPNext and the PIM, checks each order's delivery charge against HQ's frozen record, and carries status and real cost back. This work arrives in a Bridge folder of its own, behind a switch that starts off.
- ERPNext uses its own documents for everything physical and financial (Warehouse, Address, Holiday List, Delivery Note, Shipment, Delivery Trip, Payment Entry, Purchase Invoice). ERPNext's Shipping Rule does not set customer delivery prices.
- The PIM keeps no delivery prices (PIM rule 1). Per-product price exceptions live in HQ, keyed by product code.
- When HQ is slow or down, a WooCommerce shop quotes from the last rule set HQ published and marks the quote offline; Medusa falls back to fixed backup options; bulky goods wait for HQ.

## Alternatives rejected
Delivery pricing inside ERPNext or the Bridge (option B); a new delivery service in NestJS or Python (two engines to keep in step); ERPNext Shipping Rule for customer prices (a second price engine).
