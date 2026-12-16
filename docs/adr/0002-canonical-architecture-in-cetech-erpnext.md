# ADR-0002: Canonical architecture lives in CETECH-ERPNext

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
Architecture and ownership facts are spread over a 373 KB CLAUDE.md in the PIM, a 58 KB CLAUDE.md in the Bridge, and documents on Frank's laptop that are not in git (integration plan 4 Dec, launch plan 11 Dec, API rules 14 Dec).

## Problem
Agents on different tools need one source they can read from git.

## Options considered
(a) In each app. (b) In the PIM. (c) In CETECH-ERPNext.

## Decision
(c). `docs/ARCHITECTURE.md`, `docs/adr/`, `docs/CONNECTIONS.md`, `docs/contracts/README.md` and `docs/plans/` in CETECH-ERPNext. Product decisions D1 to D30 stay in the PIM as `docs/DECISIONS.md`.

## Reasons
Cross-app rules should not sit inside one app. CETECH-ERPNext is the repository every change ends in (it builds and deploys).

## Consequences
The laptop documents are copied in. The two CLAUDE.md files shrink to AGENTS.md (ADR-0006).

## Alternatives rejected
(a), (b).
