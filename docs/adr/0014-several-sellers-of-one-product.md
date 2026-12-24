# ADR-0014: One product may have several sellers; the shop, the listing and the currency decide who sells

- Status: Accepted for the rule (Frank, 24 Dec 2026). How it works is the assistant's choice. Built behind a switch that is off; not yet tried on a real Medusa.
- Date: 2026-12-24
- Changes: [ADR-0011](0011-shop-company-sells.md), points 1 and 3, for online shops. The till is not changed.

## Context
ADR-0011 made Consolidated Businesses the only online seller. Frank's words of 24 Dec 2026 widen that:

- "CETECH Ghana can sell directly to customers on Matlao and on their own storefront and can also sell through Intl Buyers Company and Consolidated Businesses."
- Intl Buyers Company "behaves the same as Consolidated Businesses in every where but its prices are in US dollars", and "also sells on Matlao".
- Of those two on Matlao: "anyone anywhere can buy from the two companies. they just sell in different currencies."

Until now the Bridge left out a product listed for two companies, and took an order line's company from the Medusa stock location that held it.

## Decision
1. **A Medusa connection holds a table, Who Sells in Each Shop.** Each line: a sales channel, a company, the PIM sales surface whose products it sells there, and its price list. The price list's currency is the currency the line sells in.
2. **Who sells when two could:** the first line from the top whose surface lists the item and whose price list prices it, for that shop and currency. The customer's country is not asked by the Bridge.
3. **Selling directly is chosen by listing.** On Matlao, CETECH Ghana's own surface stands above the shop company's. A product listed there is sold by CETECH Ghana in cedis; every other product by Consolidated Businesses. Removing the listing gives it back.
4. **The same goods are counted once.** One Medusa stock location shows what all the sellers of an item have free together. WooCommerce shops leave out what another seller has sold from the same shelf.
5. **One price for each currency.** Medusa keeps one price in a currency for a variant, whatever the shop. Where two sellers' prices in one currency differ, the product stays out of the shop that is lower in the table.
6. **An order stays with its seller.** The seller is the one the store was told of for that shop and currency. Once the order is kept, later changes never move it. When the seller cannot be told, a person decides.
7. The owner of the goods is a separate fact and stays one per item (D31).

## Reasons
One product keeps one web address and one stock figure. A second product for each seller would need a second SKU and would split stock, search results and reviews. A sales channel for each seller cannot decide between two sellers in one shop.

## Consequences
- **Bridge:** `medusa/sellers.py`, off until **Several Companies May Sell the Same Product** is ticked. With it off nothing sent, read or counted changes.
- **PIM:** no change. It already lists one product on several sales surfaces.
- **Supply.** A seller that sells goods standing with CETECH Ghana needs them ordered from it: "Supplies the shop per online order" on CETECH Ghana, and an internal supplier link for each selling company.
- **Medusa has to change:** see "What the shop's side has to do" in the Bridge's `docs/MEDUSA.md`. Medusa 2.24 allows a country in one region only and refuses a delivery address outside the cart's region, so "anyone anywhere, in either currency" on Matlao needs work there.
- **Mixed baskets.** One basket may hold goods of CETECH Ghana and of Consolidated Businesses, both in cedis. It becomes two Sales Orders. Frank, 24 Dec 2026: the customer pays once, into Consolidated Businesses' account, which then owes CETECH Ghana its share. The Bridge drafts both sides of that for a person to submit (its `docs/MEDUSA.md`, "One payment for several companies"); `erpnext/companies/one_payment.py` makes the accounts and the weekly pay-over drafts. Until that is set up, the one payment waits for a person. Whether Consolidated Businesses keeps a share of such a sale, and who bears Paystack's fee, is open: both are percentages on the Bridge's line and start at 0.
- Before the switch goes on: a trial on the staging store, after the Matlao launch of 26 December 2026.

## Alternatives rejected
- One Medusa product for each seller: two web addresses and two SKUs for the same goods.
- One stock level at each seller's location: Medusa adds up the locations a shop may sell from, so the same goods would be sold more than once.
- The seller by the customer's country: Frank said the currency decides.
