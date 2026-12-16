# ADR-0001: Three repositories, nothing else

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
Five repositories exist (cetech_pim, cetech_commerce_bridge, CETECH-ERPNext, cetech-platform, cetech-erp), plus janelove-tech copies of the two apps. Frank decided on 15 Dec that only three are kept and everything is sorted into them.

## Problem
Where do builds, deployment, ERPNext configuration and architecture documents live once only three repositories exist?

## Options considered
(a) Put them in the PIM repository, as today. (b) Split them between the two apps. (c) Put them in CETECH-ERPNext. (d) A monorepo with all three.

## Decision
(c). CETECH-ERPNext owns the suite: base and suite images, release manifests, Dokploy Compose for production and staging, site scripts, ERPNext configuration, the laptop stack, and the canonical architecture documents. The two app repositories hold only app code, tests and app documents. cetech-platform and cetech-erp are archived after their useful parts are copied (MIGRATION.md 3.4, 3.5). janelove-tech copies are retired.

## Reasons
CETECH-ERPNext already holds production's four-server deployment, so the suite and its configuration stay together. (a) makes the PIM agent own the Bridge's deployment. (b) duplicates. (d) is ADR-0003.

## Consequences
Every agent reads CETECH-ERPNext. App releases no longer need a second release to move an image base. CETECH-ERPNext stays public and holds no real addresses, hosts or secrets (ADR-0008).

## Alternatives rejected
(a), (b), (d) as above.
