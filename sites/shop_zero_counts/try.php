<?php
/**
 * Tries zero_counts.php on a practice shop, never on a real one: makes five products, spoils their stock as a
 * real shop's was found, walks look, soldout, undo, uncount and undo, and removes them again.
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
$run = function ( ...$words ) {
	$args = $words;
	include __DIR__ . '/zero_counts.php';
};
$make = function ( $class, $sku, $stock, $values = array() ) {
	$product = new $class();
	$product->set_name( "Zero count $sku" );
	$product->set_sku( $sku );
	$product->set_regular_price( '3' );
	$product->set_status( 'publish' );
	$product->set_manage_stock( null !== $stock );
	if ( null !== $stock ) {
		$product->set_stock_quantity( $stock );
	}
	$product->set_props( $values );
	$product->save();
	return $product->get_id();
};

// What an earlier try that broke off may have left.
foreach ( wc_get_products( array( 'limit' => -1, 'status' => 'any', 'type' => array( 'simple', 'variable', 'variation' ), 's' => 'Zero count' ) ) as $old ) {
	wp_delete_post( $old->get_id(), true );
}
foreach ( array( 'A', 'B', 'C', 'D', 'E', 'F' ) as $letter ) {
	wp_delete_post( wc_get_product_id_by_sku( "ZERO-$letter" ), true );
}

$zero    = $make( 'WC_Product_Simple', 'ZERO-A', 0, array( 'low_stock_amount' => 10 ) );
$counted = $make( 'WC_Product_Simple', 'ZERO-B', 7 );
$free    = $make( 'WC_Product_Simple', 'ZERO-C', null );
$later   = $make( 'WC_Product_Simple', 'ZERO-D', 0, array( 'backorders' => 'yes' ) );
$main    = new WC_Product_Variable();
$main->set_name( 'Zero count with choices' );
$main->set_status( 'publish' );
$size = new WC_Product_Attribute();
$size->set_name( 'Size' );
$size->set_options( array( 'Small', 'Large' ) );
$size->set_visible( true );
$size->set_variation( true );
$main->set_attributes( array( $size ) );
$main->save();
$choice = $make( 'WC_Product_Variation', 'ZERO-E', 0, array( 'parent_id' => $main->get_id(), 'attributes' => array( 'size' => 'Small' ) ) );
$other  = $make( 'WC_Product_Variation', 'ZERO-F', 4, array( 'parent_id' => $main->get_id(), 'attributes' => array( 'size' => 'Large' ) ) );
$run( 'look' );
foreach ( array( $zero, $choice ) as $id ) {
	cetech_call_it_in_stock( $id );
}
$ours   = array( $zero, $counted, $free, $later, $choice, $other );
$listed = fn() => array_values( array_intersect( cetech_zero_counts(), $ours ) );
$state  = function ( $id ) {
	$product = wc_get_product( $id );
	return array( $product->get_manage_stock( 'edit' ), $product->get_stock_quantity( 'edit' ), $product->get_stock_status( 'edit' ), $product->has_enough_stock( 1 ) );
};

$others = array_values( array_diff( cetech_zero_counts(), $ours ) );
if ( $others ) {
	WP_CLI::warning( count( $others ) . ' products of the practice shop itself are in the same state; they are changed and changed back too.' );
}
$check( 'the two spoilt ones are found, and nothing else of ours', $listed() === array( $zero, $choice ) );
$check( 'such a product stands as in stock and cannot be bought', array( true, 0, 'instock', false ) === $state( $zero ) );

$file = "$folder/way_back_" . wp_generate_password( 8, false );
$run( 'soldout', "$file.1" );
$check( 'sold out: it says so, and nothing is left to find', 'outofstock' === $state( $zero )[2] && 'outofstock' === $state( $choice )[2] && array() === $listed() );
$check( 'the others were not touched', array( true, 7, 'instock', true ) === $state( $counted ) && array( false, null, 'instock', true ) === $state( $free ) && 'onbackorder' === $state( $later )[2] && 'instock' === $state( $other )[2] );
wc_update_product_stock( $choice, 3 );
$run( 'undo', "$file.1" );
$check( 'taken back: as it was before', array( true, 0, 'instock', false ) === $state( $zero ) );
$check( 'one that somebody counted meanwhile keeps their count', array( true, 3, 'instock', true ) === $state( $choice ) );

wc_update_product_stock( $choice, 0 );
cetech_call_it_in_stock( $choice );
$run( 'uncount', "$file.2" );
$check( 'without a count it can be bought', array( false, null, 'instock', true ) === $state( $zero ) && $state( $choice )[3] );
$run( 'undo', "$file.2" );
$check( 'taken back with its count and its low stock figure', array( true, 0, 'instock', false ) === $state( $zero ) && 10 === (int) wc_get_product( $zero )->get_low_stock_amount( 'edit' ) );

foreach ( array_merge( $ours, array( $main->get_id() ) ) as $id ) {
	wp_delete_post( $id, true );
}
foreach ( glob( "$file.*" ) as $old ) {
	unlink( $old );
}
$wrong ? WP_CLI::error( "$wrong wrong" ) : WP_CLI::success( 'All as it should be; the made-up products are gone.' );
