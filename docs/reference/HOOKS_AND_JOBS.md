# Hooks and scheduled jobs

<!-- Made by scripts/make_reference.py. Do not edit by hand. -->

Read from the code of `cetech_pim` 0.34.0 at `d9423ae9`; `cetech_commerce_bridge` 0.28.0 at `56790b19`. This is what `main` holds, which can be newer than what a site runs.

Every place where the two apps take part in what Frappe and ERPNext do, from each app's `hooks.py`. Upstream code is never changed; this is the full list of how its behaviour differs here. A job that runs is not a job that acts: most first ask whether a person has switched the work on.

## PIM: scheduled jobs

| When | Job |
|---|---|
| cron `*/5 * * * *` | `cetech_pim.services.ai.waiting.carry_on` |
| cron `30 7 * * *` | `cetech_pim.services.review_notices.daily_summary` |
| daily | `cetech_pim.services.use_counts.note_switches` |

## PIM: what happens when an ERPNext or app record changes

| Record type | Event | Runs |
|---|---|---|
| User | validate | `cetech_pim.permissions.pim_home_for_catalogue_staff` |
| File | before_validate | `cetech_pim.services.private_papers.keep_file_private` |
| UOM | on_trash | `cetech_pim.services.name_translations.delete_unit_translations` |
| Item | before_rename | `cetech_pim.services.items.refuse_rename_of_linked_item` |
| Item | validate | `cetech_pim.services.item_cost_centre.check_item_cost_centre` |
| Item | on_update | `cetech_pim.itemproduct_pricing.engine.item_changed` |
| Item | on_trash | `cetech_pim.itemproduct_pricing.engine.item_trashed` |
| Item Price | validate | `cetech_pim.itemproduct_pricing.engine.check_item_price` |
| Quotation | validate | `cetech_pim.itemproduct_pricing.engine.check_sales_document` |
| Sales Order | validate | `cetech_pim.itemproduct_pricing.engine.check_sales_document` |
| Sales Invoice | validate | `cetech_pim.itemproduct_pricing.engine.check_sales_document` |
| POS Invoice | validate | `cetech_pim.itemproduct_pricing.engine.check_sales_document` |
| Purchase Receipt | on_submit | `cetech_pim.itemproduct_pricing.purchases.receipt_submitted` |
| Purchase Receipt | on_cancel | `cetech_pim.itemproduct_pricing.purchases.receipt_cancelled` |
| Purchase Invoice | on_submit | `cetech_pim.itemproduct_pricing.purchases.receipt_submitted` |
| Purchase Invoice | on_cancel | `cetech_pim.itemproduct_pricing.purchases.receipt_cancelled` |
| Landed Cost Voucher | on_submit | `cetech_pim.itemproduct_pricing.purchases.landed_cost_voucher_changed` |
| Landed Cost Voucher | on_cancel | `cetech_pim.itemproduct_pricing.purchases.landed_cost_voucher_changed` |

## PIM: routes and rights changed

| Kind | On | Becomes |
|---|---|---|
| override_whitelisted_methods | erpnext.stock.utils.get_incoming_rate | `cetech_pim.permissions.get_incoming_rate` |
| override_whitelisted_methods | erpnext.stock.doctype.stock_entry.stock_entry.get_warehouse_details | `cetech_pim.permissions.get_warehouse_details` |
| override_whitelisted_methods | erpnext.stock.get_item_details.get_bin_details | `cetech_pim.permissions.get_bin_details` |
| override_whitelisted_methods | frappe.desk.form.linked_with.get_linked_docs_to_delete | `cetech_pim.services.deleting.get_linked_docs_to_delete` |
| override_whitelisted_methods | frappe.desk.form.linked_with.delete_all_linked_docs | `cetech_pim.services.deleting.delete_all_linked_docs` |
| permission_query_conditions | Item | `cetech_pim.permissions.item_query_conditions` |
| has_permission | Item | `cetech_pim.permissions.item_has_permission` |
| has_permission | File | `cetech_pim.services.media.file_has_permission` |
| on_login | every sign-in | `cetech_pim.permissions.land_on_pim_after_sign_in` |

## Commerce Bridge: scheduled jobs

| When | Job |
|---|---|
| cron `* * * * *` | `cetech_commerce_bridge.woocommerce.stock.queue_changed_items` |
| cron `* * * * *` | `cetech_commerce_bridge.sending.worker.process_due` |
| cron `* * * * *` | `cetech_commerce_bridge.receiving.worker.process_due` |
| cron `*/5 * * * *` | `cetech_commerce_bridge.woocommerce.stock.queue_due_stores` |
| cron `*/5 * * * *` | `cetech_commerce_bridge.woocommerce.orders.read_frequent_stores` |
| cron `*/5 * * * *` | `cetech_commerce_bridge.medusa.orders.read_frequent_stores` |
| cron `*/5 * * * *` | `cetech_commerce_bridge.paystack.check.queue_due_stores` |
| cron `*/5 * * * *` | `cetech_commerce_bridge.picture_store.copies.queue_waiting` |
| hourly | `cetech_commerce_bridge.monitoring.check` |
| hourly | `cetech_commerce_bridge.woocommerce.stock.refresh_due_stores` |
| hourly | `cetech_commerce_bridge.woocommerce.prices.queue_due_stores` |
| hourly | `cetech_commerce_bridge.woocommerce.stops.queue_due_stores` |
| hourly | `cetech_commerce_bridge.woocommerce.b2bking.queue_due_stores` |
| hourly | `cetech_commerce_bridge.woocommerce.orders.read_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.stock.queue_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.orders.read_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.products.queue_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.tax_lines.queue_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.exchange_rate.queue_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.sale_prices.queue_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.trade_prices.queue_due_stores` |
| hourly | `cetech_commerce_bridge.medusa.trade_customers.queue_due_stores` |
| daily | `cetech_commerce_bridge.picture_store.items.queue_items` |
| daily | `cetech_commerce_bridge.picture_store.cleaning.queue_clean_up` |
| daily | `cetech_commerce_bridge.old_send_records.queue_due_stores` |
| daily | `cetech_commerce_bridge.woocommerce.comparison.compare_due_stores` |
| daily | `cetech_commerce_bridge.medusa.comparison.compare_due_stores` |

## Commerce Bridge: what happens when an ERPNext or app record changes

| Record type | Event | Runs |
|---|---|---|
| PIM Settings | on_update | `cetech_commerce_bridge.install.ensure_locale_default` |
| PIM Product Model | on_trash | `cetech_commerce_bridge.woocommerce.intake.forget_suggestions_of` |
| PIM Product Model | on_update | `cetech_commerce_bridge.woocommerce.stops.on_product_saved` |
| PIM Product Model | on_update | `cetech_commerce_bridge.medusa.stops.on_product_saved` |
| Delivery Note | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Delivery Note | on_submit | `cetech_commerce_bridge.woocommerce.order_progress.on_delivery_note_submit` |
| Delivery Note | on_submit | `cetech_commerce_bridge.woocommerce.engine_progress.on_delivery_note_submit` |
| Delivery Note | on_cancel | `cetech_commerce_bridge.woocommerce.order_progress.on_delivery_note_cancel` |
| Delivery Note | on_trash | `cetech_commerce_bridge.woocommerce.delivery.forget_delivery_note` |
| Stock Ledger Entry | on_submit | `cetech_commerce_bridge.woocommerce.stock.on_stock_ledger_entry` |
| Sales Order | on_update | `cetech_commerce_bridge.woocommerce.stock.on_selling_document` |
| Sales Order | on_cancel | `cetech_commerce_bridge.woocommerce.stock.on_selling_document` |
| Sales Order | on_trash | `cetech_commerce_bridge.woocommerce.stock.on_selling_document` |
| Sales Order | on_submit | `cetech_commerce_bridge.woocommerce.stock.on_selling_document` |
| Sales Order | on_submit | `cetech_commerce_bridge.payments.on_sales_order_submit` |
| Sales Order | on_submit | `cetech_commerce_bridge.supply_orders.on_sales_order_submit` |
| Sales Order | on_submit | `cetech_commerce_bridge.dispatch.router.on_sales_order_submit` |
| Sales Order | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Sales Order | before_validate | `cetech_commerce_bridge.internal_rounding.exact_between_own_companies` |
| Shipment | on_submit | `cetech_commerce_bridge.medusa.shipping_news.on_shipment_submit` |
| Shipment | on_submit | `cetech_commerce_bridge.woocommerce.engine_progress.on_shipment_submit` |
| Shipment | on_update_after_submit | `cetech_commerce_bridge.medusa.shipping_news.on_shipment_update` |
| Shipment | on_update_after_submit | `cetech_commerce_bridge.woocommerce.engine_progress.on_shipment_update` |
| Delivery Trip | on_submit | `cetech_commerce_bridge.medusa.shipping_news.on_delivery_trip_update` |
| Delivery Trip | on_submit | `cetech_commerce_bridge.woocommerce.engine_progress.on_delivery_trip_update` |
| Delivery Trip | on_update_after_submit | `cetech_commerce_bridge.medusa.shipping_news.on_delivery_trip_update` |
| Delivery Trip | on_update_after_submit | `cetech_commerce_bridge.woocommerce.engine_progress.on_delivery_trip_update` |
| Payment Entry | on_trash | `cetech_commerce_bridge.payments.forget_payment_entry` |
| Payment Entry | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Journal Entry | on_trash | `cetech_commerce_bridge.medusa.shared_payments.forget_owed_entry` |
| POS Invoice | on_submit | `cetech_commerce_bridge.woocommerce.stock.on_selling_document` |
| POS Invoice | on_cancel | `cetech_commerce_bridge.woocommerce.stock.on_selling_document` |
| POS Invoice | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| POS Invoice | validate | `cetech_commerce_bridge.till_warning.on_till_sale` |
| Purchase Receipt | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Purchase Order | before_validate | `cetech_commerce_bridge.internal_rounding.exact_between_own_companies` |
| Purchase Order | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Purchase Invoice | before_validate | `cetech_commerce_bridge.internal_rounding.exact_between_own_companies` |
| Purchase Invoice | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Bridge Store Order | on_update | `cetech_commerce_bridge.woocommerce.stock.on_store_order` |
| Sales Invoice | before_validate | `cetech_commerce_bridge.internal_rounding.exact_between_own_companies` |
| Sales Invoice | validate | `cetech_commerce_bridge.tills.refuse_desk_invoice_for_cashier` |
| Sales Invoice | validate | `cetech_commerce_bridge.order_tags.fill_platform` |
| Sales Invoice | validate | `cetech_commerce_bridge.till_warning.on_till_sale` |
| Sales Taxes and Charges Template | on_update | `cetech_commerce_bridge.medusa.tax_lines.on_template_change` |
| Currency Exchange | on_update | `cetech_commerce_bridge.medusa.exchange_rate.on_rate_change` |
| Customer | on_update | `cetech_commerce_bridge.medusa.trade_customers.on_customer_change` |

## Commerce Bridge: routes and rights changed

| Kind | On | Becomes |
|---|---|---|
| permission_query_conditions | PIM WooCommerce Plan Snapshot | `cetech_commerce_bridge.woocommerce.plan_snapshots.get_permission_query_conditions` |
| has_permission | PIM WooCommerce Plan Snapshot | `cetech_commerce_bridge.woocommerce.plan_snapshots.has_permission` |
| page_renderer | every page | `cetech_commerce_bridge.woocommerce.picture_links.PictureLink` |
| page_renderer | every page | `cetech_commerce_bridge.signin.pages.SignInPage` |
