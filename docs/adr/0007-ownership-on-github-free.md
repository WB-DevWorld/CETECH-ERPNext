# ADR-0007: Enforcing ownership on GitHub Free

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
Frank stays on GitHub Free. On private repositories that plan refuses branch protection and does not enforce CODEOWNERS (verified: the API answered 'Upgrade to GitHub Pro or make this repository public').

## Problem
Agents must not write in each other's repositories or push to main.

## Options considered
(a) Pay for a plan. (b) Convention only. (c) Credentials scoped to one repository per agent, plus convention.

## Decision
(c). Each agent session is given access to its own repository only (fine-grained token or the session's repository list). Only Frank merges to main. One remote, WB-DevWorld; the janelove-tech copies are retired. Convention covers the rest (AGENTS.md, ARCHITECTURE.md §10).

## Reasons
The only technical control available for free.

## Consequences
A mistake inside an agent's own repository is caught by review and CI, not blocked.

## Alternatives rejected
(a) declined by Frank; (b) alone too weak.
