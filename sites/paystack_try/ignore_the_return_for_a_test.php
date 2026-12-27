<?php
/**
 * Plugin Name: Test only: ignore the customer's return from Paystack
 * Description: For three hours after this file was put here, a TEST copy of a shop does not listen when a customer comes back from Paystack. Only Paystack's own message can then mark an order paid, as when a customer closes the browser. Never on a shop that sells.
 *
 * Put it into wp-content/mu-plugins/ of the test copy, let a person pay one order with Paystack's test card, and
 * delete it. It does nothing where Paystack's plugin is not in test mode, and nothing once three hours have passed.
 * See README.md.
 */

defined( 'ABSPATH' ) || exit;

add_action(
	'woocommerce_api_request',
	static function ( $door ) {
		$paystack = (array) get_option( 'woocommerce_paystack_settings', array() );
		if ( 'wc_gateway_paystack' !== $door || 'yes' !== ( $paystack['testmode'] ?? '' ) || time() - filemtime( __FILE__ ) > 3 * HOUR_IN_SECONDS ) {
			return;
		}
		wp_die(
			'The payment is made. For this test the shop does not listen to your browser: it must hear of the payment from Paystack itself. You can close this page now.',
			'Test payment made',
			array( 'response' => 200 )
		);
	},
	0
);
