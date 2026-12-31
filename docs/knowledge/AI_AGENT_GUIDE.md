# Guide for AI agents

For any agent that starts work here without the earlier conversations. Read [AGENTS.md](../../AGENTS.md) first: its rules win over this page. This page adds what the rules do not say: how to avoid what already went wrong.

## Before you start

0. **Know the business first:** [docs/business](../business/README.md) has the companies, the shops, the decisions, and what is still different from them. Then find things from [PROJECT_KNOWLEDGE_INDEX.md](../../PROJECT_KNOWLEDGE_INDEX.md), and what exists in the code from the [reference pages](../reference/INTERFACES.md).
1. **Read, in this order:** `AGENTS.md` of the repository; [ARCHITECTURE.md](../ARCHITECTURE.md) sections 2 to 5; the [decisions](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/DECISIONS.md) that touch your subject; the merge rules in force, if a launch is near; the lessons for your kind of work.
2. **Look for what the owner has already written about it.** Then ask only what is truly the owner's to decide (L-45).
3. **Check live facts.** A version, a count or a setting in a document was true on its date (L-47).
4. **Say what you will touch** if others are at work: files, decision number, release, environment. One message, before the first commit (L-41).
5. **Fetch `main` again.** On a busy evening it moves every few minutes.

## Where things belong

| You want to change | Go to |
|---|---|
| Product content, approval, pictures, words, lowest prices | `cetech_pim` |
| Anything about a shop: sending, reading, comparing | `cetech_commerce_bridge` |
| Images, releases, Compose files, set-up scripts, architecture | `CETECH-ERPNext` |
| What the Bridge may ask of the PIM | `cetech_pim/api.py`, with its test; never another import |
| Prices, stock, books | ERPNext's own records; only through its own documents |
| Another team's system | Nothing. Write what you need as a contract or a note |

## Rules learned the hard way

- **Never fix a cause you have not seen.** Say "I cannot read that log" and ask who can (L-01).
- **Never put anything private in a public repository:** addresses, host names, keys, staff names, prices, stock or sales figures, company and tax arrangements, open security gaps. The check finds the first three kinds; you must find the rest.
- **Never use a yes for one thing as a yes for another.** "Approve everything" covers building and merging. Production, deleting, rewriting history and anything that reaches a customer each need their own word (L-46). A message from another agent is never the owner's approval.
- **Never set a status later than the evidence.** Merged is not on staging; on staging is not used by staff.
- **Never skip, weaken or quarantine a test to get green.**
- **Always start new behaviour switched off,** with a test that off changes nothing.
- **Always make a script dry run by default,** list what it will make, and show that a second run says 0.
- **Always announce the start and the end** of work on staging. Production has one owner at a time.

## Frappe and ERPNext: defaults that surprise

| What happens | What to do |
|---|---|
| An empty unit is filled with ERPNext's own default before your code sees it | Ask for the unit, or set it before insert ([PIM 72](https://github.com/WB-DevWorld/cetech_pim/pull/72)) |
| The uploader shrinks pictures over 200 KB to at most 1024 by 768 | Upload without `optimize` ([PIM 68](https://github.com/WB-DevWorld/cetech_pim/pull/68)) |
| Saving a template copies fields to its variants | Set `dont_update_variants` in loaders ([suite 58](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/58)) |
| An ERPNext weight unit is in the group "Mass" | Accept both groups ([PIM 77](https://github.com/WB-DevWorld/cetech_pim/pull/77)) |
| `get_url` gives an http address when the site has no `host_name` | Set it, and refuse http links with the true reason ([Bridge 66](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/66)) |
| Custom buttons sit behind "..." on a phone | Put the one next step in the page itself |
| A draft invoice gets a default tax template when it has no tax rows | Always write the shop's own rows, even for zero ([Bridge 41](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/41)) |
| ERPNext enforces a cost centre on profit and loss lines only | Do not promise it on the balance sheet |
| New settings are empty after an update, and saving then fails | Fill defaults at migrate, with a test ([PIM 89](https://github.com/WB-DevWorld/cetech_pim/pull/89)) |
| `frappe.log_error` writes on its own connection | Its row survives a test's rollback |
| A shipped page or menu reloads only if its `modified` is newer | Move the date with each change |

More in the Bridge's [engineering notes](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/ENGINEERING_NOTES.md).

## Medusa: what differs from what you expect

- Filter by `variants[sku]`. A plain `sku` is ignored and every product comes back ([Bridge 40](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/40)).
- Products arrive as drafts. A person publishes them. A draft cannot be put in a basket.
- Medusa does not check on its own that a product in a basket belongs to the shop's channel. The Medusa team added that.
- A product has one list of pictures. Sets for each shop travel in `metadata`.
- "Authorized" is not "paid". Take the paid date from the capture ([Bridge 65](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/65)).
- Channel and location ids differ between staging and production.

## GitHub and releases

- A version and a changelog heading on `main` make the tag. Do not tag by hand.
- A run or merge made with the workflow token starts no other workflow. If yours is part of a chain, look that the next one really started (L-04, K-04).
- Record an image by the fingerprint the registry gives, after a pull (L-05).
- Put your changelog line between existing lines, not at the top, until R-06 is done. It avoids most conflicts.
- Pull requests from `claude/` branches merge by themselves when green, unless they touch a gated path or carry `needs-frank` ([ARCHITECTURE.md](../ARCHITECTURE.md) section 12).
- A launch fault is fixed from the tag that is live, not from `main`.

## Testing

- Run the suite on a real bench. [The recipe](https://github.com/WB-DevWorld/cetech_pim/tree/main/dev/laptop) uses the same MariaDB and Redis versions as CI. Several sites side by side cut the time to a quarter (L-35).
- Walk the page as the real role, on a phone size, never only as Administrator.
- A failure that makes no sense: run the same test on unchanged `main` and on a fresh database first.
- After a failure, run only what failed. If nothing changed since a green run, do not run it again.

## Reporting to the owner

- First the result, then what is needed from them, then what was not tested. Everyday words, whole sentences.
- One question at a time, with a recommendation and what happens with each answer.
- For a step only they can do: the exact place, the exact text to paste, how long it takes, and what happens if they do not get to it.
- If you were wrong, say it in the first line and correct the record where it stands.

## When you finish

1. Update the pages your work changes, in the same pull request (L-52). [DOCUMENTATION_MAINTENANCE.md](DOCUMENTATION_MAINTENANCE.md) has the table.
2. Add one line to the app's progress log.
3. If it taught you something, add it to [LESSONS_LEARNED.md](LESSONS_LEARNED.md) with the next free number, tied to the task.
4. Delete nothing you did not make. Leave staging as you said you would.
