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

## Sales to other countries

State: 1 January 2027, read on official pages unless the source says otherwise. Every country row is checked again before that country opens, and at least every six months.

**Four facts decide:** which company sells, where the goods start, where they end, and who imports them. The currency decides nothing. How an order should find its treatment is proposed in [ADR-0046](../adr/0046-the-tax-decision-of-a-sale.md); nobody has approved it yet.

| Sale | Ghana VAT and levies | At the border |
|---|---|---|
| Goods in Ghana, delivered in Ghana | 20% by a registered seller | Nothing |
| Goods in Ghana, sent abroad | 0%, only with proof of export; without it, 20% | The importer there, normally the buyer |
| Supplier abroad sends straight to a buyer in Ghana | None on the sale, as we read s. 41 (the sale is where transport begins): *to confirm* | The importer pays duty, then the 20% on value and duty |
| Supplier abroad sends straight to a third country | Very likely outside Ghana VAT: *to confirm*. **Not an export**, so not the Export category | The importer there |

| Where the buyer is | What the seller has to know |
|---|---|
| United Kingdom | For parcels up to £135 sent from outside, the seller registers and charges UK VAT from the first sale |
| European Union | Up to €150: VAT of the buyer's country through IOSS, for which a seller outside the EU needs an intermediary |
| United States | The duty-free $800 rule has ended, so each parcel needs an entry and duty. State sales tax starts at a state's own limit, mostly $100,000 a year |
| Canada | No registration only for sending goods in from outside; the buyer pays at the border |
| Australia | GST registration from A$75,000 of Australian sales in 12 months; then 10% on goods up to A$1,000 |
| West Africa | Import tax and duty are the importer's, and the papers differ for each country. By quote |

Three more rules that code must keep to:

- A price for abroad leaves out the Ghana 20%: cost, markup, delivery, and only the tax we must collect for that country.
- Goods and services inside Ghana may not be priced or charged in foreign currency ([Bank of Ghana](https://www.bog.gov.gh/news/prohibition-of-pricing-advertising-receipting-and-or-making-payments-for-goods-and-services-in-foreign-currency-in-ghana/)). So a buyer in Ghana sees cedis.
- Paystack in Ghana charges and pays out in cedis, for foreign cards too ([Paystack](https://support.paystack.com/hc/en-us/articles/360009973799-Can-I-accept-payments-in-US-Dollars-USD)). Any other currency in the shop is a display, and the cedi amount is shown before paying.

What ERPNext does with all this stands in [ERPNext and shop facts](../engineering/ERPNEXT_AND_SHOP_FACTS.md#erpnext-buying-stock-and-money).

## When a rate changes

New templates with the year in their name for every company; the old ones stay for old documents. Price lists worked out again and sent on the same day. An order that was paid before keeps its rate.
