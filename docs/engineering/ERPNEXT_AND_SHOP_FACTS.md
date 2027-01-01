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
| The address `desk` is fixed to its own page before any `page_renderer` is asked | Only a `before_request` hook can act on it | [Bridge 212](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/212) |
| The first Role Profile on a login takes away every role given by hand; taking the last profile away takes none | Write the roles down before the first profile, and read them back after | [suite 296](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/296) |
| `frappe.flags.in_test` and `frappe.in_test` are two things | A script that sets the wrong one queues its change and leaves the record locked where no worker runs | [suite 296](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/296) |
| A class that is written on every look wakes the observer that looks again | Write it only when it changes | [PIM 160](https://github.com/WB-DevWorld/cetech_pim/pull/160) |
| A permission level on a field hides it on the form, in lists and in exports, and drops a change by somebody without the level while the rest of the save is kept | Tell the person, or they believe it was saved | [suite 301](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/301) |
| A Property Setter can't be saved while an app's built "islands" are missing on the bench | On a bench whose HRMS was never built, every change to Employee fails. Build the app first | [suite 301](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/301) |
| Apply Strict User Permissions also refuses what a limited login needs: a storekeeper kept to a branch can't receive goods into it | Leave it off, and limit by User Permission on the Warehouse | [suite 302](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/302) |
| A User Permission on a Department also shows every employee whose department is empty | Fill the departments in first | [suite 302](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/302) |
| `on_login` runs for every way in, before a session is made. Disable Username/Password Login shuts the Administrator out too | One hook there closes all ways | [Bridge 225](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/225) |
| `flags.ignore_permissions` covers the record that is saved, not what ERPNext reads while it fills it in | Test as the person with the fewest roles who may press the button | [Bridge 226](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/226) |
| `frappe.copy_doc` of a child row keeps its `idx`, and `append` keeps one that is there | Number a copied row before anything sorts by it | [Bridge 227](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/227) |
| `delete_doc` leaves one background job for each record, and more than about 550 waiting jobs are refused | A script that removes thousands stops half-way: try the way back at full size | [suite 334](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/334) |
| When two people save the same record at the same moment, the database undoes everything the second one did so far, its savepoints too | After such a clash never go back to a savepoint: end the press and do it again from its start, or say that nothing was saved. Try it with a second login at the same record | [PIM 169](https://github.com/WB-DevWorld/cetech_pim/pull/169) |
| In a window's table, a row closes before it takes what was typed in the last box when that is left with Tab. A form's table does not | Press Tab when you try a window, not only the mouse | [Bridge 237](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/237) |
| A shop and ERPNext can use one code for the same product and mean another amount of it: a box there, a piece here | For each code that joins two systems, ask "one of what?", for the order, the stock and the price | [Bridge 241](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/241) |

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
| A Tax Withholding Category with a yearly limit and no limit per bill takes tax from the first bill, unless "Disable Transaction Threshold" is ticked | Tick it whenever only the yearly limit is meant | [suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342) |
| The yearly limit is counted over the dates of the rate row, and a total that equals the limit counts as above it | One row for each calendar year; write 2,000.01 where the law says "exceeds 2,000" | [suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342) |
| A withholding category on a **Customer** adds tax to our invoice | Leave it empty. What a customer withholds from us is a deduction on the Payment Entry | [suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342) |
| Tax withheld on an advance is taken from the whole advance, VAT included | Correct it with "Override Tax Withholding Entries" | [suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342) |
| When a small bill passes the yearly limit, the tax for all earlier bills is taken from it, and a bill smaller than that tax is refused | Tick "Ignore Tax Withholding Threshold" on the first bill of a contract that will pass the limit | [suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342) |
| A line can have one withholding category. One on the Item alone does not switch withholding on for the bill | Put the category on the Supplier | [suite 342](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/342) |
| A tax category set by a program on a Sales Order does not bring its tax template; on the customer, the address or through a Tax Rule it does, when the form asks for the party's details | Set the category and the template both | [ADR-0046](../adr/0046-the-tax-decision-of-a-sale.md) |
| A payment in cedis for an invoice in dollars, with the service's fee as a deduction: entered with the gross dollars, ERPNext books the fee a second time as an exchange loss | Enter the net amount received as paid, and the fee as a deduction | [ADR-0046](../adr/0046-the-tax-decision-of-a-sale.md) |
| Goods a supplier sends straight to the customer make no stock entry, and the Purchase Order is not finished by changing its status | Press Deliver (Dropship), or call `update_dropship_received_qty` | [ADR-0046](../adr/0046-the-tax-decision-of-a-sale.md) |
| A Request for Quotation can't be submitted while one supplier has Send Email ticked and the site has no outgoing account. The message names the account, not the tick | Take the tick off | [Bridge 190](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/190) |
| A return "against rejected quantity" copies the serial numbers of the accepted pieces; "Add Batch Nos" makes batches without an expiry date | Check both after each use | [Bridge 192](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/192) |
| A company made from another one's chart gets the first bank and cash account of that kind as its default, not the original's | Read the defaults after making a company | [suite 270](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/270) |
| A Pricing Rule can be named on a line that did not get its price | Look at the rate, not at the rule's name | [suite 271](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/271) |
| A Pricing Rule with a Rate holds for one currency only, and its form empties For Price List when Rate is chosen | A rule for price lists in any currency is a percent | [suite 275](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/275) |
| Duplicate keeps values that the form does not show | Read a copied record's fields, not only its form | [Bridge 210](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/210) |
| The print designs Classic, Modern and Bordered name only the payer's address on a Delivery Note, and the standard one leaves out Instructions | Use a design of our own for parcels | [Bridge 217](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/217), [Bridge 218](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/218) |
| An address without a street or a town is not kept, and the phone number is lost with it | Keep the customer's own words beside the order | [Bridge 217](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/217) |
| The role Employee reads every colleague's record unless the person has a User Permission for their own | Give the two together | [suite 296](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/296) |
| A trial with a price list in dollars says nothing about a company in cedis, unless the practice company keeps its books in cedis and has an exchange rate | Set both before the trial | [suite 274](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/274) |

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
| A product's own count goes before its sizes: when the product counts 0, the first sale of one size writes "Out of stock" over all of them | After bringing stock in, look whether a product and its choices both have Manage stock | [suite 276](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/276) |
| When a product with choices stops counting its own stock, its state is written over the choices that have no count | Close the product first and its choices after it | [suite 295](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/295) |
| An empty cell in the product import empties the field | Leave out columns you do not mean to change | [Bridge 219](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/219) |
| `wp post update` runs without a signed-in user, so WordPress takes drawings, form boxes and style values out of the page | Switch that cleaning off for the write, and compare what was kept | [suite 288](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/288) |
| A shop's list by "changed since" does not name an order whose product was corrected | Ask for that one order itself | [Bridge 207](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/207) |
| Hooking a payment plugin's own address makes WooCommerce answer 200 also while the plugin is off, and the payment company does not send again | Hook the general `woocommerce_api_request` | [Bridge 213](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/213) |
| A B2BKing tier has a beginning and no end | A bulk price that ends in ERPNext goes on in the shop. Decide what happens above it | [Bridge 205](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/205) |
| A size is asked for in the browser's alert box, and a product with a default choice goes into the basket at the first press | Listen for the alert, and try with a product that has no default | [suite 294](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/294) |
| The stock stands a second time in a table for lists, and a save that finds nothing changed never puts that one right | Compare both after a script | [suite 303](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/303) |
| A product that nobody counts is called "in stock" | Ask `manage_stock` first | [Bridge 228](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/228), [suite 317](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/317) |
| An object cache changes what a program reads back | Ask which cache the real shop has before the first trial | [suite 305](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/305) |
| WordPress asks `pre_http_request` before it applies `WP_HTTP_BLOCK_EXTERNAL` | A test shop can be given an answer without being opened to the internet | [suite 314](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/314) |
| A product's choices come back from the trash with it; WordPress restores a post as a draft with new days, and cleans the text that a program without a login saves | A way back puts the whole row back | [suite 319](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/319) |
| What a plugin makes on its first page is made several times, because several pages open in that second | Take a lock (`GET_LOCK`) | [Bridge 222](https://github.com/WB-DevWorld/cetech_commerce_bridge/pull/222) |
| A list that ends at a round number (99, 50, 20) has met a limit | Look for the rest before you say it is not sold | [suite 320](https://github.com/WB-DevWorld/CETECH-ERPNext/pull/320) |
