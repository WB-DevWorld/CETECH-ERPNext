<?php
/**
 * Tries charged_at_the_shop.php on a practice shop, never on a real one, with woodmart_stand_in.php in
 * WoodMart's place: right prices are called right, a wrong one wrong, and nothing is left behind.
 *
 *   THIS_IS_A_PRACTICE_SHOP=yes wp --require=woodmart_stand_in.php eval-file try_charged_at_the_shop.php <shop.json> <a folder it may write in>
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only for a practice shop.' );
}
list( $sheet, $folder ) = $args;
register_post_type( 'wd_woo_discounts', array( 'public' => true ) );
register_post_type( 'b2bking_group', array( 'public' => true ) );
$sheet  = realpath( $sheet );
$folder = realpath( $folder );
chdir( ABSPATH );
$back   = $folder . '/charged_way_back_' . uniqid() . '.json';
$part   = $folder . '/charged_part_' . uniqid() . '.json';
$wrong  = 0;
$check  = function ( $said, $true, $seen = '' ) use ( &$wrong ) {
	WP_CLI::log( ( $true ? 'ok    ' : 'WRONG ' ) . $said . ( $true ? '' : '  [' . wp_json_encode( $seen ) . ']' ) );
	$wrong += $true ? 0 : 1;
};
$counts = function () {
	global $wpdb;
	return array_map( fn( $table ) => (int) $wpdb->get_var( "SELECT COUNT(*) FROM {$wpdb->prefix}$table" ), array( 'woocommerce_sessions', 'usermeta', 'users', 'wc_orders' ) );
};
$ask = function ( $products ) use ( $part ) {
	$whole = array( 'currency' => get_woocommerce_currency(), 'products' => $products );
	file_put_contents( $part, wp_json_encode( $whole ) );
	return WP_CLI::runcommand( sprintf( 'eval-file %s %s guest', escapeshellarg( __DIR__ . '/charged_at_the_shop.php' ), escapeshellarg( $part ) ), array( 'return' => 'all', 'launch' => true, 'exit_error' => false ) );
};

$args = array();
include __DIR__ . '/at_the_shop.php';
$groups = array();
foreach ( array( 'Wholesaler', 'Distributor', 'Reseller', 'Contractor' ) as $name ) {
	$groups[] = wp_insert_post( array( 'post_type' => 'b2bking_group', 'post_status' => 'publish', 'post_title' => $name ) );
}
cetech_samples_run( array( 'put', $sheet, $back, 'amount', 'visible' ) );
// The products whose steps WoodMart gives: those without a wholesale price.
$products = array_values( array_filter( json_decode( file_get_contents( $sheet ), true )['products'], fn( $product ) => empty( $product['groups'] ) ) );
$before   = $counts();

$said = $ask( $products );
$check( 'Every quantity of the products with a WoodMart discount is right', 0 === $said->return_code && ! str_contains( $said->stdout, 'WRONG' ) && substr_count( $said->stdout, 'ok   ' ) >= 8, $said );
$last = count( $products[0]['everyone'] ) - 1;
$products[0]['everyone'][ $last ][1] -= 1;
$said = $ask( $products );
$check( 'A price that is not the sheet\'s is called wrong, at that step and above it only', 0 !== $said->return_code && 2 === substr_count( $said->stdout, 'WRONG' ), $said );
$check( 'No basket, account, note or order is left', $before === $counts(), array( $before, $counts() ) );

cetech_samples_run( array( 'undo', $back ) );
foreach ( $groups as $id ) {
	wp_delete_post( $id, true );
}
@unlink( $back );
@unlink( $part );
$wrong ? WP_CLI::error( "$wrong wrong" ) : WP_CLI::success( 'All as it should be.' );
