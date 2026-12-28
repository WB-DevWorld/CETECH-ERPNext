<?php
/**
 * Tries card_messages.php on a practice shop, never on a real one. Paystack's half is stood in: its list of
 * addresses, and a ping that it signs and sends to the shop over the web. The shop, the plugin and the plugin's
 * own check of the signature are the real ones. Puts the shop's settings back at the end.
 *
 *   wp eval-file try.php
 */

defined( 'ABSPATH' ) || exit;

if ( ! str_ends_with( (string) wp_parse_url( home_url(), PHP_URL_HOST ), '.localhost' ) && 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only for a practice shop.' );
}
define( 'CETECH_CARD_MESSAGES_TRY', true );
require_once __DIR__ . '/card_messages.php';

$wrong = 0;
$check = function ( $said, $true ) use ( &$wrong ) {
	WP_CLI::log( ( $true ? 'ok    ' : 'WRONG ' ) . $said );
	$wrong += $true ? 0 : 1;
};
$run   = function ( $word ) {
	try {
		list( $lines, $passed ) = cetech_card_messages( $word );
		return (object) array( 'passed' => $passed, 'stopped' => false, 'text' => implode( "\n", $lines ) );
	} catch ( RuntimeException $e ) {
		return (object) array( 'passed' => false, 'stopped' => true, 'text' => $e->getMessage() );
	}
};
$option = 'woocommerce_paystack_settings';
$times  = array( 'woo_paystack_webhook_verified_at_live', 'woo_paystack_webhook_verified_at_test' );
$found  = get_option( $option, null );
$noted  = array_map( fn( $name ) => get_option( $name, null ), $times );
$key    = 'sk_live_' . wp_generate_password( 32, false );
$secret = 'whsec_' . wp_generate_password( 32, false );
$put    = fn( $changes ) => update_option( $option, array_merge( (array) $found, array( 'enabled' => 'no', 'testmode' => 'no', 'live_secret_key' => $key, 'live_webhook_signing_secret' => $secret ), $changes ) );
$orders = fn() => (int) wc_get_orders( array( 'limit' => 1, 'paginate' => true ) )->total;

// What Paystack holds and does here. A journey's own stand-in answers the same address, so this one comes after it.
$held   = (object) array( 'code' => 200, 'list' => array(), 'signs_with' => $secret, 'old_key' => $key, 'pings' => 0, 'asked_with' => '' );
$answer = fn( $code, $body ) => array( 'headers' => array(), 'body' => wp_json_encode( $body ), 'response' => array( 'code' => $code, 'message' => '' ), 'cookies' => array(), 'filename' => null );
$line   = fn( $code, $address, $on = true ) => array( 'webhook_url_code' => $code, 'name' => 'A shop', 'webhook_url' => $address, 'enabled' => $on, 'event_count' => 2 );
add_filter( 'pre_http_request', function ( $before, $args, $url ) use ( $held, $answer ) {
	if ( 'api.paystack.co' !== wp_parse_url( $url, PHP_URL_HOST ) ) {
		return $before;
	}
	$held->asked_with = $args['headers']['Authorization'];
	if ( 200 !== $held->code ) {
		return $answer( $held->code, array( 'status' => false, 'message' => 'No' ) );
	}
	if ( 'GET' === $args['method'] ) {
		// One address on each page, so that reading on is tried too.
		parse_str( (string) wp_parse_url( $url, PHP_URL_QUERY ), $asked );
		$at = (int) ( $asked['next'] ?? 0 );
		return $answer( 200, array( 'status' => true, 'data' => array_slice( $held->list, $at, 1 ), 'meta' => array( 'next' => $at + 1 < count( $held->list ) ? (string) ( $at + 1 ) : null ) ) );
	}
	++$held->pings;
	$code = explode( '/', wp_parse_url( $url, PHP_URL_PATH ) )[4];
	$to   = current( array_filter( $held->list, fn( $one ) => $code === $one['webhook_url_code'] ) )['webhook_url'];
	$body = '{"event":"ping","data":{"domain":"live"}}';
	$time = time();
	$sent = wp_remote_post( $to, array( 'body' => $body, 'headers' => array( 'Content-Type' => 'application/json', 'Paystack-Signature' => "t=$time,v1=whk_try:" . hash_hmac( 'sha512', "$time.$body", $held->signs_with ), 'X-Paystack-Signature' => hash_hmac( 'sha512', $body, $held->old_key ) ) ) );
	$said = is_wp_error( $sent ) ? null : (int) wp_remote_retrieve_response_code( $sent );
	return $answer( 200, array( 'status' => true, 'message' => 'Ping sent', 'data' => array( 'ok' => null !== $said && $said < 300, 'http_status' => $said, 'latency_ms' => 12 ) ) );
}, 20, 3 );
// This practice shop's certificate is its own.
add_filter( 'http_request_args', function ( $args, $url ) {
	if ( wp_parse_url( home_url(), PHP_URL_HOST ) === strtolower( (string) wp_parse_url( $url, PHP_URL_HOST ) ) ) {
		$args['sslcertificates'] = file_exists( '/tls/ca.crt' ) ? '/tls/ca.crt' : $args['sslcertificates'];
	}
	return $args;
}, 20, 2 );

try {
	array_map( 'delete_option', $times );
	$put( array() );
	$mine       = WC()->api_request_url( 'Tbz_WC_Paystack_Webhook' );
	$other      = $line( 'WHE_other', 'https://another-shop.example/hooks/paystack' );
	$held->list = array( $other, $line( 'WHE_mine', $mine ) );
	$before     = $orders();
	$all        = '';

	$said = $run( 'look' );
	$all .= $said->text;
	$check( 'look says live, hidden from customers, nothing seen yet, and asks nobody', $said->passed && str_contains( $said->text, 'Mode: live' ) && str_contains( $said->text, 'card choice: no' ) && str_contains( $said->text, 'none yet' ) && '' === $held->asked_with );

	$held->signs_with = 'whsec_somebody_else';
	$said             = $run( 'ping' );
	$all             .= $said->text;
	$check( 'a ping signed with another secret does not pass', ! $said->passed && str_contains( $said->text, 'answered 401 in' ) && str_contains( $said->text, 'NOT PASSED' ) && str_contains( $said->text, 'compare the signing secret' ) );
	$held->signs_with = $secret;

	$said = $run( 'ping' );
	$all .= $said->text;
	$check( "Paystack's ping passes, with the card choice hidden", $said->passed && str_contains( $said->text, 'answered 200 in' ) && str_contains( $said->text, 'yes, at' ) && str_contains( $said->text, 'PASSED' ) );
	$check( 'a message without a signature is refused', str_contains( $said->text, 'answered 401, refused as it must be' ) );
	$check( 'the other shop on the account is counted, not named', str_contains( $said->text, 'list: 1.' ) && ! str_contains( $said->text, 'another-shop' ) );

	$held->list = array( $line( 'WHE_mine', strtoupper( substr( $mine, 0, 12 ) ) . rtrim( substr( $mine, 12 ), '/' ) ), $other );
	$said       = $run( 'ping' );
	$all       .= $said->text;
	$check( 'the address in capitals and without its last slash is found', $said->passed );

	// A shop that holds the secret key alone: Paystack signs with it in an older header too.
	$put( array( 'live_webhook_signing_secret' => '' ) );
	$said = $run( 'ping' );
	$all .= $said->text;
	$check( 'with the secret key alone it passes, because a stranger got 401', $said->passed && str_contains( $said->text, 'writes down no time' ) );
	$held->old_key = 'sk_live_another';
	$said          = $run( 'ping' );
	$all          .= $said->text;
	$check( 'and does not pass when Paystack signs with another key', ! $said->passed && str_contains( $said->text, 'compare the secret key' ) );
	$held->old_key = $key;
	$put( array() );

	$pings = $held->pings;
	foreach ( array(
		'the address missing at Paystack'      => array( array( $other ), array(), 200, 'is not in Paystack' ),
		'the address switched off at Paystack' => array( array( $line( 'WHE_mine', $mine, false ) ), array(), 200, 'switched off there' ),
		'no key typed'                         => array( array( $other ), array( 'live_secret_key' => '' ), 200, 'Type the secret key' ),
		'a restricted key, no signing secret'  => array( array( $other ), array( 'live_secret_key' => 'rk_live_try', 'live_webhook_signing_secret' => '' ), 200, 'type the signing secret' ),
		'a key Paystack does not know'         => array( array( $other ), array(), 401, 'does not know this key' ),
		'a key without the right to ping'      => array( array( $other ), array(), 403, 'webhooks:write' ),
	) as $what => list( $list, $changes, $code, $words ) ) {
		$held->list = $list;
		$held->code = $code;
		$put( $changes );
		$said = $run( 'ping' );
		$all .= $said->text;
		$check( "$what: stops and says why", $said->stopped && str_contains( $said->text, $words ) );
	}
	$check( 'none of these sent a ping', $pings === $held->pings );
	$check( 'another word is refused', $run( 'on' )->stopped );
	$check( 'no key and no signing secret in anything it said', ! str_contains( $all, $key ) && ! str_contains( $all, $secret ) && ! str_contains( $all, substr( $key, 8, 12 ) ) );
	$check( 'no order was made', $before === $orders() );
	$held->code = 200;
	$held->list = array( $line( 'WHE_mine', $mine ) );
	$put( array( 'enabled' => 'no' ) );
	$kept = get_option( $option );
	$run( 'ping' );
	wp_cache_flush();
	$check( "the plugin's settings are untouched", get_option( $option ) === $kept );
} finally {
	null === $found ? delete_option( $option ) : update_option( $option, $found );
	foreach ( $times as $at => $name ) {
		null === $noted[ $at ] ? delete_option( $name ) : update_option( $name, $noted[ $at ], false );
	}
}
$check( "the practice shop's own settings are back", get_option( $option, null ) === $found );
$wrong ? WP_CLI::error( "$wrong wrong." ) : WP_CLI::success( 'Everything as it should be.' );
