# ADR-0004: CETECH-ERPNext builds the one suite image from a release manifest

- Status: Proposed (15 Dec 2026). Becomes Accepted on Frank's approval.
- Date: 2026-12-15

## Context
Today the PIM builds a base and a PIM image, the Bridge builds its image on the PIM's digest (`dev/image/BASE_IMAGE`), and CETECH-ERPNext builds a separate Frappe 15 image for production. Every PIM release forces a Bridge release. Production's image has no CETECH app.

## Problem
One image, one place, one record of which versions go together.

## Options considered
(a) Keep the layered build in the apps. (b) Build in CETECH-ERPNext from a manifest.

## Decision
(b). A manifest in `release/manifests/` names the base digest, the PIM tag, the Bridge tag and the result digest. CETECH-ERPNext builds the image, runs both suites on it, and staging and production deploy only manifests. The Frappe 16 base pinned by commit (from `cetech_pim/dev/full-base`) replaces the Frappe 15 branch list.

## Reasons
Ends lockstep releases. Production and staging run the same build. The base is pinned by commit, not by moving branches.

## Consequences
Production must go from Frappe 15 to 16 before or with the first manifest that holds the apps; that upgrade is rehearsed on the new staging.

## Alternatives rejected
(a).
