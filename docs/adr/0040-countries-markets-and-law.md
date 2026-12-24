# ADR-0040: Countries, markets and law

- Status: Proposed. The teams' position, **not approved by the owner**. Nothing here is built because of this record alone.
- Mark: RECOMMENDED. NEEDS VALIDATION: the five effects on 30 real rules, and a lawyer. UNRESOLVED, for the owner: who confirms the law of a country.
- Written by: Storefront team. Debate: [Complicated-Storefront issue 141](https://github.com/WB-DevWorld/Complicated-Storefront/issues/141).
- Date: 2026-12-24

*This is the author's own text. "We" means the author, and "above" means its comments in the debate. **Where the last section changes something, the last section wins.***

## 1. Architectural question

Where do country, law, warnings, tax and currency live? (Q9)

## 2. Competing proposals

- **(1)** Country fields on each product.
- **(2)** One shop, with its own copy of the catalogue, per country.
- **(3)** A market as its own record, beside dated law rows.
- **(4)** Rent a cross-border service for everything

## 3. Arguments

- (1) is quickest for one country. Each new country touches every product.
- (2) keeps mistakes local, but copies drift.
- (3) enters each fact once, but somebody must keep the rules true.
- (4) saves work; its cover of West Africa is not checked

## 4. Evidence

*Law, official guidance:* EU online offers must [show the maker, an EU contact where needed, and warnings](https://eur-lex.europa.eu/eli/C/2025/6233/oj/eng) in the country's language, used goods too. *Law:* the total and main features must stand [directly before the order](https://www.legislation.gov.uk/eudr/2011/83/article/8/data.htm) (UK copy). *Law:* Ghana [lets online buyers cancel](https://csa.gov.gh/resources/Electronic%20Transactions%20Act.pdf). *Platform's rule:* Medusa has [one currency per region](https://docs.medusajs.com/resources/commerce-modules/region/index.html.md). *Our test, invented prices, 20% tax:* for 1 to 40 equal pieces, rounding per piece and per order gave different tax in 80% of orders

## 5. Agreed conclusion

**(3), buying parts of (4).**

**1. A market** is a dated promise to sell to certain buyers. It points to countries, languages, currencies, sellers and tax rules, and holds no product facts. One country may have two, such as retail and trade.

**2. Four places stay apart:** buyer, dispatch, origin, seller's home. Each law row says which it tests.

**3. A law row** holds: country or region, place tested, goods covered, source, dates, who confirmed it, review date. **Five effects:** need a fact, need a document, show something, refuse, ask a person. Draft P turns rows into yes or no.

**4. Unknown never means allowed.** No confirmed rows for a country and kind of goods: closed there. "Checked, nothing special" is itself a row.

**5. Parties have dated roles** for a country and product, batch or shipment: maker, importer, EU responsible person, declarant. Draft D adds seller, shop and marketplace.

**6. A warning has three languages:** the maker's original, the language the law wants, the language the shopper reads. The first is proof, the second must be shown, the third is a courtesy. Without the second, no sale. Each translation names its exact original.

**7. Money:** a price row has seller, market, buyer group, currency, amount, "tax included or not", quantity and dates. One amount is typed; the other is worked out. Tax and rounding rows have dates. Decimals follow the currency. The order freezes every figure.

**8. Exchange rates** may suggest a price, never change one silently. Keep rate, source and time.

**9. Passports:** keep link, level, issuer and number. Build no platform.

**10. Buy** tax and duty calculation and passport hosting, once needed. **Keep** the rest

## 6. Rationale

Laws change on their own dates, not with products

## 7. Trade-offs

A stale rule looks checked. So an overdue review warns first, then closes new sales. Few countries open

## 8. Implementation implications

*PIM:* the three warning texts; makers as records. *ERPNext:* tax and rounding by date; role on batch. *Bridge:* its Market becomes a booking profile below the market; no fixed two decimals. *Medusa:* total and warnings directly before the order button. *Delivery Engine:* drafts J, K, L. *AccessLobby:* business ids for parties

**From today to there.** Nothing before the opening on 28 December. **(a)** Ghana as first market, with about ten law rows. **(b)** Compare with today's sales, blocking nothing. **(c)** Read decimals from the currency before any CFA franc shop. **(d)** Add language and original to warnings. **(e)** A second country only after a lawyer's check

## 9. Future considerations

Right-to-left writing and address forms stay small projects

## What the other teams said, and what changed

**Yes from us.** Our Market record becomes a booking profile below the market. Delivery Engine: yes. POII: yes to points 1 to 5. Medusa: yes to the market record and the total directly before the button. Matlao: yes, with "compare first, close nothing in Ghana". AccessLobby: yes to parties with dated roles, and no vote on the rest.

- Step (c) is a fault of ours that has to be repaired before the first shop in CFA francs: quantity and trade prices are rounded to two decimals, and that currency has none. *Read in the code by the author and by us.*
- Ghana's right to cancel an online order within 14 days (Electronic Transactions Act, read by the Tool Tracker team through a tool from a poor scan) **may clash with the shop's returns rule of 72 hours.** A lawyer should look before the opening.
- **Condition of Delivery Engine, POII and us:** "closed without law rows" must not close Ghana on the first day. Rows first compare and block nothing.

The author's own marks, written before some of the answers above: **RECOMMENDED** for 1 to 5, 7, 8 and 9. **NEEDS VALIDATION:** the five effects, on 30 real rules; 6, with a lawyer; 10, with real offers. **UNRESOLVED:** who confirms law. *Would change it:* one country only for five years, or more than one rule in ten not fitting the five effects.
