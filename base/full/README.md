# Full base

Frappe 16 and the ten Frappe apps, each at the commit written in `APPS`, built from nothing with Frappe's own build images (`TOOLS`). No CETECH app is in it; `image/Dockerfile` adds them.

Moved here from `cetech_pim/dev/full-base` (15 Dec 2026, MIGRATION step 2). The base the suite image uses today is the one named in `release/manifests/candidate.json`: `full-base-frappe-16.60.2-0dc6c5ba`, built on 19 Nov 2026 from this same `APPS`.

A workflow that rebuilds the base from this folder comes in a later slice; until then the published base above is used as it is.
