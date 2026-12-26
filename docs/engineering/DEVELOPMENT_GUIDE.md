# Development guide

From an empty computer to a merged change. It covers all three repositories. The rules are in each repository's `AGENTS.md`; this page says how to work with them.

## 1. Get the code

```bash
git clone https://github.com/WB-DevWorld/CETECH-ERPNext.git
git clone https://github.com/WB-DevWorld/cetech_pim.git
git clone https://github.com/WB-DevWorld/cetech_commerce_bridge.git
```

Keep the three folders side by side: the Bridge's laptop stack and `make_reference.py` expect it.

You need Git, Docker with Compose, and Node 24. For the scripts of this repository, Python 3.12 or later with PyYAML; for `scripts/make_reference.py`, Python 3.14, because the apps use its syntax.

## 2. A bench to work on

| You want | Use |
|---|---|
| To run and look at the PIM | [the PIM's laptop stack](https://github.com/WB-DevWorld/cetech_pim/blob/main/dev/laptop/README.md) |
| Both apps together | [the Bridge's laptop stack](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/dev/laptop/README.md), which adds itself to the first |
| A bench without Docker | the steps in the PIM's [README](https://github.com/WB-DevWorld/cetech_pim/blob/main/README.md#local-development-setup), with the versions CI uses |

The versions to match are the ones in each app's `.github/workflows/ci.yml`: Frappe 16.60.2 and ERPNext 16.60.0 on 24 December 2026.

Never point a development bench at a real shop or a real site. Neither stack holds an address of one.

## 3. Where a change belongs

The table is in [AI_AGENT_GUIDE.md](../knowledge/AI_AGENT_GUIDE.md#where-things-belong) and is as useful to people. Two questions settle most cases. Would this be true for every shop? Then it is the PIM's. Is it about one kind of shop? Then it is the Bridge's.

## 4. Standards for code

| Rule | Held by |
|---|---|
| Tabs, lines up to 110, imports sorted, no unused names | `ruff check .` and `ruff format --check .`, version 0.14.10 exactly |
| The Bridge uses the PIM only through `cetech_pim.api` | `tests/test_pim_public_surface.py` in the Bridge |
| The PIM names no shop and never imports the Bridge | `tests/test_bridge_app.py` in the Bridge |
| The PIM writes no stock, cost or ledger record | `tests/test_safety_boundary.py` in the PIM; the file is gated |
| Only one module of the Bridge talks to each kind of shop, and none can delete there | `tests/test_bridge_app.py` |
| Rules live on the server, never only as a hidden button | Review; [quality standard](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/quality/STANDARD.md) point 5 |
| New behaviour starts switched off, with a test that off changes nothing | Review (L-24) |
| Words on screen follow the wording rules | Review with [WORDING.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/WORDING.md) |
| A comment says why, not what | Review |
| ERPNext set-up scripts are a dry run until `--apply`, and a second run says 0 | Review; tests in `erpnext/` |

## 5. Tests

Run on a bench:

```bash
bench --site test_site run-tests --app cetech_pim
bench --site test_site run-tests --app cetech_commerce_bridge
bench --site test_site run-tests --app cetech_pim --module cetech_pim.tests.test_simple_pages
```

Run without a bench, from the repository's root:

```bash
node --test cetech_pim/tests/js/*.js
python3 scripts/check_public_safe.py
```

In this repository:

```bash
python3 scripts/validate.py
python3 scripts/check_public_safe.py
```

**What is tested where**

| Level | What | When |
|---|---|---|
| Rules without a database | Pure functions: prices, stock figures, plans for a shop | Every pull request |
| Records and rights | The bench suites, as each role | Every pull request |
| Talking to a shop | A stand-in that answers like the shop | Every pull request |
| Browser scripts | Node's own test runner | Every pull request |
| Both apps in the real image | `integration.yml` | Each new image |
| Whole business, with a real Medusa | [`sites/journeys/`](../../sites/journeys/README.md), by hand | Before a release that touches orders, stock, the till or money |
| An update of real data | `sites/rehearse_on_copy.sh` | Before each production update |
| A person doing the job | Not done yet (K-01) | |

**Habits that saved time:** run only what failed while you fix it; start again from a saved copy of the database when tests that commit have left traces (L-36); look at each new screen as the role that uses it, on a phone size (L-30); try each new call once against the real shop software before building on it (L-11).

## 6. Branch, commit, pull request

1. Branch from a fresh `main`: `pim/<topic>`, `bridge/<topic>`, `suite/<topic>` or `claude/<topic>`.
2. One slice for each pull request: something useful by itself, with its tests, its changelog line and its line in the staff guide.
3. The title says what changes for whom. It becomes the commit on `main`.
4. Fill in the pull request template honestly. `[unverified]` is a good answer when it is true.
5. Update the documents the change touches in the same pull request. [DOCUMENTATION_MAINTENANCE.md](../knowledge/DOCUMENTATION_MAINTENANCE.md) has the table.

We do not use Conventional Commits. Titles are plain sentences, because the owner reads them.

## 7. What the machine does

| Repository | Workflow | Does |
|---|---|---|
| Both apps | `ci.yml` | Lint, public-safety check, JS tests, install on a fresh site and the whole suite |
| | `quality-gate.yml` | Counts the answers in the template. Reports; never blocks |
| | `auto-merge.yml` | Merges a green pull request from a work branch, unless it is a draft, labelled `needs-frank`, or touches a gated file |
| | `release-tag.yml` | Tags `main` when the version has a changelog heading and no tag |
| This one | `validate.yml` | Public-safety check, `scripts/validate.py`, Compose files |
| | `erpnext-scripts.yml` | Tests of the set-up scripts and of the scripts in `scripts/` and `sites/` |
| | `framework-updates.yml` | Monthly: one issue with newer versions of Frappe and its apps. Changes no pin |
| | `suite-image.yml` | Builds the image a manifest names |
| | `integration.yml` | Runs both suites on that image |
| | `staging-deploy.yml` | Puts the candidate on staging, migrates, checks that it answers |
| | `build-images.yml`, `smoke-install.yml`, `verify-images.yml` | Legacy of November (K-13) |

An action from another repository is named by its full commit, with its version beside it: `uses: actions/checkout@<40 characters> # v6.1.0`. `git ls-remote https://github.com/<owner>/<action> 'refs/tags/<version>*'` gives the commit; of an annotated tag, take the line that ends in `^{}`. Read what changed before moving to a newer one.

`main` is not guarded by GitHub itself. The workflow is the rule, so nobody pushes to `main` by hand.

A merge made by a workflow starts no other workflow by itself. When you add a link to a chain, watch it run once from end to end (L-04).

## 8. Release

1. A release pull request in the app raises `__version__` and gives the changelog a heading `## x.y.z` with an "Upgrading" note.
2. The tag makes itself.
3. A pull request here puts the tag in `release/manifests/candidate.json`. The image builds.
4. A second one records the image's digest. Staging updates itself and both suites run on the image.
5. Then [OPERATIONS_GUIDE.md](../operations/OPERATIONS_GUIDE.md).

**Version numbers.** `0.x.1`: only fixes. `0.x.0`: something new, and the changelog says what an upgrade needs. While the first number is 0, a middle number may change a public function if the changelog says so.

Before a launch or a production window, one thread owns releases. Ask it before you merge.

## 9. When something fails

| You see | Look here first |
|---|---|
| CI red at "Install" with a download error | GitHub's network, not your change (L-38). Read the first error |
| Ruff changes files you did not touch | Another version of Ruff (L-37) |
| A test fails only on the second run | Traces of tests that commit (L-36) |
| Python edits have no effect | The server runs with `--noreload`: restart it |
| Page or menu change does not appear | Its `modified` date must be newer; then `bench migrate` |
| Pull request green but not merged | A draft, the label `needs-frank`, a gated file, or a newer commit |
| `CHANGELOG.md` conflicts | Keep both lines (L-42) |
| `make_reference.py` stops with a syntax error | It needs Python 3.14 |

More traps, for Frappe, ERPNext and Medusa: [AI_AGENT_GUIDE.md](../knowledge/AI_AGENT_GUIDE.md#frappe-and-erpnext-defaults-that-surprise) and the Bridge's [ENGINEERING_NOTES.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/ENGINEERING_NOTES.md).
