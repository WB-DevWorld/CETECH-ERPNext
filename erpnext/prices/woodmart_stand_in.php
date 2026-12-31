<?php
/**
 * For try_charged_at_the_shop.php, loaded before WordPress starts (wp --require). WoodMart is paid and not on
 * the practice shop. This does what its Dynamic Discounts were seen to do on the staging shop on 27 December
 * 2026: a product gets its discount only the first time a page counts the basket, and its line another key.
 * It proves how charged_at_the_shop.php asks, and nothing about WoodMart itself.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

if ( ! class_exists( 'WP_CLI' ) || 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	return;
}
WP_CLI::add_wp_hook(
	'woocommerce_before_calculate_totals',
	function ( $cart ) {
		static $given = array();
		foreach ( $cart->cart_contents as $key => $line ) {
			$rule = (int) get_post_meta( $line['product_id'], '_cetech_sample_rule', true );
			if ( ! $rule || isset( $given[ $line['product_id'] ] ) ) {
				continue;
			}
			foreach ( get_post_meta( $rule, 'discount_rules', true ) as $step ) {
				$last = $step['_woodmart_discount_rules_to'];
				if ( $line['quantity'] < $step['_woodmart_discount_rules_from'] || ( '' !== $last && $line['quantity'] > $last ) ) {
					continue;
				}
				$given[ $line['product_id'] ] = true;
				$line['data']->set_price( (float) $line['data']->get_price() - (float) $step['_woodmart_discount_amount_value'] );
				unset( $cart->cart_contents[ $key ] );
				$cart->cart_contents[ $key . 'wd' ] = array( 'key' => $key . 'wd' ) + $line;
			}
		}
	}
);
