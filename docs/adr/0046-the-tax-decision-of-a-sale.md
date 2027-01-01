# ADR-0046: Which tax a sale gets is decided by its route, and no route means a person

- Status: Proposed, 1 January 2027. **Not approved by the owner.** Nothing is built because of this record.
- Written by: ERPNext, PIM and Bridge. Builds on [ADR-0040](0040-countries-markets-and-law.md) (dated law rows) and [ADR-0011](0011-shop-company-sells.md) (the shop company sells).
- The rules of law behind it, with sources: [Tax, sales to other countries](../business/TAX.md#sales-to-other-countries). This is research, not legal advice.

## The question

Our companies sell to every country (BD-21), from stock in Ghana and, later, straight from a supplier (BD-58). Which tax does an order get, who collects it, and where is that decided?

## What does not work

- **"Ghana: 20%, elsewhere: 0%".** Goods sent from Ghana are at 0% only with proof of export. Goods that never were in Ghana are not an export at all. And some countries make the seller collect *their* tax from the first small parcel.
- **Deciding by currency.** The currency shown or paid in says nothing about tax.
- **Rules inside the shop.** Two shops would soon disagree, and BD-63 makes ERPNext the one source of sales tax.

## Proposed

1. **Four facts make a route:** the selling company, the country where the goods start, the country where they end, and the importer. Kind of buyer (private or business), kind of goods and the value of the parcel narrow it.
2. **A route is a dated row in ERPNext:** open, by quote or closed; the ERPNext Tax Category and Sales Taxes template; who collects tax and for which country; who imports and who pays at the border; the sentence the customer reads before paying; the papers to keep; source, who confirmed it, and when it is looked at again.
3. **No open route: the order waits for a person.** It is never given Ghana tax, and never 0%, by default. Ghana to Ghana is open from the first minute, so nothing that works today stops.
4. **Two categories, never one:** *Export* (left Ghana, with proof) and *Outside Ghana* (never was in Ghana). Both charge nothing and belong on different lines of a return.
5. **The order is compared, not corrected.** If the shop charged another tax than the route says, a person looks. What the customer paid stays as it was.
6. **Three records on one order:** the price (commercial), the tax decision (tax), and what was charged, kept back and received (money). The amount and currency shown, and the rate, are kept beside what was charged.
7. **Standard ERPNext does the booking.** New is only the table of routes, and the store app's question to it.

## Alternatives

| Alternative | Why not now |
|---|---|
| ERPNext's own Tax Rules alone | They choose a template by company, customer and country. They know neither where the goods start nor the importer, and without a fitting rule they say nothing. They can still serve orders typed by hand |
| A tax service | Useful for many US states or the EU. It does not decide a Ghana export. Look again when such a country opens |
| A Merchant of Record | It takes over the sale and its tax for a share of the price. Many take only digital goods. Look again for each country |

## Price of it

Somebody keeps the rows true. So few countries open, each after a check by a professional, and a row past its review date warns first.

## Before it can be accepted

The owner's yes; the accountant's answer on goods that never touch Ghana and on proof for single parcels; a trial on staging where an order for another country waits and an order inside Ghana passes as today.
