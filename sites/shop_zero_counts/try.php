<?php
/**
 * Tries zero_counts.php on a practice shop, never on a real one: makes some products, spoils their stock as a
 * real shop's was found, walks every word and its way back, and removes them again.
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
foreach ( range( 'A', 'T' ) as $letter ) {
	wp_delete_post( wc_get_product_id_by_sku( "ZERO-$letter" ), true );
}

$zero    = $make( 'WC_Product_Simple', 'ZERO-A', 0, array( 'low_stock_amount' => 10 ) );
$counted = $make( 'WC_Product_Simple', 'ZERO-B', 7 );
$free    = $make( 'WC_Product_Simple', 'ZERO-C', null );
$later   = $make( 'WC_Product_Simple', 'ZERO-D', 0, array( 'backorders' => 'yes' ) );
$size    = new WC_Product_Attribute();
$size->set_name( 'Size' );
$size->set_options( array( 'Small', 'Large' ) );
$size->set_visible( true );
$size->set_variation( true );
$with_choices = fn( $sku, $stock ) => $make( 'WC_Product_Variable', $sku, $stock, array( 'attributes' => array( $size ), 'regular_price' => '' ) );
$choice_of    = fn( $main, $sku, $stock, $name ) => $make( 'WC_Product_Variation', $sku, $stock, array( 'parent_id' => $main, 'attributes' => array( 'size' => $name ) ) );

$main   = $with_choices( 'ZERO-G', null );
$choice = $choice_of( $main, 'ZERO-E', 0, 'Small' );
$other  = $choice_of( $main, 'ZERO-F', 4, 'Large' );
// One that counts for its choices: the first follows it, the second counts for itself and has none either.
$shared        = $with_choices( 'ZERO-H', 0 );
$shared_choice = $choice_of( $shared, 'ZERO-I', null, 'Small' );
$shared_other  = $choice_of( $shared, 'ZERO-J', 0, 'Large' );
// One that counts too, though a choice of its own has goods; the second choice has none.
$mixed       = $with_choices( 'ZERO-K', 0 );
$mixed_goods = $choice_of( $mixed, 'ZERO-L', 6, 'Small' );
$mixed_none  = $choice_of( $mixed, 'ZERO-M', 0, 'Large' );
$mixed_follows = $choice_of( $mixed, 'ZERO-N', null, 'Large' );
// One that counts 0 although every choice counts for itself and has goods: nothing is wrong with it yet.
$sound   = $with_choices( 'ZERO-O', 0 );
$sound_a = $choice_of( $sound, 'ZERO-P', 5, 'Small' );
$sound_b = $choice_of( $sound, 'ZERO-Q', 3, 'Large' );
$run( 'look' );
WC_Post_Data::do_deferred_product_sync();
$spoilt = array( $zero, $shared, $mixed, $choice, $shared_other, $mixed_none );
foreach ( array_merge( $spoilt, array( $shared_choice, $mixed_follows, $sound ) ) as $id ) {
	cetech_call_it_in_stock( $id );
}
$ours   = array( $zero, $counted, $free, $later, $main, $choice, $other, $shared, $shared_choice, $shared_other, $mixed, $mixed_goods, $mixed_none, $mixed_follows, $sound, $sound_a, $sound_b );
$listed = fn() => array_values( array_intersect( cetech_zero_counts(), $ours ) );
$state  = function ( $id ) {
	$product = wc_get_product( $id );
	return array( $product->get_manage_stock( 'edit' ), $product->get_stock_quantity( 'edit' ), $product->get_stock_status( 'edit' ), $product->has_enough_stock( 1 ) );
};

$others = array_values( array_diff( cetech_zero_counts(), $ours ) );
if ( $others ) {
	WP_CLI::warning( count( $others ) . ' products of the practice shop itself are in the same state; they are changed and changed back too.' );
}
// What a run leaves behind is only seen once WooCommerce has done what it keeps for the end.
$walk = function ( ...$words ) use ( $run ) {
	$run( ...$words );
	WC_Post_Data::do_deferred_product_sync();
	wp_cache_flush();
};
$status = fn( ...$ids ) => array_map( fn( $id ) => $state( $id )[2], $ids );

$check( 'the spoilt ones are found, products before their choices, and nothing else of ours', $listed() === $spoilt );
$check( 'such a product stands as in stock and cannot be bought', array( true, 0, 'instock', false ) === $state( $zero ) );

$file = "$folder/way_back_" . wp_generate_password( 8, false );
$walk( 'soldout', "$file.1" );
$check( 'sold out: it says so, and nothing is left to find', array( 'outofstock', 'outofstock' ) === $status( $zero, $choice ) && array() === $listed() );
$check( 'one that counts for its choices is sold out with all of them', array( 'outofstock', 'outofstock', 'outofstock' ) === $status( $shared, $shared_choice, $shared_other ) );
$check( 'one with a choice that has goods stays in stock, and only its empty choices are sold out', array( 'instock', 'instock', 'outofstock', 'outofstock' ) === $status( $mixed, $mixed_goods, $mixed_none, $mixed_follows ) && $state( $mixed_goods )[3] );
$check( 'one whose choices all count for themselves is not touched', array( 'instock', 'instock', 'instock' ) === $status( $sound, $sound_a, $sound_b ) && true === $state( $sound )[0] );
$check( 'the others were not touched', array( true, 7, 'instock', true ) === $state( $counted ) && array( false, null, 'instock', true ) === $state( $free ) && 'onbackorder' === $state( $later )[2] && 'instock' === $state( $other )[2] );
wc_update_product_stock( $choice, 3 );
$walk( 'undo', "$file.1" );
$check( 'taken back: as it was before', array( true, 0, 'instock', false ) === $state( $zero ) );
$check( 'taken back with its choices, and nothing about the one with goods', array( 'instock' ) === array_values( array_unique( $status( $shared, $shared_choice, $shared_other, $mixed, $mixed_goods, $mixed_none, $mixed_follows ) ) ) );
$check( 'one that somebody counted meanwhile keeps their count', array( true, 3, 'instock', true ) === $state( $choice ) );

wc_update_product_stock( $choice, 0 );
WC_Post_Data::do_deferred_product_sync();
cetech_call_it_in_stock( $choice );
$walk( 'uncount', "$file.2" );
$check( 'without a count it can be bought', array( false, null, 'instock', true ) === $state( $zero ) && $state( $choice )[3] );
$check( 'those whose product counts are left for a person', array( $shared, $mixed, $shared_other, $mixed_none ) === $listed() );
$walk( 'undo', "$file.2" );
$check( 'taken back with its count and its low stock figure', array( true, 0, 'instock', false ) === $state( $zero ) && 10 === (int) wc_get_product( $zero )->get_low_stock_amount( 'edit' ) );

// A sale of one choice, as WooCommerce books it.
wc_update_product_stock( $sound_a, 1, 'decrease' );
WC_Post_Data::do_deferred_product_sync();
$check( 'a sale of one choice shuts the whole product, and that is found', 'outofstock' === $state( $sound )[2] && in_array( $sound, cetech_own_count_in_the_way( 'outofstock' ), true ) && ! in_array( $mixed, cetech_own_count_in_the_way( 'outofstock' ), true ) );
$walk( 'reopen', "$file.3" );
$check( 'reopened: in stock by its choices, whose counts are as they were', array( false, null, 'instock', true ) === $state( $sound ) && 4 === $state( $sound_a )[1] && 3 === $state( $sound_b )[1] );
$walk( 'undo', "$file.3" );
$check( 'taken back: it counts 0 and says out of stock', array( true, 0, 'outofstock', false ) === $state( $sound ) );
cetech_call_it_in_stock( $sound );
$walk( 'free', "$file.4" );
wc_update_product_stock( $sound_a, 1, 'decrease' );
WC_Post_Data::do_deferred_product_sync();
$check( 'freed before a sale: the sale leaves it in stock', array( false, null, 'instock', true ) === $state( $sound ) && 3 === $state( $sound_a )[1] );
$check( 'one with goods and with a choice that has no count of its own is named for a person', in_array( $mixed, cetech_own_count_in_the_way( 'instock', true ), true ) );
$walk( 'undo', "$file.4" );
$check( 'taken back: it counts 0 and says in stock', array( true, 0, 'instock', false ) === $state( $sound ) );

// What staff count first: the best sellers that are sold out, those of a list made elsewhere before them.
$walk( 'soldout', "$file.5" );
foreach ( array( $zero => 12, $counted => 90, $mixed => 40, $shared => 3 ) as $id => $sold ) {
	$product = wc_get_product( $id );
	$product->set_total_sales( $sold );
	$product->save();
}
$said  = WP_CLI::runcommand( 'eval-file ' . escapeshellarg( __DIR__ . '/zero_counts.php' ) . ' first 5000', array( 'return' => true ) );
$place = function ( $id ) use ( &$said ) {
	return strpos( $said, "\n$id;" );
};
$check( 'the best sellers that are sold out come first, one in stock is not named', $place( $mixed ) && $place( $mixed ) < $place( $zero ) && $place( $zero ) < $place( $shared ) && ! $place( $counted ) );
$check( 'of one with choices only the sold-out ones are named', 1 === preg_match( "/^$mixed;.*ZERO-M/m", $said ) && 0 === preg_match( "/^$mixed;.*ZERO-L/m", $said ) );
file_put_contents( "$file.list", "ZERO-H\n" . get_permalink( $zero ) . "\nZERO-B\nNO-SUCH-THING\n" );
$said = WP_CLI::runcommand( 'eval-file ' . escapeshellarg( __DIR__ . '/zero_counts.php' ) . ' first 2 ' . escapeshellarg( "$file.list" ), array( 'return' => true ) );
$check( 'a list of visited products goes before the sales, by SKU or by address', $place( $shared ) && $place( $shared ) < $place( $zero ) && ! $place( $mixed ) && ! $place( $counted ) && str_contains( $said, '1 lines of the list' ) );
$walk( 'undo', "$file.5" );
@unlink( "$file.list" );

foreach ( $ours as $id ) {
	wp_delete_post( $id, true );
}
foreach ( glob( "$file.*" ) as $old ) {
	unlink( $old );
}
$wrong ? WP_CLI::error( "$wrong wrong" ) : WP_CLI::success( 'All as it should be; the made-up products are gone.' );
