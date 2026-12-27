# What ERPNext, Frappe and WooCommerce really do

Facts that cost us time, found by trying them and not by reading about them. **Look here before you write code or steps that lean on one of these systems.** Each line is VERIFIED on Frappe and ERPNext 16 and a practice WooCommerce shop on the date of its pull request, and may change with an update: try it again when it matters.

Longer notes for each app: the PIM's [HOW_IT_WORKS.md](https://github.com/WB-DevWorld/cetech_pim/blob/main/docs/HOW_IT_WORKS.md) and the Bridge's [ENGINEERING_NOTES.md](https://github.com/WB-DevWorld/cetech_commerce_bridge/blob/main/docs/ENGINEERING_NOTES.md). A new fact comes from the `Learned:` line of a pull request ([how](../knowledge/DOCUMENTATION_MAINTENANCE.md#a-new-lesson)).

## Frappe

| Fact | So | Seen in |
|---|---|---|
| The scheduler wakes every 240 seconds unless `scheduler_tick_interval` is set | A job "for every minute" runs every four | [suite 223](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/223) |
| A form's script files run when its first record is opened, one form after the other on one page | A script that wires itself once must not keep what another form's file brings. Test the forms in the order a person opens them | [Bridge 192](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/192) |
| One form object serves all records of a type | A line drawn over one record must be taken away before the next | [Bridge 191](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/191) |
| A file in `app_include_js` is loaded by every page of the Desk | A form's code belongs to `doctype_js`, a page's to `page_js` | [Bridge 172](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/172), [182](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/182) |
| The Save button is drawn again while the mouse is down | A real press can be lost, and a test's instant click never shows it | [PIM 153](https://github.com/WB-DevWorld/cetech_pim/pull/153) |
| A refused permission opens a window of its own, whatever error handling the call names | A page that people open by its address must get the refusal as an answer, not as an error | [Bridge 199](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/199) |
| "Discard" leaves the lines of a draft with the state of a draft, under a cancelled record | Do not ask the lines whether a draft exists; ask their parent | [Bridge 200](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/200) |
| Export is ticked by itself on every permission rule a script adds | Read a new rule back box by box | [suite 237](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/237) |
| The dark button at the head of a form is dark by `data-variant="solid"`, not by a class | Read the colour in the browser | [Bridge 187](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/187) |
| A key that stands twice in a dictionary of `hooks.py` drops the first without a word | Search the file before you add a key | [Bridge 189](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/189) |

## ERPNext: buying, stock and money

| Fact | So | Seen in |
|---|---|---|
| Importing any of ERPNext's `test_*` modules runs its whole test set-up on that site: test companies, boxes on forms, another time zone | On a site you keep, make records with `frappe.get_doc` | [suite 258](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/258) |
| Making or submitting a Delivery Note or a receipt also reads the party's Address, with the rights of the person | Stock staff need reading rights on Address | [suite 232](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/232) |
| A Delivery Note may stand in one submitted Shipment only | A failed delivery goes again with the same Shipment, or comes back as a return | [Bridge 175](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/175) |
| A waiting Material Transfer counts as "requested" in the receiving store, like goods to be bought | Leave out a move made for one customer where that figure covers the next one | [Bridge 193](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/193) |
| "Delivered" and "received" count what was turned down as well | Add up what is usable, missing and set aside before you call it finished | [Bridge 181](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/181) |
| The form adds the company's default purchase tax to every new document without tax lines, also where a method left them out on purpose | "No tax" must be said to the form | [Bridge 191](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/191) |
| `make_purchase_invoice` of a returned receipt leaves the bill and its rows empty; `update_outstanding_for_self` decides whether a debit note lowers its bill | Fill both, and read the supplier's open amount afterwards | [Bridge 191](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/191) |
| A Request for Quotation can't be submitted while one supplier has Send Email ticked and the site has no outgoing account. The message names the account, not the tick | Take the tick off | [Bridge 190](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/190) |
| A return "against rejected quantity" copies the serial numbers of the accepted pieces; "Add Batch Nos" makes batches without an expiry date | Check both after each use | [Bridge 192](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/192) |
| A company made from another one's chart gets the first bank and cash account of that kind as its default, not the original's | Read the defaults after making a company | [suite 270](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/270) |
| A Pricing Rule can be named on a line that did not get its price | Look at the rate, not at the rule's name | [suite 271](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/271) |

## ERPNext: the till

| Fact | So | Seen in |
|---|---|---|
| The till's screen decides company, change account, unit and tax itself, starting from the login's default company | A sale made in Python proves nothing about the till. Sell on the screen, read the line in the cart, then the books | [suite 248](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/248), [Bridge 177](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/177) |
| The till asks twice for its settings. A handler of ours on the form's events made the two overlap, and the sale went to another company's till | Wrap the till's own functions; add no handler on `refresh` there | [Bridge 184](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/184) |
| A return at the till may be paid out by another way than the customer paid | Read back the way of paying, not only the sum | [suite 250](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/250) |
| Selling goods with a serial number or a batch needs the right to make a Serial and Batch Bundle | Try it as a cashier; as Administrator it always works | [Bridge 189](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/189) |

## WooCommerce and payment plugins

| Fact | So | Seen in |
|---|---|---|
| "In stock" and the count are two fields, and only saving a product brings them together | After an import, ask the basket whether it can be bought, not the list | [suite 268](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/268) |
| `set_paid` is ignored for an order that is on hold | "A person has seen the money" is said as a plugin says it, by `payment_complete` | [suite 241](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/241) |
| Orders of the shop's own till, its admin and other programs stand in the same list as customers' orders. `created_via` tells them apart | A program that reads orders says which it means | [suite 229](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/229), [231](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/231) |
| Paystack's plugin does not ask Paystack again by itself. If its message does not arrive, a paid order is cancelled after the waiting time | One address for each shop, never typed over by another; look every day for money without an order | [suite 246](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/246) |
| When a customer pays twice, the shop keeps the first payment and says nothing about the second | Only the daily look through the payment company's own list finds it | [suite 267](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/267) |
| The answer about payment methods carries each method's settings with their values, keys included | Print names and yes or no, never a value | [suite 236](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/236) |
| The status answer makes the shop call outside services unless `_fields` names what you want | Ask that way at a copy that must call nobody | [suite 236](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/236) |
| A draft version is not published with its parent product | "Published" is not yet "can be bought" | [Bridge 166](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/166) |
