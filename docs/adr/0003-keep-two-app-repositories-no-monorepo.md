# ADR-0003: Keep the PIM and the Bridge as separate app repositories; no monorepo

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
The Bridge depends on the PIM (`required_apps`), imports 18 of its internal modules and is always released with it. That argues for merging; Frank's three-repository list keeps them apart.

## Problem
Should the two apps, or all three repositories, become one?

## Options considered
(a) One app. (b) One repository with two apps. (c) A monorepo with the suite. (d) Two app repositories with a public surface between them.

## Decision
(d), as Frank's list says. The coupling is fixed by ADR-0005, not by merging.

## Reasons
The PIM is store-neutral by design (D24) and installs alone; merging would lose the test that keeps it so. Frappe installs one app per repository by default. Separate repositories give each agent a clear place to write (ADR-0007).

## Consequences
A coordinated change touches two repositories (ARCHITECTURE.md §9).

## Alternatives rejected
(a), (b), (c).
