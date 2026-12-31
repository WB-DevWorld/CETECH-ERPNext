<?php
/**
 * Tries manual_mobile_money.php on a practice shop, never on a real one: every word and its way back, what it
 * refuses, and one order as a customer's checkout books it. Puts the shop's settings back at the end.
 *
 *   wp eval-file try.php <a folder it may write in>
 */

defined( 'ABSPATH' ) || exit;

$folder = rtrim( $args[0] ?? '/tmp', '/' );
if ( ! str_ends_with( (string) wp_parse_url( home_url(), PHP_URL_HOST ), '.localhost' ) && 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only for a practice shop.' );
}
$wrong = 0;
$check = function ( $said, $true ) use ( &$wrong ) {
	WP_CLI::log( ( $true ? 'ok    ' : 'WRONG ' ) . $said );
	$wrong += $true ? 0 : 1;
};
// Each word in a process of its own, as a person runs it.
$run = function ( ...$words ) {
	$line = 'eval-file ' . implode( ' ', array_map( 'escapeshellarg', array_merge( array( __DIR__ . '/manual_mobile_money.php' ), $words ) ) );
	$said = WP_CLI::runcommand( $line, array( 'launch' => true, 'return' => 'all', 'exit_error' => false ) );
	wp_cache_flush();
	return (object) array( 'fine' => 0 === $said->return_code, 'text' => $said->stdout . $said->stderr );
};
$settings = fn( $option ) => get_option( $option, null );
$put      = function ( $option, $value ) {
	null === $value ? delete_option( $option ) : update_option( $option, $value );
};
$method   = 'woocommerce_bacs_settings';
$accounts = 'woocommerce_bacs_accounts';
$found    = array( $method => $settings( $method ), $accounts => $settings( $accounts ) );
$file     = "$folder/manual_mobile_money_try.json";
@unlink( $file ); // phpcs:ignore

try {
	$old_account = array( array( 'account_name' => 'Old', 'account_number' => '123', 'bank_name' => 'Old Bank', 'sort_code' => '', 'iban' => '', 'bic' => '' ) );
	$old         = array( 'enabled' => 'no', 'title' => 'Bank', 'description' => 'Old words', 'instructions' => 'Old steps' );
	$put( $method, $old );
	$put( $accounts, $old_account );

	$said = $run( 'look' );
	$check( 'look says that it is off, and changes nothing', $said->fine && str_contains( $said->text, 'method: off' ) && $settings( $method ) === $old );
	foreach ( array( array( '' ), array( $file ), array( $file, '024000000', 'Shop' ), array( $file, '0240000000' ), array( $file, '0240000000', ' ' ) ) as $words ) {
		$said = $run( 'on', ...$words );
		$check( 'on refuses "' . implode( ' ', $words ) . '" and changes nothing', ! $said->fine && $settings( $method ) === $old && ! file_exists( $file ) );
	}

	$cash = $settings( 'woocommerce_cod_settings' );
	$put( 'woocommerce_cod_settings', array_merge( (array) $cash, array( 'enabled' => 'yes', 'title' => 'MoMo on delivery' ) ) );
	$said = $run( 'on', $file, '0240000000', 'Practice Shop' );
	$put( 'woocommerce_cod_settings', $cash );
	$check( 'on refuses beside another way of paying by Mobile Money', ! $said->fine && $settings( $method ) === $old && ! file_exists( $file ) );

	$said = $run( 'on', $file, '024 000 0000', 'Practice Shop' );
	$now  = $settings( $method );
	$check( 'on switches it on with the number and the name', $said->fine && 'yes' === $now['enabled'] && 'Mobile Money' === $now['title'] && str_contains( $now['instructions'], "Number: 0240000000\nName: Practice Shop\n" ) );
	$check( 'the old bank account is not shown', array() === $settings( $accounts ) );
	$check( 'the way back is in the file', file_exists( $file ) && $old == json_decode( file_get_contents( $file ), true )['before'][ $method ] ); // phpcs:ignore
	$check( 'on a second time is refused', ! $run( 'on', "$file.2", '0240000000', 'Practice Shop' )->fine && ! file_exists( "$file.2" ) );

	// One order as the checkout books it.
	$product = new WC_Product_Simple();
	$product->set_name( 'Manual money try' );
	$product->set_regular_price( '12' );
	$product->set_manage_stock( true );
	$product->set_stock_quantity( 5 );
	$product->save();
	$order = wc_create_order();
	$order->add_product( $product, 2 );
	$order->set_billing_email( 'customer@example.com' );
	WC()->payment_gateways()->init();
	$bacs = WC()->payment_gateways()->payment_gateways()['bacs'];
	$order->set_payment_method( $bacs );
	$order->calculate_totals();
	$order->save();
	$mail = '';
	add_filter( 'pre_wp_mail', function ( $done, $sent ) use ( &$mail ) {
		if ( in_array( 'customer@example.com', (array) $sent['to'], true ) ) {
			$mail .= $sent['message'];
		}
		return true;
	}, 10, 2 );
	WC()->mailer();
	if ( null === WC()->cart ) {
		wc_load_cart();
	}
	$bacs->process_payment( $order->get_id() );
	$order = wc_get_order( $order->get_id() );
	$check( 'the order waits: on hold, no day paid', 'on-hold' === $order->get_status() && ! $order->get_date_paid() );
	$check( 'its goods are kept for it: 5 less 2', 3 === wc_get_product( $product->get_id() )->get_stock_quantity() );
	ob_start();
	$bacs->thankyou_page( $order->get_id() );
	$page = ob_get_clean();
	$check( 'the page after the order shows number and name', str_contains( $page, '0240000000' ) && str_contains( $page, 'Practice Shop' ) );
	$check( 'the customer\'s e-mail shows them too', str_contains( $mail, '0240000000' ) && str_contains( $mail, 'Practice Shop' ) );
	$order->delete( true );
	$product->delete( true );

	$kept = $settings( $method );
	$put( $method, array_merge( $kept, array( 'title' => 'Changed by a person' ) ) );
	$said = $run( 'undo', $file );
	$check( 'undo leaves alone what somebody changed since', ! $said->fine && 'Changed by a person' === $settings( $method )['title'] );
	$put( $method, $kept );
	$said = $run( 'undo', $file );
	$check( 'undo puts back the old words, off, and the bank account', $said->fine && $old == $settings( $method ) && $old_account == $settings( $accounts ) ); // phpcs:ignore

	// A shop where nobody ever opened the method's settings.
	unlink( $file );
	$put( $method, null );
	$put( $accounts, null );
	$check( 'on works where the method was never set', $run( 'on', $file, '+233240000000', 'Practice Shop' )->fine && 'yes' === $settings( $method )['enabled'] );
	$check( 'undo leaves no trace there', $run( 'undo', $file )->fine && null === $settings( $method ) && null === $settings( $accounts ) );
	file_put_contents( $file, wp_json_encode( array_merge( json_decode( file_get_contents( $file ), true ), array( 'shop' => 'https://another.example' ) ) ) );
	$check( 'undo refuses the file of another shop', ! $run( 'undo', $file )->fine );
} finally {
	foreach ( $found as $option => $value ) {
		$put( $option, $value );
	}
	@unlink( $file ); // phpcs:ignore
}
$wrong ? WP_CLI::error( "$wrong wrong." ) : WP_CLI::success( 'All as it should be.' );
