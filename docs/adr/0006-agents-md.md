# ADR-0006: AGENTS.md in every repository

- Status: Accepted (Frank, 15 Dec 2026: "plan approved"; "you can go ahead and do what ever you think best").
- Date: 2026-12-15

## Context
Each app has a CLAUDE.md that only Claude reads, and the PIM's is 373 KB.

## Problem
Agents on any tool need short, common instructions.

## Options considered
(a) Keep CLAUDE.md. (b) AGENTS.md, short, pointing at ARCHITECTURE.md.

## Decision
(b). Each repository has an AGENTS.md under about 150 lines: what it owns, what it must not touch, how to test, how to propose a cross-repository change. CLAUDE.md, where kept, is one line pointing at AGENTS.md.

## Reasons
AGENTS.md is read by most coding agents. Small files are read whole.

## Consequences
Progress logs move out of instructions into history files or issues.

## Alternatives rejected
(a).
