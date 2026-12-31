<?php
/**
 * One paid order on a TEST copy of a WooCommerce shop, with nobody at a browser: does the shop mark an order paid
 * from Paystack's own message alone, as when a customer closes the browser?
 *
 *   THIS_IS_A_PRACTICE_SHOP=yes wp eval-file paid_without_a_browser.php <number of a product> [alone|together]
 *
 * It makes one order with one piece, asks Paystack in its TEST mode to take the payment from Paystack's own test
 * number for MTN Mobile Money, and waits up to two minutes. Nothing here touches the order after that.
 *
 * alone     nobody comes back to the shop: only the message can mark the order paid.
 * together  the customer's return is played, through the plugin's own code, as soon as Paystack says "paid", so
 *           that it meets the message. Shows whether one piece leaves the stock once or twice.
 *
 * It refuses a shop whose Paystack plugin is not in test mode with a test key. The key is used and never shown.
 * See README.md.
 */

defined( 'WP_CLI' ) || exit;

if ( 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only for a test copy: it makes an order. Say so with THIS_IS_A_PRACTICE_SHOP=yes in front.' );
}
$cetech_way = $args[1] ?? 'alone';
$cetech_bag = wc_get_product( (int) ( $args[0] ?? 0 ) );
if ( ! $cetech_bag || ! in_array( $cetech_way, array( 'alone', 'together' ), true ) ) {
	WP_CLI::error( 'Give the number of one product that has stock and a price, and then alone or together.' );
}
$cetech_ways_to_pay = WC()->payment_gateways()->payment_gateways();
$cetech_paystack    = $cetech_ways_to_pay['paystack'] ?? null;
if ( ! $cetech_paystack || 'yes' !== $cetech_paystack->enabled || 'yes' !== $cetech_paystack->get_option( 'testmode' ) || 0 !== strpos( (string) $cetech_paystack->get_option( 'test_secret_key' ), 'sk_test_' ) ) {
	WP_CLI::error( "Paystack's plugin is not switched on in test mode with a test key. Nothing was done." );
}

/** What Paystack answers. Only its words are ever shown, never what was sent. */
function cetech_ask_paystack( $way, $address, $what = null ) {
	$key    = WC()->payment_gateways()->payment_gateways()['paystack']->get_option( 'test_secret_key' );
	$answer = wp_remote_request(
		'https://api.paystack.co/' . $address,
		array(
			'method'  => $way,
			'timeout' => 40,
			'headers' => array(
				'Authorization' => 'Bearer ' . $key,
				'Content-Type'  => 'application/json',
			),
			'body'    => null === $what ? null : wp_json_encode( $what ),
		)
	);
	if ( is_wp_error( $answer ) ) {
		return array( 'said' => $answer->get_error_message(), 'state' => '' );
	}
	$told = json_decode( wp_remote_retrieve_body( $answer ), true );
	return array(
		'said'  => wp_remote_retrieve_response_code( $answer ) . ' ' . ( $told['message'] ?? '' ) . ' ' . ( $told['data']['display_text'] ?? $told['data']['message'] ?? '' ),
		'state' => $told['data']['status'] ?? '',
	);
}

/** The order or product as the database holds it now, whoever changed it. */
function cetech_as_it_is( $read, $number ) {
	wp_cache_flush_runtime();
	return $read( $number );
}

$cetech_before = $cetech_bag->get_stock_quantity();
$cetech_order  = wc_create_order( array( 'status' => 'pending' ) );
$cetech_order->add_product( $cetech_bag, 1 );
$cetech_order->set_address(
	array(
		'first_name' => 'Test',
		'last_name'  => 'Without A Browser',
		'email'      => 'without.a.browser@example.com',
		'phone'      => '0551234987',
		'address_1'  => '1 Test Street',
		'city'       => 'Accra',
		'state'      => 'AA',
		'country'    => 'GH',
	)
);
$cetech_order->set_payment_method( $cetech_paystack );
$cetech_order->calculate_totals();
$cetech_id   = $cetech_order->get_id();
$cetech_name = $cetech_id . '_' . time();
$cetech_order->update_meta_data( '_paystack_txn_ref', $cetech_name ); // as the plugin does when it opens its window
$cetech_order->save();
WP_CLI::log( "Order $cetech_id, " . $cetech_order->get_total() . ' ' . $cetech_order->get_currency() . ", waiting for its payment $cetech_name. Stock: $cetech_before." );

$cetech_answer = cetech_ask_paystack(
	'POST',
	'charge',
	array(
		'email'        => $cetech_order->get_billing_email(),
		'amount'       => (string) round( 100 * $cetech_order->get_total() ),
		'currency'     => $cetech_order->get_currency(),
		'reference'    => $cetech_name,
		'mobile_money' => array(
			'phone'    => '0551234987',
			'provider' => 'mtn',
		),
	)
);
WP_CLI::log( 'Paystack: ' . trim( $cetech_answer['said'] ) . ' (' . $cetech_answer['state'] . ')' );
if ( ! in_array( $cetech_answer['state'], array( 'pay_offline', 'success', 'pending', 'ongoing' ), true ) ) {
	WP_CLI::error( "Paystack did not take it, so nothing is shown by this order. Cancel order $cetech_id at the shop." );
}

$cetech_start = time();
$cetech_back  = 'alone' === $cetech_way;
do {
	if ( ! $cetech_back && 'success' === cetech_ask_paystack( 'GET', 'transaction/verify/' . $cetech_name )['state'] ) {
		// The customer's return, in a WordPress of its own, as the shop's web server would start one.
		WP_CLI::launch_self( 'eval', array( "\$_REQUEST['reference'] = '$cetech_name'; do_action( 'woocommerce_api_request', 'wc_gateway_paystack' ); do_action( 'woocommerce_api_wc_gateway_paystack' );" ), array(), false, true );
		$cetech_back = true;
		WP_CLI::log( 'The customer came back ' . ( time() - $cetech_start ) . ' seconds after paying.' );
	}
	sleep( 'alone' === $cetech_way ? 3 : 1 );
	$cetech_order = cetech_as_it_is( 'wc_get_order', $cetech_id );
} while ( ( ! $cetech_back || in_array( $cetech_order->get_status(), array( 'pending', 'failed' ), true ) ) && time() - $cetech_start < 120 );
sleep( 5 ); // whatever comes second has its time

$cetech_order = cetech_as_it_is( 'wc_get_order', $cetech_id );
$cetech_after = cetech_as_it_is( 'wc_get_product', $cetech_bag->get_id() )->get_stock_quantity();
$cetech_notes = wp_list_pluck( wc_get_order_notes( array( 'order_id' => $cetech_id ) ), 'content' );
$cetech_noted = count( preg_grep( '/Payment via Paystack successful/', $cetech_notes ) );
$cetech_paid  = $cetech_order->get_date_paid();
WP_CLI::log( "Order $cetech_id: " . $cetech_order->get_status() . ', paid ' . ( $cetech_paid ? $cetech_paid->date( 'H:i:s' ) : 'never' ) . ', reference ' . $cetech_order->get_transaction_id() . ". Stock $cetech_before to $cetech_after. The payment is noted $cetech_noted time(s)." );
$cetech_right = in_array( $cetech_order->get_status(), array( 'processing', 'completed' ), true ) && $cetech_paid && $cetech_order->get_transaction_id() === $cetech_name;
if ( ! $cetech_right ) {
	WP_CLI::error( "NOT PAID at the shop. Paystack says: " . cetech_ask_paystack( 'GET', 'transaction/verify/' . $cetech_name )['state'] . '. If Paystack says success, its message did not do its work: look at the address in Paystack and at the log of the plugin (WooCommerce > Status > Logs, paystack).' );
}
if ( 1 !== $cetech_noted || ( null !== $cetech_before && 1 !== (int) ( $cetech_before - $cetech_after ) ) ) {
	WP_CLI::error( 'Paid, but not counted once.' );
}
WP_CLI::success( 'alone' === $cetech_way ? "Paid by Paystack's message alone, and counted once." : 'Paid and counted once, with the message and the return.' );
