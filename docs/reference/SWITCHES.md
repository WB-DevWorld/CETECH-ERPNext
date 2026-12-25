# Switches and settings

<!-- Made by scripts/make_reference.py. Do not edit by hand. -->

Read from the code of `cetech_pim` 0.34.0 at `6fd311eb`; `cetech_commerce_bridge` 0.28.1 at `ba03a817`. This is what `main` holds, which can be newer than what a site runs.

Every tick box on the apps' settings pages and on a store's connection, from the code, with the value it starts at. **Whether a switch is on at a site is not written here**: look at the site. A switch that reaches a shop, a customer or money is turned on by the owner only (ARCHITECTURE.md, section 12.3).

## ItemProduct Pricing Settings (PIM)

| Switch | Starts | What it says on the page |
|---|---|---|
| Refuse a Sale of an Item With No Floor | off | Only when the setting above is Refuse. Ticked, an Item with no landed cost or no policy cannot be sold at all until it has a floor. Left unticked, such an Item is sold as before. |

## PIM AI Settings (PIM)

| Switch | Starts | What it says on the page |
|---|---|---|
| Switched On | off | While this is off, the PIM sends nothing to an AI provider. Fill in the key and the limits before switching it on. |

## PIM Settings (PIM)

| Switch | Starts | What it says on the page |
|---|---|---|
| Photos of Many Products at Once | off | When ticked, the page Start from photos offers a second way: choose the photos of a whole delivery at once, divide them into products, and make several products in one press. When unticked, photos are added for one product at a time. |
| Drawings from Measured Sizes | off | When ticked, the product page offers to draw a box with the length, width and height that staff measured, as one of the product's pictures. Sizes from a label or an estimate are never drawn. |
| White Backgrounds for Pictures | off | When ticked, the product page offers a copy of each picture with its background made white. It works for photos taken on a plain surface, on this site, without any outside service. A person compares each copy with the original and chooses. |
| Voice Notes with Photos | off | When ticked, whoever photographs new goods can also say what they are, and the recording waits with the photos. If the AI is switched on and its provider is OpenAI, the words are written down as well: the recording is then sent to OpenAI. Otherwise a person listens and types. |
| Barcode and Size with Photos | off | When ticked, whoever photographs new goods can also scan or type the barcode, and measure and weigh the pack. The barcode finds goods that are here already. The size and weight then stand ready on the product's page. The phone reads the barcode itself; nothing is sent to an outside service. |
| Refuse Longer Descriptions | off | Ticked: a description that is written or changed and is longer than this is not saved. Not ticked: the page only says so. Text that is already there stays as it is either way. |
| Submitter Cannot Review or Approve | on | When ticked, the person who sends a product or listing for review cannot also mark it reviewed or approve it. Someone else has to. Untick only when one person must be able to do every step, for example on a training site. Every System Manager is told when this box is ticked or unticked, and by whom. |
| Keep "Make It Ready" as a Separate Step | off | When unticked, approving a product also makes it ready for the shops. When ticked, a PIM Manager still presses Make it ready for the shops after approving. Making it ready sends nothing itself: a shop whose connection is switched on takes the product on its next round. |
| One Note Each Morning | off | When ticked, each PIM Reviewer and PIM Manager gets one note under the bell each morning with how many products wait for them. No note comes when nothing waits. The note for each product that is sent comes either way. |
| The PIM Makes ERPNext Items | off | When ticked, a PIM Manager can save a new item without choosing an ERPNext Item, and the PIM makes the Item. Its Item code is the item's PIM code, for example PIM-000123. It goes in the item group of its product's family. The name, item group, stock unit, brand, owning business and shop or business cost centre are filled in. No price, cost or stock is written. When unticked, every item needs an ERPNext Item made in ERPNext first, as before. |
| Editors Too | off | When ticked, a PIM Editor can have the PIM make the ERPNext Item as well, on the product's page and from a sheet, and need not wait for a PIM Manager. The product is still checked and approved by someone else. When unticked, only a PIM Manager can. |
| New Items Are Stock Items | on | When ticked, an Item made by the PIM keeps stock in ERPNext. Untick for services and other things that are not counted. The PIM never enters any stock itself. |
| Barcode on New Items | off | When ticked, a person can give the barcode of the pack when the PIM makes a new ERPNext Item, and the Item gets it. A barcode that another Item has is refused. Items that exist already are never changed. |
| Every Item Needs a Shop or Business Cost Centre | off | When ticked, ERPNext saves no Item, new or changed, unless one of its Item Defaults rows has a shop or business as Selling Cost Center: a cost centre of that row's company that is not a group and not the company's own default (which counts only for a company with no shops of its own). A switched-off Item can still be saved. Fill in the cost centres of the existing Items before ticking it. An Item the PIM makes gets the one chosen on its product, or on the product's family; without one, the PIM does not make it. |

## AccessLobby Settings (Commerce Bridge)

| Switch | Starts | What it says on the page |
|---|---|---|
| Let Staff Sign In with AccessLobby | off | Adds the button to the sign-in page. Passwords go on working. Taking the tick away ends every session that was opened with AccessLobby. |

## Bridge Alerts (Commerce Bridge)

| Switch | Starts | What it says on the page |
|---|---|---|
| Tell People When Something Needs Them | on | Every hour the store app counts what needs a person. When a count has gone up, people get a notification in the bell, top right: PIM Managers for every count, Sales Managers for store orders waiting for a person and payments to check. An email as well only when Also by Email is ticked. |
| Also by Email | off | Send the same alert by email to each person told, through the site's outgoing email account. Nothing is sent while the site has none; the bell still tells them. |

## Bridge Dispatch Settings (Commerce Bridge)

| Switch | Starts | What it says on the page |
|---|---|---|
| Use the Dispatch Board and the Rider Page | off | Off until ticked. Then the Dispatch Board lists the shop's packed orders and makes riders' runs, and a rider opens a run by its link. Nothing about an order changes until a person makes a run. |
| Plan Each Paid Order | off | Off until ticked. Then, when a Sales Order of the company below is submitted, a comment on it says where each line will come from: the shop's shelf, the business that supplies it for this order, a supplier who ships it direct, or a person to decide. Only a comment: no stock, order or price changes. |
| Say at the Till When an Order Waits for the Goods | off | Off until ticked. Then, before payment, the till names the goods of the sale that orders wait for, online orders not yet accepted included, when the shelf does not hold enough for both. The sale can go on. |
| Ask for the Customer's Delivery Code | off | Off until ticked. Then each order on a run gets a four-digit code, shown on the Dispatch Board for staff to give the customer, and the rider can mark a drop delivered only with that code. |
| Riders Collect Cash | off | Frank's choice; off until ticked. Then the rider page asks how much cash was collected at each drop, and a draft Payment Entry into the account below is made for a person to check. Contract riders hold no cash while this is off. |

## Bridge Picture Store (Commerce Bridge)

| Switch | Starts | What it says on the page |
|---|---|---|
| Copy Approved Pictures to This Store | off | When ticked, each picture and PDF of a product prepared for a shop is copied here, pictures in several sizes, and shops are given that address. Anyone may open a copied file. The originals stay private on this site. |
| Show the PIM's Main Picture on Items | off | Each Item of an approved product shows the product's shared main picture, on ERPNext's screens and at the till. A picture somebody uploaded on the Item stays. |
| Delete What Is No Longer Used | on | Once a day, copies that no product, Item or shop uses any more are deleted from the bucket. The originals in the PIM stay. |

## Bridge Store Connection (Commerce Bridge)

| Switch | Starts | What it says on the page |
|---|---|---|
| Sending to This Store Is Allowed | off | Only with a key made for Read and Write. Until this is ticked, nothing is sent to this store: changes for it wait on the send list. The store's External Instance has to be set to Live as well. |
| Read Orders Every Hour | off | Every hour, read the store's new and changed orders, as Bring in orders does, and make draft Sales Orders for those placed from the moment this was ticked. Needs the Company for Orders, the Warehouse for Order Lines and a day in Only Orders Placed From. Only reads from the store; nothing is submitted. |
| Read Orders Every Five Minutes | off | With Read Orders Every Hour ticked: read the store's orders every five minutes instead of every hour, so that web orders reach ERPNext sooner. Only reads from the store, as the hourly reading does. |
| Keep the Delivery Engine's Details | off | Off until ticked. Then each store order read from now on keeps what the CETECH Delivery Engine recorded at checkout: delivery or pickup, the delivery option, the area, the charge it quoted, the estimate, and whether it is cash on delivery. They are shown on the Store Order and written on its draft Sales Order as a comment, and the order's draft Delivery Note can be made from the Store Order by a Sales Manager or System Manager who also has ERPNext's Sales User or Stock User role (ERPNext lets only those make Delivery Notes). Only reads from the store. |
| Tell the Store When an Order Is Delivered | off | Off until ticked. Then, once the submitted Delivery Notes of a store order's Sales Order deliver all of it, the order's status at the store is changed to Completed, and nothing else about the order. WooCommerce then emails the customer its Completed order email. It goes on the send list, so it needs Sending to This Store Is Allowed and the store set to Live. For a Medusa store, each submitted Delivery Note is told instead, as a fulfilment of the order's lines it sent, at the stock location they were sold from, so that Medusa lets go of its reservation. |
| Tell the Store When an Order Ships and Arrives | off | Medusa stores only. Off until ticked, and only with Tell the Store When an Order Is Delivered ticked too. Then, when a person submits an ERPNext Shipment that names a Delivery Note of a store order, the store's fulfilment for it is marked shipped, with the Shipment's tracking number and tracking address; when the Shipment's Tracking Status becomes Delivered, or a Delivery Trip stop for the note is marked Visited, it is marked delivered. Medusa tells the customer each time. It goes on the send list, so it needs Sending to This Store Is Allowed and the store set to Live. |
| Tell the Delivery Engine How Deliveries Go | off | Off until ticked. For a WooCommerce shop with the Delivery Engine: a submitted Delivery Note makes the order's shipments processing; a submitted Shipment sets the carrier, tracking number and link, then dispatched; a submitted Delivery Trip makes them out for delivery; a stop marked Visited, or a Shipment's Tracking Status of Delivered, makes them delivered, with the rider's time. The engine emails the customer at each status it is set to email. It needs the engine's REST API on at the shop (package 1.0.0-m3.0-dev.9 or later) and a Read and Write key whose WordPress user has manage_shipments and update_shipment_status. It never changes the order's status, payment or totals. It goes on the send list, so it needs Sending to This Store Is Allowed and the store set to Live. |
| Make Draft Payment Entries for Paid Orders | off | Off by default. When a Sales Order made from a paid store order is submitted, a draft Payment Entry for what the store was paid is made against it, into the account chosen below for the order's payment method. A person checks it and submits it: nothing is submitted by the store app. Cash on delivery orders, refunded orders and orders whose payment needs checking get none. |
| Check Payments with Paystack | off | Off until ticked. Then every five minutes each new paid order is looked up at Paystack by its payment reference. If Paystack does not hold the payment, or took another amount, the order waits for a person. Nothing is changed at Paystack. Leave it off for a store paid into more than one Paystack account. |
| Send Products to This Store | off | Every hour, and with Send products now, put on the send list each product the PIM approved for the sales surfaces below that changed since its last sending: its words, pictures and variants, each variant's price from the store's price list, its company and its sales channels. A new product is made at the store; one the store has is changed, never deleted. A product that is open for changes in the PIM keeps the words and pictures it was last sent with, and still gets today's prices. Only while sending to this store is allowed. Nothing is changed in the PIM or ERPNext. |
| New Products Are Published at Once | off | Off: a product the store app makes at Medusa is a draft, and the shop's administrator publishes it there. On: it is made published. A product the store has keeps its status either way. |
| Send Packs of Several Units | off | Off: only single units are sent, and packs are counted as left out. On: a pack goes as a choice (Pack size) of the product its single unit is sold as, at the price of that many single units, and Medusa counts it from the unit's stock. Leave it off for now: a basket with a pack and its single unit could sell more than there is in stock, until the people who look after the Medusa server have changed that. |
| Send Categories | off | Off until ticked. Then each product sent goes in the store's own categories, which follow the PIM's: one the store lacks is made and customers can see it. Categories are never deleted. The store's key must be allowed to reach categories; if not, the product goes without them and its attempt says so. |
| Send Specifications, Search Words and Handling | off | Off until ticked. Then each product also carries, from the PIM's approved copy, its specifications, its search title and search description, and whether it is fragile, flammable, holds a battery or may be sent abroad. The shop shows and filters by them, and can keep goods a carrier refuses from being sent abroad. Untick it, and the store keeps what it last had. |
| Send Key Features | off | Off until ticked. Then each product also carries its key features from the PIM's approved copy, in the PIM's order and in each language that has them. Untick it, and the store keeps what it last had. |
| Send Product Page Details | off | Off until ticked. Then each product also carries, from the PIM's approved copy, its short description, model number, what it is used for and what each picture shows, and each choice its barcode and unit from ERPNext. The store keeps one barcode for one choice, so a barcode typed at the store is replaced. Untick it, and the store keeps what it last had. |
| Several Companies May Sell the Same Product | off | Off: a product listed for two companies is left out. On: the lines below say who sells it in each shop and currency. The seller of each order line follows them, and all its sellers share one stock figure. Tick it only after a trial on the staging store. |
| Send Tax Lines to This Store | off | Every hour, with Send tax lines now, and soon after a sales template is saved: tell the store, for each company of its stock locations, the tax lines of that company's sales template with the tax inside the price (VAT, NHIL, GETFund and their rates), or that it charges no tax when that template is switched off. The store shows them inside the price and keeps no rates of its own. Only while sending to this store is allowed. Nothing is changed in ERPNext. |
| Send the Day's Exchange Rate to This Store | off | Off until ticked. Then every hour, and soon after a Currency Exchange is saved: tell the store ERPNext's newest selling rate for each of its regions in another currency, such as dollars, with the day it is for. A person enters the rate each day under Currency Exchange. The shop may use it to charge a dollar order in cedis. |
| Send Packed Sizes and Weights | off | Off until ticked. Then each product and choice sent from then on carries the packed size and weight entered for it in the PIM, in the store's own units, over what the store holds. One nobody entered is left out and stays as it is at the store. The store may work out delivery charges from them, so check a few with whoever looks after the shop first. |
| Send Words for Places and for This Shop | off | Off: only the product's own text goes. On: each product sent from then on also carries its approved words for a country, region or city, and for this shop alone. Customers see them only when the shop has the helper file cetech-local-words.php (shop_helpers/README.md). A product already at the store gets them when Send to the store is pressed on it again. |
| Take Stopped Products off Sale | off | Off: a product marked Not Sold Online, Not Sold On, Discontinued or Archived in the PIM stays on sale at this store until a person hides it there. On: it is made private at the store, so customers no longer see it, within minutes. Nothing is deleted. To sell it again, publish it at the store. If more than 20 would go at once, none goes until a PIM Manager presses Take stopped products off sale now. |
| Compare Every Day | off | Once a day, read what the store changed since the last reading, and list for a person what differs. For a Medusa store: read its products and list each price, sales channel or text that is not what was sent, and each product customers cannot see. It only reads; the connection has to work. |
| Send Stock Figures to This Store | off | Every five minutes, and within about two minutes when stock moves or a sale is made, tell the store how many of each product can be sold: the stock on hand in the warehouses below, less what is promised to Sales Orders, less what is sold but not yet booked (web orders whose Sales Order is a draft or not made yet, and till sales not yet closed). Only for products the store has, and only while sending to this store is allowed. Nothing is changed in ERPNext. |
| Send Prices to This Store | off | Every hour, give each product the store has its normal price from the price list below (a pack costs its quantity times the item's price), and its sale price from the sale price list when one is chosen. A product with no price there keeps the store's price. Wholesale prices stay at the store. Only while sending to this store is allowed. Nothing is changed in ERPNext. |
| Send Group Prices to This Store | off | Every hour, each group's price from its price list goes to the store's products, under B2BKing's own price for that group. Only products the store already has, only a price that changed, never an empty price or nought. |
| Add VAT to Group Prices | off | Tick when the groups' price lists are written before VAT and the store shows prices with tax included. Each group price then goes with the company's VAT, NHIL and GETFund added (20% in Ghana), from the company's default sales template. When the company's VAT is switched off nothing is added. Unticked, the price goes as the list holds it. |
| Set Customers' Groups from the Store | off | When a draft Sales Order is made, the customer is put in the ERPNext Customer Group paired with their B2BKing group at the store. A Customer whose group a person chose in ERPNext is left as it is. |
| Send Trade Prices to This Store | off | Every hour, each group's prices go to the store as one price list for that group only, with VAT added where the list is before VAT, and its quantity prices. A group price above the price everyone pays, at the same quantity, is held back and listed below. A price removed in ERPNext is taken off at the store. |
| Put Trade Customers in Their Group at This Store | off | When a Customer's group in ERPNext is one of the trade groups, the customer is put in its customer group at the store, and taken out when it changes. Only for customers under Trade Customers: never found by email. |
| Receive Trade Account Requests from This Store | off | The shop sends a business's request for a trade account; it comes in as a Lead for the sales team, with a Trade Request beside it. |
| Send Sale Prices to This Store | off | Off until ticked. Every hour, the prices in the Price List for Sale Prices go to the store with their first and last day, for each shop that has Sale Prices ticked under Sales Channel for Each Medusa Sales Channel. The shop then shows the price before and the price now. A sale not below the normal price, or below the price floor, is left out and named here. To take the sales off the store, untick the shops' lines and leave this ticked until they have gone. |
| Remove Old Stock and Price Records | off | Each stock figure and price sent to this store leaves a record on the send list. When ticked, the store app removes the old ones every day. The newest of every product stays, and so does everything that is not finished, needs a person or was decided by one. Products, orders, messages and customers' details are never removed. |

## Delivery HQ Settings (Commerce Bridge)

| Switch | Starts | What it says on the page |
|---|---|---|
| Send to Delivery HQ | off | Off. Sending comes in a later version, once Delivery HQ exists; ticking this changes nothing yet. |
