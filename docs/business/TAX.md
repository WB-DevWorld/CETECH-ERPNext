# Tax in ERPNext: the rules we build by

Tax rules of Ghana that touch these systems, and how ERPNext 16 handles each. State: 1 January 2027. This is research, not tax advice. Points marked *to confirm* wait for the accountant. Which company is registered, and every amount, is in the project's private files and never here.

**Nobody changes a tax setting because of this page.** The owner approves the accounting treatment first.

## Three things that are never the same

1. The tax that is **legally owed**.
2. The amount that is **kept back or collected** during a payment.
3. The **entry** that records a debt to the revenue authority, or a credit we may use.

## The 20% is right

Since 1 January 2026 (Act 1151): VAT 15%, NHIL 2.5% and GETFund 2.5%, each on the same price before tax. The older structure, with the levies inside the VAT base and a COVID levy, came to 21.9% and has ended. The price rule BD-72 uses the 20%. All three can be claimed back on purchases with a proper tax invoice, so none of them belongs in a landed cost.

## Rules that code and staff steps must keep to

| Rule | Source | In ERPNext |
|---|---|---|
| Tax is owed at the earliest of goods leaving, payment and invoice | Act 1151, s. 39 | At month-end look for orders that are paid and have no invoice |
| A service that goes with goods is part of the sale of the goods | s. 31 | Tax on a delivery fee: *to confirm* |
| Who sells for somebody else makes that person's sale; who resells makes its own | s. 32 | The shop that resells owes tax on the whole price |
| Input tax needs a tax invoice and is lost after six months | s. 49 | A supplier without one gets a Tax Category whose rule leads to a purchase template without tax lines |
| Goods sent abroad are at 0%, only with the customs papers | Act 1151 | Tax category Export; web orders: G-10 |
| Withholding VAT, 7% of the value before tax, only by businesses the authority appointed in writing | s. 55 to 58 | A deduction on the payment |
| Income tax withheld: goods for own use 3%, works 5%, services 7.5%, once a supplier passes GHS 2,000 in a year, then on the whole sum, never on the VAT | Act 896; GRA practice note DT/2016/001 | Tax Withholding Category on the **Supplier** |
| Goods that are trading stock of both sides are outside it | Practice note 4.5, *to confirm* | No category on suppliers of goods for resale |
| A customer who withholds gives us a credit, not a discount | Act 896 | Deductions on the Payment Entry, to an account under Tax Assets |
| Import duty is cost; VAT and levies at the port are input tax | Act 1151, customs law | Landed Cost Voucher for the duty only |
| PAYE bands changed on 1 September 2026 | Act 1178 | Nothing set up yet |

A new Income Tax Act is announced for 2027. Until it is passed it is a proposal.

## What ERPNext does with withholding

Tried on a throwaway ERPNext 16.60.0 on 1 January 2027; the facts stand in [ERPNext and shop facts](../engineering/ERPNEXT_AND_SHOP_FACTS.md#erpnext-buying-stock-and-money). The prepared categories of `erpnext/pim/setup_settings.py` (step A7) have to be repaired before anybody uses them: [G-22](WANTED_AND_REAL.md).

## When a rate changes

New templates with the year in their name for every company; the old ones stay for old documents. Price lists worked out again and sent on the same day. An order that was paid before keeps its rate.
