<?php
/**
 * Plugin Name: Practice system only
 * Description: Lets this practice shop fetch pictures from, and send its messages to, the practice ERPNext on the
 * same machine. WordPress refuses addresses inside a private network and certificates it does not know; a real
 * shop reaches a real site over the public internet and needs none of this. Never put this file on a real shop.
 */
add_filter( 'http_request_host_is_external', function ( $external, $host ) {
	return 'erp.woo.test' === $host ? true : $external;
}, 10, 2 );
add_filter( 'http_request_args', function ( $args, $url ) {
	if ( 0 === strpos( $url, 'https://erp.woo.test/' ) ) {
		$args['sslcertificates'] = '/tls/ca.crt';
	}
	return $args;
}, 10, 2 );

// The shop "is down" for some seconds when a journey asks for it: every answer of its WooCommerce API is then
// 503, as from a shop whose server is being restarted. It comes back by itself.
add_action( 'rest_api_init', function () {
	register_rest_route( 'wc-practice/v1', '/down', array(
		'methods'             => 'POST',
		'permission_callback' => function () {
			return current_user_can( 'manage_woocommerce' );
		},
		'callback'            => function ( $request ) {
			$seconds = min( 60, max( 1, (int) $request['seconds'] ) );
			update_option( 'practice_down_until', time() + $seconds, false );
			return array( 'down_for' => $seconds );
		},
	) );
} );
// A payment method whose money a person confirms (Mobile Money by hand) has a page for the shop's staff,
// and that page tells WooCommerce "the payment is complete", with the reference the shop keeps for the money.
// WooCommerce's own API cannot say that for an order that is on hold, so a journey asks for it here.
add_action( 'rest_api_init', function () {
	register_rest_route( 'wc-practice/v1', '/money-seen', array(
		'methods'             => 'POST',
		'permission_callback' => function () {
			return current_user_can( 'manage_woocommerce' );
		},
		'callback'            => function ( $request ) {
			$order = wc_get_order( (int) $request['order'] );
			if ( ! $order ) {
				return new WP_Error( 'practice_no_order', 'No such order.', array( 'status' => 404 ) );
			}
			$done = $order->payment_complete( sanitize_text_field( (string) $request['reference'] ) );
			return array( 'done' => (bool) $done, 'status' => $order->get_status() );
		},
	) );
} );
// Paystack is never asked. When the shop holds Paystack's own plugin (paystack.zip), every request the plugin
// makes to Paystack's address is answered here, from what a journey says Paystack holds. The plugin itself is the
// real one and does all the rest: the reference, the check of the payment, the order's state and its notes.
function practice_paystack_says( $code, $data, $message = '' ) {
	return array(
		'headers'  => array(),
		'body'     => wp_json_encode( array( 'status' => 200 === $code, 'message' => $message, 'data' => $data ) ),
		'response' => array( 'code' => $code, 'message' => '' ),
		'cookies'  => array(),
		'filename' => null,
	);
}
add_filter( 'pre_http_request', function ( $answer, $args, $url ) {
	if ( 'api.paystack.co' !== wp_parse_url( $url, PHP_URL_HOST ) ) {
		return $answer;
	}
	$held = (array) get_option( 'practice_paystack', array() );
	$path = trim( (string) wp_parse_url( $url, PHP_URL_PATH ), '/' );
	if ( 'transaction/initialize' === $path ) {
		$asked = json_decode( $args['body'], true );
		$name  = $asked['reference'];
		$held[ $name ] = array(
			'reference'        => $name,
			'status'           => 'abandoned',
			'amount'           => (int) $asked['amount'],
			'requested_amount' => (int) $asked['amount'],
			'currency'         => $asked['currency'],
			'domain'           => 'test',
		);
		update_option( 'practice_paystack', $held, false );
		return practice_paystack_says( 200, array( 'reference' => $name, 'authorization_url' => 'https://paystack.practice.invalid/' . $name ) );
	}
	if ( 'charge' === $path ) { // sites/paystack_try: taken from a phone, with nobody at a browser
		$asked = json_decode( $args['body'], true );
		$name  = $asked['reference'];
		$held[ $name ] = array(
			'reference' => $name,
			'status'    => 'success',
			'amount'    => (int) $asked['amount'],
			'currency'  => $asked['currency'],
			'domain'    => 'test',
		);
		update_option( 'practice_paystack', $held, false );
		return practice_paystack_says( 200, array( 'reference' => $name, 'status' => 'pay_offline', 'display_text' => 'Please approve it on the phone.' ), 'Charge attempted' );
	}
	$name = rawurldecode( substr( $path, strlen( 'transaction/verify/' ) ) );
	if ( 0 === strpos( $path, 'transaction/verify/' ) && isset( $held[ $name ] ) ) {
		// The customer's return and Paystack's message in the same second: both get their answer at the same moment.
		$wait = (float) get_option( 'practice_paystack_together', 0 ) - microtime( true );
		if ( $wait > 0 ) {
			usleep( (int) ( min( 5, $wait ) * 1000000 ) );
		}
		return practice_paystack_says( 200, $held[ $name ] );
	}
	return practice_paystack_says( 400, null, 'Transaction reference not found.' );
}, 10, 3 );
// What a journey says happened at Paystack: the customer paid, paid less, or was refused.
add_action( 'rest_api_init', function () {
	register_rest_route( 'wc-practice/v1', '/paystack', array(
		'methods'             => 'GET',
		'permission_callback' => function () {
			return current_user_can( 'manage_woocommerce' );
		},
		'callback'            => function () {
			return array( 'one_at_a_time' => function_exists( 'cetech_one_payment_at_a_time' ) );
		},
	) );
	register_rest_route( 'wc-practice/v1', '/paystack', array(
		'methods'             => 'POST',
		'permission_callback' => function () {
			return current_user_can( 'manage_woocommerce' );
		},
		'callback'            => function ( $request ) {
			$held = (array) get_option( 'practice_paystack', array() );
			$name = (string) $request['reference'];
			if ( ! isset( $held[ $name ] ) ) {
				return new WP_Error( 'practice_no_payment', 'The shop never opened a payment with this reference.', array( 'status' => 404 ) );
			}
			foreach ( array( 'status', 'amount', 'currency' ) as $what ) {
				if ( null !== $request[ $what ] ) {
					$held[ $name ][ $what ] = 'amount' === $what ? (int) $request[ $what ] : (string) $request[ $what ];
				}
			}
			update_option( 'practice_paystack', $held, false );
			if ( $request['together'] ) {
				update_option( 'practice_paystack_together', microtime( true ) + min( 5, (float) $request['together'] ), false );
			}
			return $held[ $name ];
		},
	) );
} );
add_filter( 'rest_pre_dispatch', function ( $result, $server, $request ) {
	if ( time() < (int) get_option( 'practice_down_until' ) && 0 === strpos( $request->get_route(), '/wc/v3/' ) ) {
		return new WP_Error( 'practice_down', 'The practice shop is down for a moment.', array( 'status' => 503 ) );
	}
	return $result;
}, 10, 3 );

// A real shop's visitors keep its background queue moving, and WooCommerce sends its messages (webhooks) from
// that queue. The practice shop has no visitors, so a journey asks for the queue to be run. The messages are not
// sent "at once" instead (woocommerce_webhook_deliver_async): inside a checkout request WooCommerce loads only
// the checkout's own API, cannot read the order for the message, and sends its own error in place of the order.
function practice_run_queue() {
	$ran = class_exists( 'ActionScheduler' ) ? ActionScheduler::runner()->run() : 0;
	wp_die( (string) $ran );
}
add_action( 'wp_ajax_nopriv_practice_run_queue', 'practice_run_queue' );
add_action( 'wp_ajax_practice_run_queue', 'practice_run_queue' );
