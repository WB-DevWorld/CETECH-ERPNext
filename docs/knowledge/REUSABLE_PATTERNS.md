# Patterns worth using again

Solutions that worked here and can be lifted into another project. Each says when to use it, what it costs and where the working code is. **Universal** means it does not depend on Frappe or on our business.

## Between systems

| No. | Pattern | Use it when | How | Cost | See |
|---|---|---|---|---|---|
| P-01 | **Send list** (universal) | Something must reach another system and must not be lost or doubled | Save the change first; a worker takes it in one statement; retry at growing intervals; after five, a person; "no answer" is its own state | Two record types and a worker | `cetech_commerce_bridge/sending/` |
| P-02 | **A message is a hint** (universal) | Another system calls you | Check the signature, keep it, answer at once; then read the record yourself. Also read "changed since" on a schedule | One extra read for each message | `receiving/`, L-13 |
| P-03 | **Sealed copy** (universal) | Approved content is used elsewhere | Copy what was approved, give it a hash and a contract version, never change it | Storage; a new approval for each edit | `cetech_pim/publication/` |
| P-04 | **Daily comparison** (universal) | You are not the only one who can change the other side | Read what is there, list differences for a person, repair nothing by itself | One read a day | `woocommerce/comparison.py`, `medusa/comparison.py` |
| P-05 | **One table of foreign ids, one writer** (universal) | Records exist on both sides | One reference for each record and each system; a clash stops for a person | Little | `PIM External Entity Mapping` |
| P-06 | **One client module, guarded by a test** (universal) | Code talks to a system you must not damage | All calls go through one file with a list of allowed addresses; a test fails if another file calls out or if a delete appears | A gated test | `tests/test_bridge_app.py` |
| P-07 | **Drafts for money** (universal) | A machine makes financial records | It makes drafts; a person submits | A person's minute | [ADR-0010](../adr/0010-payment-records-for-paid-online-orders.md) |

## Inside an application

| No. | Pattern | Use it when | How | Cost | See |
|---|---|---|---|---|---|
| P-08 | **A public surface held by a test** (universal) | One app uses another in the same process | One file names what may be used; a test on the user's side fails for anything else | One file | [ADR-0005](../adr/0005-pim-public-surface.md) |
| P-09 | **Switch, off, with a test** (universal) | You merge before you can switch on | Default off; a test that off changes nothing; one list of all switches | The list must be kept: ours is made from the code | [SWITCHES.md](../reference/SWITCHES.md) |
| P-10 | **The job page over the records** | The data model is right and too much for people | Keep the records; put one page on top that shows the next step only | A page to maintain | `pim/page/pim_home`, D36 |
| P-11 | **Reason beside refusal** (universal) | Something is "not ready" | Say what is missing, who can settle it, and link to it | Care | L-32 |
| P-12 | **Codes that say nothing** (universal) | Things need lasting names | A prefix and a number; meaning lives in fields | People must look things up | D21, D32 |
| P-13 | **A suggestion is not a value** (universal) | AI or an import proposes content | Keep the proposal, its source and the person's answer apart from the field | One record type | `services/ai/` |

## Building and running

| No. | Pattern | Use it when | How | Cost | See |
|---|---|---|---|---|---|
| P-14 | **One manifest, one image** (universal) | Several parts must fit together | One file names versions and digest; every environment runs what a manifest says | A pull request for each release | `release/manifests/` |
| P-15 | **Rehearse on a copy that cannot reach out** (universal) | An update touches real data | Throwaway copy, no published port, email off; count records before and after; remove it at the end, also when it fails | Minutes | `sites/rehearse_on_copy.sh` |
| P-16 | **Dry run, apply, zero** (universal) | A script changes a system's set-up | Lists by default; `--apply` does it; the second run must say 0 | A little more code | `erpnext/` |
| P-17 | **Merge by rule, not by wish** (universal) | Agents or many people work at once | A workflow merges when green, except for a list of gated files, and says why it waits | The list needs care | `auto-merge.yml` |
| P-18 | **Reference pages made from the code** (universal) | Lists go stale | A script reads the source and writes the page; a check says when it is old | Minutes at each release | `scripts/make_reference.py` |
| P-19 | **A check for public files** (universal) | A repository is public | A script refuses addresses, hosts, keys and private emails on each pull request | It cannot see names or figures | `scripts/check_public_safe.py` |

The files under `cetech_...` are in the app repositories.

## Do not reuse

| What | Why |
|---|---|
| The November images and Compose files (`compose/`, `docs/history/`) | Another Frappe version; kept only as history |
| WooCommerce record types with `PIM` in the name | A leftover of the time before the split (K-11) |
| One `CHANGELOG.md` for many parallel writers | L-42 |
