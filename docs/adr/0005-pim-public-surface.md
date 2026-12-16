# ADR-0005: The PIM offers a public surface to the Bridge

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
The Bridge imports 18 internal PIM modules, creates `PIM Product Model` and `PIM Media Asset` directly, and runs SQL on three PIM tables.

## Problem
Any change inside the PIM can break the Bridge, and nothing says which parts are safe to use.

## Options considered
(a) Leave it. (b) An HTTP API. (c) A Python facade in the same process.

## Decision
(c). `cetech_pim/api.py` re-exports what other apps may call; `cetech_pim/testing.py` holds test factories. The Bridge moves to it step by step, and a test fails on any new import outside it.

## Reasons
Same process, so HTTP would only add failure. A facade makes the contract visible and testable.

## Consequences
Public functions get changelog lines; breaking changes follow ARCHITECTURE.md §9.

## Alternatives rejected
(a), (b).
