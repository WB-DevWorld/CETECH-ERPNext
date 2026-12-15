# ADR-0008: CETECH-ERPNext stays public and holds no real addresses, hosts or secrets

Status: Accepted (Frank, 15 Dec 2026). Replaces the earlier draft "make CETECH-ERPNext private".

## Context

CETECH-ERPNext holds the suite base, the images, the Dokploy Compose files, site scripts and the architecture. A private repository on GitHub Free shares a small monthly Actions budget, and this repository runs the heavy image builds. Frank: keep it public, make it safe in public. He does not need its past kept.

## Decision

1. Real values never enter git: server addresses, host names, site names, Dokploy project or service ids, NFS share ids, keys, passwords, `site_config.json`. They live in Dokploy's environment and secrets, typed by Frank.
2. Files here carry placeholders only: `*.env.example` with addresses from 192.0.2.0/24 and `example.com` names. Documents name environments by role (production, staging, the shop), not by address.
3. `scripts/check_public_safe.py` runs in `Validate infrastructure` on every pull request and push. It fails on any address outside loopback and the documentation ranges, on CETECH host names, NFS share ids, private keys, GitHub tokens and encryption keys. An agent pull request that fails it cannot merge.
4. The old branches that named real servers are removed after anything useful in them is copied, as placeholders, into `main`. GitHub keeps the commits of closed pull requests reachable by number; what they hold is server addresses and one share id, no password or key. Nothing there needs rotating.
5. The two app repositories stay private (they hold product code and tests); they read nothing secret from here.

## Consequences

Images build on free public minutes. Anyone can read how the suite is built; nobody can learn where it runs or how to sign in from this repository. A deploy needs Dokploy's own values, which only Frank holds.
