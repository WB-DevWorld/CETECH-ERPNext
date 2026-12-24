# Security

## Report a problem

**Do not open a public issue or pull request about a security problem**, and do not put details in a commit message. Tell the owner privately, through the contact you already have, or use **Report a vulnerability** on the repository's Security tab if GitHub shows it.

Say what you saw, where, and how to see it again. Leave out customers' details and keys: say which key, not what it is. Do not try it on a live site or shop.

We hold no bounty and promise no time. The owner is told the same day an agent learns of it.

## Which versions are looked after

The versions in [`release/manifests/production.json`](release/manifests/production.json) and [`candidate.json`](release/manifests/candidate.json). Older tags get no corrections.

## How this project protects itself

- **Keys** are typed by the owner into the site or Dokploy, kept encrypted, and never shown again. None is in a repository, a chat or a log.
- **Least access.** Each connection has its own key, with only the rights it needs ([CONNECTIONS.md](docs/CONNECTIONS.md)).
- **Nothing leaves by default.** Each connection is off until a person switches it on.
- **Rules on the server.** Roles, approval by a second person and price limits are enforced in code, not by hiding buttons.
- **Messages from outside** are checked for their signature before anything is kept.
- **Upstream code** is pinned by commit and never changed.
- **Public files** are checked for addresses, hosts, keys and private emails on every pull request.

## If a key was exposed

Revoke it first, then look for how it happened. A key that was ever in a commit is spent, even if the commit is gone. Steps: [OPERATIONS_GUIDE.md](docs/operations/OPERATIONS_GUIDE.md#an-incident-step-by-step).

Weaknesses that are still open are kept privately with the owner and are not listed here.
