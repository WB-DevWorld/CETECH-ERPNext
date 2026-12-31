<?php
/**
 * Walks options.php and colours.php on a practice shop with goods it makes itself, and removes them again.
 * Never on a real shop: it wants THIS_IS_A_PRACTICE_SHOP=yes. cetech-product-options.php has to be in mu-plugins.
 *
 *   wp eval-file try.php <empty folder>
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;
if ( 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only on a practice shop.' );
}
$dir = rtrim( $args[0] ?? '', '/' );
$bad = 0;
$ok  = function ( $what, $is ) use ( &$bad ) {
	$is || ++$bad;
	WP_CLI::log( ( $is ? 'ok   ' : 'BAD  ' ) . $what );
};
$run = function ( $file, ...$words ) {
	return WP_CLI::runcommand( 'eval-file ' . __DIR__ . "/$file " . implode( ' ', array_map( 'escapeshellarg', $words ) ), array( 'return' => 'all', 'exit_error' => false ) );
};
$ask = fn( $address ) => wp_remote_head( str_replace( home_url(), getenv( 'SHOP_INSIDE' ) ?: home_url(), $address ), array( 'redirection' => 0, 'headers' => array( 'Host' => wp_parse_url( home_url(), PHP_URL_HOST ) . ( wp_parse_url( home_url(), PHP_URL_PORT ) ? ':' . wp_parse_url( home_url(), PHP_URL_PORT ) : '' ) ) ) );

$lists = array();
foreach ( array( 'Try Paint Color' => array( 'Red - 101', 'Blue', 'Clear Lacquer' ), 'Try Size' => array( '1 Liter', '4 Liters' ) ) as $label => $values ) {
	$id = wc_create_attribute( array( 'name' => $label ) );
	$tax = wc_attribute_taxonomy_name_by_id( $id );
	register_taxonomy( $tax, 'product' );
	$terms = array_map( fn( $v ) => wp_insert_term( $v, $tax )['term_id'], $values );
	$lists[ $label ] = array( $id, $tax, $terms );
}
$paint = new WC_Product_Variable();
$paint->set_name( 'Try paint' );
$paint->set_status( 'publish' );
$paint->set_attributes( array_map( function ( $one ) {
	$a = new WC_Product_Attribute();
	$a->set_id( $one[0] );
	$a->set_name( $one[1] );
	$a->set_options( $one[2] );
	$a->set_variation( true );
	$a->set_visible( true );
	return $a;
}, $lists ) );
$paint->save();
$slug = fn( $label, $n ) => get_term( $lists[ $label ][2][ $n ], $lists[ $label ][1] )->slug;
$made = array();
foreach ( array( array( 0, 0, 10 ), array( 1, 0, 10 ), array( 0, 1, 40 ), array( 2, 1, 40 ) ) as list( $c, $s, $price ) ) {
	$v = new WC_Product_Variation();
	$v->set_parent_id( $paint->get_id() );
	$v->set_attributes( array( $lists['Try Paint Color'][1] => $slug( 'Try Paint Color', $c ), $lists['Try Size'][1] => $slug( 'Try Size', $s ) ) );
	$v->set_regular_price( $price );
	$v->set_sku( "try-$c-$s" );
	$v->set_manage_stock( true );
	$v->set_stock_quantity( 0 );
	$v->save();
	$made[ "$c-$s" ] = $v->get_id();
}
update_post_meta( $made['0-1'], 'try_trade_price', '35' );
WC_Product_Variable::sync( $paint->get_id() );
$single = function ( $name, $price, $sku, $stock ) {
	$p = new WC_Product_Simple();
	$p->set_name( $name );
	$p->set_status( 'publish' );
	$p->set_regular_price( $price );
	$p->set_sku( $sku );
	$p->set_manage_stock( true );
	$p->set_stock_quantity( $stock );
	$p->save();
	return $p->get_id();
};
$joins   = $single( 'Try paint red 1 L', 11, 'try-old-1', 20 );
$becomes = $single( 'Try paint green 4 L', 40, 'try-old-2', 5 );
$far     = $single( 'Try paint blue 1 L far', 90, 'try-old-3', 5 );
$twin_a  = $single( 'Try twin', 15, 'try-twin-a', 5 );
$twin_b  = $single( 'Try twin again', 15, 'try-twin-b', 5 );
$other   = $single( 'Try other', 5, 'try-other', 5 );
$o       = wc_get_product( $other );
$o->set_cross_sell_ids( array( $joins ) );
$o->save();
$review = wp_insert_comment( array( 'comment_post_ID' => $joins, 'comment_type' => 'review', 'comment_content' => 'good', 'comment_approved' => 1 ) );
$all    = array( $joins, $becomes, $far, $twin_a, $twin_b, $other );
$links  = array_combine( $all, array_map( 'get_permalink', $all ) );
$paint  = wc_get_product( $paint->get_id() );
$C      = 'Try Paint Color';
$S      = 'Try Size';
$list   = array(
	array( 'keep' => $paint->get_id(), 'choice' => array( $C => 'Blue', $S => '4 Liters' ), 'price' => 40, 'price_as' => $S, 'sku' => 'try-new', 'stock' => 20 ),
	array( 'keep' => $paint->get_id(), 'choice' => array( $C => 'Clear Lacquer', $S => '1 Liter' ), 'price' => 12, 'price_as' => $S, 'sku' => 'try-wrong' ),
	array( 'keep' => $paint->get_id(), 'choice' => array( $C => 'Green', $S => '4 Liters' ), 'price' => 40, 'price_as' => $S, 'from' => $becomes, 'new_value' => 1, 'stock' => 20 ),
	array( 'keep' => $paint->get_id(), 'choice' => array( $C => 'Red - 101', $S => '1 Liter' ), 'from' => $joins ),
	array( 'keep' => $paint->get_id(), 'choice' => array( $C => 'Blue', $S => '1 Liter' ), 'from' => $far ),
	array( 'keep' => $twin_a, 'from' => $twin_b ),
);
file_put_contents( "$dir/list.json", wp_json_encode( $list ) ); // phpcs:ignore

$state = function () use ( $paint, $made, $all ) {
	global $wpdb;
	wp_cache_flush();
	$out = array();
	foreach ( array_merge( array( $paint->get_id() ), $all, wc_get_product( $paint->get_id() )->get_children() ) as $id ) {
		$p     = wc_get_product( $id );
		$out[] = array( $id, $p->get_status(), $p->get_sku( 'edit' ), $p->get_price( 'edit' ), $p->get_stock_quantity( 'edit' ), $p->get_stock_status( 'edit' ), $p->get_cross_sell_ids( 'edit' ), array_map( fn( $a ) => is_object( $a ) ? $a->get_options() : $a, $p->get_attributes() ), get_comments( array( 'post_id' => $id, 'count' => true ) ) );
	}
	return wp_json_encode( $out );
};
$before = $state();
$r = $run( 'options.php', 'look', "$dir/list.json" );
$ok( 'look: two new options, three pages joined, two left alone', str_contains( $r->stdout, 'Would be: 2 new options, 3 pages joined, 2 left alone' ) );
$ok( 'look says why: wrong price, prices far apart', str_contains( $r->stdout, 'this size costs 10 now' ) && str_contains( $r->stdout, 'too far apart' ) );
$ok( 'look changed nothing', $before === $state() );
list( $missing, $of ) = cetech_missing_options( wc_get_product( $paint->get_id() ) );
$ok( 'the editor is told which two of six are missing', 6 === $of && 2 === count( $missing ) && str_contains( implode( ';', $missing ), 'Clear Lacquer' ) );
$r = $run( 'options.php', 'do', "$dir/list.json", "$dir/back.jsonl" );
$ok( 'do says the same numbers', str_contains( $r->stdout, 'Success: 2 new options, 3 pages joined, 2 left alone' ) );
wp_cache_flush();
$new = wc_get_product( wc_get_product_id_by_sku( 'try-new' ) );
$ok( 'the missing option can be bought at the price of its size', $new && $new->is_purchasable() && $new->is_in_stock() && 40.0 === (float) $new->get_price() );
$ok( 'and has the trade price of its size', $new && '35' === $new->get_meta( 'try_trade_price' ) );
$green = wc_get_product( wc_get_product_id_by_sku( 'try-old-2' ) );
$ok( 'a page with a colour of its own became an option under the same SKU', $green && $green->is_type( 'variation' ) );
$red = wc_get_product( $made['0-0'] );
$ok( 'the option keeps its price and SKU and takes over the pieces', '10' === $red->get_regular_price() && 'try-0-0' === $red->get_sku() && 20 === $red->get_stock_quantity() );
$ok( 'the review moved', (int) get_comment( $review )->comment_post_ID === $paint->get_id() );
$ok( '"goes well with" names the page that stays', array( $paint->get_id() ) === wc_get_product( $other )->get_cross_sell_ids() );
$a = $ask( $links[ $joins ] . '?utm_source=x' );
$to = wp_remote_retrieve_header( $a, 'location' );
$ok( 'the old address leads to the page that stays, choice made, for good', 301 === wp_remote_retrieve_response_code( $a ) && str_starts_with( $to, get_permalink( $paint->get_id() ) ) && str_contains( $to, 'attribute_' ) && str_contains( $to, 'utm_source=x' ) );
$a = $ask( $links[ $twin_b ] );
$ok( 'one of two single pages leads to the other', 301 === wp_remote_retrieve_response_code( $a ) && wp_remote_retrieve_header( $a, 'location' ) === $links[ $twin_a ] );
$ok( 'a page left alone still opens', 200 === wp_remote_retrieve_response_code( $ask( $links[ $far ] ) ) );
$r = $run( 'options.php', 'do', "$dir/list.json", "$dir/back2.jsonl" );
$ok( 'a second time nothing is done twice', str_contains( $r->stdout, '0 new options, 0 pages joined, 6 left alone' ) );
$r = $run( 'options.php', 'undo', "$dir/back.jsonl" );
$ok( 'undo: everything is as it was', $before === $state() );
$ok( 'and the old address opens again', 200 === wp_remote_retrieve_response_code( $ask( $links[ $joins ] ) ) );

$term = fn( $n ) => $lists[ $C ][2][ $n ];
update_term_meta( $term( 1 ), 'color', '#000001' );
file_put_contents( "$dir/colours.json", wp_json_encode( array( 'leave_lists' => array(), 'colours' => array( 'red' => 'rgb(1,2,3)', 'blue' => 'rgb(4,5,6)' ) ) ) ); // phpcs:ignore
$run( 'colours.php', 'do', "$dir/colours.json", "$dir/colours_back.json" );
wp_cache_flush();
$ok( 'a known colour gets its square, one that staff chose stays, an unknown one goes by its name', 'rgb(1,2,3)' === get_term_meta( $term( 0 ), 'color', true ) && '#000001' === get_term_meta( $term( 1 ), 'color', true ) && 'on' === get_term_meta( $term( 2 ), 'not_dropdown', true ) );
$run( 'colours.php', 'undo', "$dir/colours_back.json" );
wp_cache_flush();
$ok( 'undo takes them away', ! metadata_exists( 'term', $term( 0 ), 'color' ) && ! metadata_exists( 'term', $term( 2 ), 'not_dropdown' ) && '#000001' === get_term_meta( $term( 1 ), 'color', true ) );

foreach ( array_merge( $all, array( $paint->get_id() ) ) as $id ) {
	wc_get_product( $id )->delete( true );
}
foreach ( $lists as list( $id, $tax, $terms ) ) {
	array_map( fn( $t ) => wp_delete_term( $t, $tax ), $terms );
	wc_delete_attribute( $id );
}
$bad ? WP_CLI::error( "$bad not right." ) : WP_CLI::success( 'All as it should be.' );
