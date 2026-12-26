# Walks: what a member of staff meets, in a real browser

The journeys next door prove that the business comes out right in the books. These walks look at the other half: what a person sees and has to press on the way. Each walk signs in through the ordinary sign-in page with one login of the practice system, presses only what a person can see, finds it by its words, counts the presses and keeps a picture after each one.

Three rules hold for every script here:

1. Controls are found by their words and their kind (button, link, tab, box with a label), as a person or a screen reader finds them. No CSS class, no id, no inside address. The one exception is the step `link`, which is the test of a direct link and is written down as one.
2. Nothing calls the server directly. If a walk cannot reach something through the page, that is its finding.
3. Pictures and records of a walk are private, because they show the practice system's records. They go to the folder in `WALK_OUT`, and the helper refuses a folder inside this repository. Never add a picture of a walk to a commit.

## Run them

You need the practice system of [the journeys](../README.md) running, and Node with Playwright and Chromium.

```bash
export WALK_ADDRESS="$(docker inspect journeys-bench --format '{{.NetworkSettings.Networks.journeys.IPAddress}}')"
export WALK_OUT=<a private folder outside this repository>

node sites/journeys/walk/g_real_navigation.js    # changes no record
node sites/journeys/walk/c_safe_movement.js      # adds one made-up product, see below
```

A run prints one line for each thing looked at, `ok` or `FAIL`, with what the page said and the picture that shows it, and ends with 1 when a line is not as it should be. Read the picture before you believe a line: a walk that looks for words can be right for the wrong reason.

| Setting | What it does |
|---|---|
| `WALK_ADDRESS` | Address of the bench container. Needed. |
| `WALK_OUT` | Private folder for pictures and records. Needed, and outside the repository. |
| `WALK_SIZE` | Size of the screen, such as `1280x900` (the default) or `390x844`. Below 600 wide the browser behaves as a phone with touch. |
| `WALK_PICS` | A folder with `a.jpg`, `b.jpg` and `c.jpg` to show for the practice products' pictures, whose addresses are made up. Without it a grey drawing is shown. |
| `WALK_HOST`, `WALK_PASSWORD` | Another site name or password than the practice system's. |
| `WALK_KIND` | For C: the kind of product to choose when a product is added. Without it, the first kind offered. |
| `WALK_READY` | For C: the name of a draft whose general details are complete. See below. |
| `WALK_SHOP` | For C: words of the shop to choose at Step 3. Without it, the first shop offered. |

## The scripts

| File | What it walks | What it changes |
|---|---|---|
| `staff.js` | The helper: one member of staff in one browser. Sign in, find by words, press, type, choose, the browser's Back, Forward and refresh, a picture and a record after each step. | Nothing by itself |
| `checks.js` | The lines a walk prints, and the words the walks look for: the place as the page says it above the step's title ("Prepare product · Step 2 of 4", and "After the four steps" for Review and publish; "Stage 2 of 5" on a site with the older page), a step's button, the way on, the way back a step, the way back to the queue, Step 3's question "Which shop are you preparing?", and the address of a step (`.../product/<name>/step-3`, `.../review`). | Nothing |
| `go.js` | One walk from the command line, step by step. For looking at a page before a script is written for it. | Whatever you press |
| `c_safe_movement.js` | The owner's test C, "Safe movement": an Editor adds a product by its name, saves part of Step 1 without finishing it, leaves, finds it again, moves 2 > 3 > 2 > 3 and reads the address each time, answers Step 3's question with one shop, goes back and on again, refreshes, uses the browser's Back and Forward, and looks whether looking alone finished anything. | Adds one product named `QA walk C <month day time>` at every run and leaves it as a draft, with one shop chosen at Step 3 where the page takes the choice. |
| `g_real_navigation.js` | The owner's test G, "Real navigation": from a row of My Work to the step that row names, a row that leads to Review and publish, from filtered results and back to them, to the full form and back, by a direct link with no history to the step in its address and to another step, after the session is gone, as a login that may not see the product, the bell of the person who checks, and at 390 wide. | Nothing |

With `WALK_READY=<name of a draft>` test C also presses the button that finishes the general details twice in a row on that draft, and looks for the receipt ("General details saved. Company SKU assigned."), Step 3 without a press in between, what the page says about the till, the question which shop to prepare, and one visible way back to the general details. That press is real: the draft gets its company SKU and cannot be used for this a second time. Give it a product made for the purpose.

Not walked by C yet: two people at one box, a save the server refuses, and a late answer of the AI after the shop was changed. They need a second browser at the same record, a server that can be made to refuse, and the AI switched on.

The owner's tests A, B, D, E and F have no script yet. They follow the product page once its four steps stand.

## One walk by hand

```bash
node sites/journeys/walk/go.js editor 1280x900 first-look \
  "press:button:Add a product" "look:what-is-offered" back "words:40"
```

The first three words are the login (the part before the @), the size of the screen and a name for the pictures. Each further word is one step; `go.js` lists them at its top. `press:button:=Close` presses the button whose words are exactly "Close"; without the `=` the first control that contains the words is pressed, which may be another one.

## What the walks taught about writing them

- A press is counted only when a person would make it. Typing and choosing are counted apart, and so are the browser's own Back, Forward and refresh.
- ERPNext's own forms do not tie a label to its box. The helper then takes the first box after the words, and that it has to is worth a line in the findings: a screen reader meets a box without a name.
- Some boxes answer only to keys pressed one by one, so the helper types as a person does.
- After a press, wait for words, not for time. Where a walk does wait for time, it says why beside the line.
- A walk that makes a record names it so that anybody can tell it is not real, and says so in the table above.
