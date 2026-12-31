# The nine workflows

The work of the business from one end to the other: who starts, who does it, for which company, in which system, by what rule, and who gets it next. It says how the work is **meant** to go, from the owner's descriptions of 19 and 26 December 2026. How far each step is built and proven is in [The product cycle](../status/PRODUCT_CYCLE.md); the screens are in the two apps' staff guides; what the machines exchange is in [How information moves](../engineering/DATA_FLOWS.md). None of the three is repeated here.

```mermaid
flowchart LR
  A["A. Request"] --> B["B. Buying and receiving"]
  B --> C["C. Product in the PIM"]
  C --> D["D. Refining and approval"]
  D --> E["E. Bridge"]
  E --> F["F. Storefront"]
  C -. "sold at the till before the web" .-> G
  F --> G["G. Order and payment"]
  G --> H["H. Packing, delivery, collection"]
  H --> I["I. After the sale, books, oversight"]
  I -. "what sells, what is asked for" .-> A
  G -. "out of stock" .-> A
```

## Who does what

A role is a hat, not a person; one person may wear several. The one thing nobody may do is approve their own work. Which person has which role is set in ERPNext and is not public.

| Role | A | B | C | D | E | F | G | H | I |
|---|---|---|---|---|---|---|---|---|---|
| Sales, support | Writes the request | | | | | Answers customers | Checks the order | Ready to Collect | Speaks with the customer |
| Buyer, head of buying | Decides how to get it | Asks prices, orders; the head approves | | | | | | | Sends back to suppliers |
| Storekeeper | Looks for it on our shelves | Receives, checks, shelves | Photos and barcode at check-in | | | | | Picks, packs, hands over | Takes goods back |
| PIM Editor | | | Describes, sizes, versions | Words and pictures for each shop | | | | | |
| PIM Reviewer | | | | Checks, passes or returns | | | | | |
| PIM Manager | | | Kinds, choices | Broad categories, delivery set-up | Where it is sold | | | | |
| Pricing Approver | | | Price below the lowest | | | | | | |
| Cashier | | | | | | | Sells at the till | Hands over at the till | Takes back at the till |
| Accounts, payment checkers | | Pays suppliers | Landed cost | | | | Checks payments | | Invoices, refunds, settling between companies |
| Shop's own manager | | | | | | Publishes, runs the page | Sees the order | | |
| System Manager | | | | | Connections and switches | | | | Watches faults |
| The owner | | | Rules | | Going live | Going live | | | Money, rules, new companies |

## A. A customer asks for something

| | |
|---|---|
| **Starts when** | Somebody asks for goods that are not there, in a shop, by phone or on a web page |
| **Company** | The one that runs the shop where the customer asked |
| **Goes in** | Who asks and how to reach them, what, how many, when, for themselves or for trade |
| **System** | The store app's Customer Request |
| **Rules** | Look on our own shelves first, in every store of the company. Many customers who want the same thing become one purchase. A product that is new to us is written down in the customer's words |
| **Comes out** | A request that is bought for, brought from another store, or turned down with a reason |
| **Next** | Buyer (B); storekeeper if it stands elsewhere; PIM Editor if it is new |
| **If it goes wrong** | Nothing can be found or it costs too much: the customer is told, and the request closed |
| **Done when** | The customer knows that it is here, or that it will not come |

## B. Buying and receiving

| | |
|---|---|
| **Starts when** | A request, low stock, or a buyer's plan |
| **Company** | The company that will **own** the goods. If another company owns them already, they are bought from it by inter-company documents |
| **Steps** | Material Request, prices from suppliers, Purchase Order (approved by somebody else), receipt, check, shelf. At the market: one cash bill |
| **System** | ERPNext, led by the store app |
| **Rules** | What was bought by the carton is kept in pieces. Goods wait in a checking area and cannot be sold from there. Freight, duty and clearing are added to the cost |
| **Comes out** | Counted goods with an owner, a place, a unit and a landed cost |
| **Next** | Storekeeper to PIM Editor (C); supplier's bill to accounts (I) |
| **If it goes wrong** | Late, too few, damaged, wrong: each has its own list and its own person |
| **Done when** | The goods are on the shelf and the request says so |

## C. The product in the PIM

Stages 1 and 2 of the owner's four: capture, then general details. Done **once** for a product, whatever number of companies and shops will sell it.

| | |
|---|---|
| **Starts when** | The goods are in hand, or a product is planned |
| **Steps** | Photos of the closed pack, then of the goods. Papers. What the pack says is read by AI and checked by a person into one source text. Kind of product, versions, sizes, units, the price of each unit and quantity |
| **System** | PIM; the item itself stands in ERPNext |
| **Rules** | One product, not one for each shop or city. One owner for each item. Codes are given, never typed: an item code, and **a SKU for each company that sells it** ([four codes](COMPANIES_AND_STOREFRONTS.md#four-codes-and-what-each-is-for)). The price follows the landed cost |
| **Comes out** | A product the till can sell at once |
| **Next** | The same Editor or another one (D) |
| **If it goes wrong** | It is there already (twins are shown); its kind is missing (a manager is asked) |
| **Done when** | **General details are done** is pressed |

## D. Refining and approval

Stages 3 and 4. Done **for each** shop, market, place and language where it will be sold; C is never done again.

| | |
|---|---|
| **Steps** | Title, short and long text, search phrases, pictures and their words, delivery choices, all for one shop and market. AI may draft words and refine pictures; a person keeps or drops each |
| **Rules** | Words fit the place, they are not only translated. Nothing untrue about the goods, in words or pictures. A second person approves. What is approved is sealed |
| **Comes out** | One sealed copy for each shop |
| **Next** | The Bridge, by itself where that is switched on (E) |
| **If it goes wrong** | Sent back with a note at the box it is about |
| **Done when** | Approved for that shop. Other shops may still be open |

## E. The Bridge

| | |
|---|---|
| **Starts when** | Something approved, a price, a stock count or a stop changes |
| **Rules** | Each shop gets only what is meant for it: its products, the seller's SKU, its words, pictures, final prices (worked out in ERPNext, shown as they are; delivery is never in them), and stock that can really be sold. Stops go first. What fails is tried again, then a person is asked |
| **Comes out** | A product at the shop, hidden or as Pending Review until it is complete |
| **Next** | The shop's manager (F) |
| **Done when** | The shop has said that it has it, and the PIM shows so |

## F. The storefront

| | |
|---|---|
| **Who** | The storefront teams build it; the shop's manager runs it |
| **Rules** | The customer sees who sells, the price in the shop's currency, whether it is there, and what delivery costs, before paying. Buying without an account is allowed. Always open |
| **Comes out** | A paid or unpaid order, or a request (back to A) |

## G. The order and its payment

| | |
|---|---|
| **Starts when** | A customer orders at a shop, or stands at the till |
| **Company** | The seller. A basket with goods of two companies becomes one order for each |
| **Steps** | The Bridge reads the order into a draft; the money is checked (by the payment service, or by a named person for Mobile Money); the order is confirmed |
| **Rules** | One order, never two. One payment is used once. Total, tax and delivery must agree with the shop to the smallest coin. Unpaid orders wait |
| **Next** | Storekeeper (H) |
| **If it goes wrong** | Unknown product, another company's SKU, changed order, wrong amount: it waits and says for whom |
| **Done when** | Confirmed and paid |

## H. Packing, delivery and collection

| | |
|---|---|
| **Company** | Consolidated Businesses fulfils and delivers for the shared shop; a company with its own shop does its own |
| **Steps** | Pick, pack, then a rider, a courier or collection. Goods of another company are passed on first by inter-company documents |
| **Rules** | Who came first is served first. The parcel names who receives it, not who paid. Cash is counted for each parcel, where a shop allows cash at all |
| **Comes out** | Goods in the customer's hands, and a shop that knows |
| **If it goes wrong** | Nobody at home: again, or back to the shelf. Not collected: asked, then back |
| **Done when** | Handed over |

## I. After the sale, the books and the overview

| | |
|---|---|
| **Steps** | Invoice, return, exchange, refund, warranty. Bills of suppliers. Settling between companies. Day's count at the till |
| **Rules** | Each company has its own books. Money goes back the way it came. Broken goods never go back on the shelf. Reports are by company, shop (cost centre) and sales channel |
| **Next** | What sells and what is asked for goes back to buying (A, B) |
| **Done when** | Goods, money and books agree |
| **Not connected** | Reviews, loyalty, referrals, and complaints with a ticket ([where they stand](../status/PRODUCT_CYCLE.md)) |

## Which system is responsible

| System | Is responsible for | Is not |
|---|---|---|
| **ERPNext** | Companies, stock, buying, costs, prices, tax, orders, books, staff | Product texts, web pages |
| **PIM** | What a product is, says and looks like, for whom and where; its codes; approval | Any shop's API, stock, orders |
| **Bridge** (the store app) | Carrying things to and from shops, and leading staff through orders, buying and receiving | Making up prices, words or delivery charges |
| **Medusa, WooCommerce** | Basket, checkout, taking the payment, the order as placed | The truth about stock and price |
| **Storefronts** | What a customer sees and does | Business rules |
| **Delivery Engine** | Delivery choices, charges and promises | The books |
| **AccessLobby** | Who may sign in | What they may do inside ERPNext |

Which system writes each single fact: [Architecture, section 4](../ARCHITECTURE.md). Every connection, its trigger and what happens when it fails: [Connections](../CONNECTIONS.md).
