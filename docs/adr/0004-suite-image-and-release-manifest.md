# ADR-0004: CETECH-ERPNext builds the one suite image from a release manifest

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
Today the PIM builds a base and a PIM image, the Bridge builds its image on the PIM's digest (`dev/image/BASE_IMAGE`), and production runs a separate Frappe 16.54 suite without the CETECH apps. Every PIM release forces a Bridge release. Production's image has no CETECH app.

## Problem
One image, one place, one record of which versions go together.

## Options considered
(a) Keep the layered build in the apps. (b) Build in CETECH-ERPNext from a manifest.

## Decision
(b). A manifest in `release/manifests/` names the base digest, the PIM tag, the Bridge tag and the result digest. CETECH-ERPNext builds the image, runs both suites on it, and staging and production deploy only manifests. The Frappe 16 base pinned by commit (from `cetech_pim/dev/full-base`) replaces the old branch list.

## Reasons
Ends lockstep releases. Production and staging run the same build. The base is pinned by commit, not by moving branches.

## Consequences
Production (Frappe 16.54.0, ERPNext 16.53.0 when checked on 16 Dec 2026) moves to the manifest's versions and gets both apps installed in one upgrade, rehearsed on the new staging first.

## Alternatives rejected
(a).
