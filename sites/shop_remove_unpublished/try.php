<?php
/**
 * Walks remove_unpublished.php on a practice shop: makes products of every kind, moves them, takes them back and
 * removes them. Every line has to say ok. README.md says how to run it.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;
'yes' === getenv( 'THIS_IS_A_PRACTICE_SHOP' ) || WP_CLI::error( 'Only on a practice shop.' );

global $wpdb;
$folder = $args[0] ?? '/tmp';
$wrong  = 0;
$made   = array();
$ok     = function ( $what, $is ) use ( &$wrong ) {
	$is || ++$wrong;
	WP_CLI::log( ( $is ? 'ok    ' : 'WRONG ' ) . $what );
};
$run    = function ( ...$words ) {
	$said = WP_CLI::runcommand( 'eval-file ' . escapeshellarg( __DIR__ . '/remove_unpublished.php' ) . ' ' . implode( ' ', array_map( 'escapeshellarg', $words ) ), array( 'launch' => true, 'return' => 'all', 'exit_error' => false ) );
	return $said->stdout . $said->stderr;
};
/** Everything the shop holds of these numbers, as one text. */
$print  = function ( $ids ) use ( $wpdb ) {
	$in = implode( ',', array_map( 'intval', $ids ) );
	return md5( wp_json_encode( array(
		$wpdb->get_results( "SELECT * FROM $wpdb->posts WHERE ID IN ($in) ORDER BY ID" ),
		$wpdb->get_results( "SELECT post_id, meta_key, meta_value FROM $wpdb->postmeta WHERE post_id IN ($in) AND meta_key NOT LIKE '\\_wp\\_%' ORDER BY post_id, meta_key, meta_value" ),
		$wpdb->get_results( "SELECT object_id, term_taxonomy_id FROM $wpdb->term_relationships WHERE object_id IN ($in) ORDER BY 1, 2" ),
	) ) );
};
$state  = fn( $id ) => $wpdb->get_var( $wpdb->prepare( "SELECT post_status FROM $wpdb->posts WHERE ID = %d", $id ) );
$simple = function ( $status, $name = 'Try' ) use ( &$made ) {
	$product = new WC_Product_Simple();
	$product->set_name( "$name \"é\" \\ 1″" );
	$product->set_description( "<p class=\"a\">Long \\ text\n— with signs</p><iframe src=\"https://example.test\"></iframe>" );
	$product->set_sku( uniqid( 'try-' ) );
	$product->set_regular_price( '12.50' );
	$product->set_status( $status );
	return $made[] = $product->save();
};

$upload  = wp_upload_bits( uniqid( 'try' ) . '.png', null, base64_decode( 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==' ) );
$draft   = $simple( 'draft' );
$pending = $simple( 'pending' );
$picture = wp_insert_attachment( array( 'post_mime_type' => 'image/png', 'post_title' => 'Try' ), $upload['file'], $pending );
set_post_thumbnail( $pending, $picture );

$main = new WC_Product_Variable();
$main->set_name( 'Try with sizes' );
$main->set_status( 'pending' );
$size = new WC_Product_Attribute();
$size->set_name( 'Size' );
$size->set_options( array( 'S', 'M', 'L' ) );
$size->set_visible( true );
$size->set_variation( true );
$main->set_attributes( array( $size ) );
$main    = $made[] = $main->save();
$choices = array();
foreach ( array( 'S' => 'publish', 'M' => 'publish', 'L' => 'draft' ) as $value => $status ) {
	$choice = new WC_Product_Variation();
	$choice->set_parent_id( $main );
	$choice->set_attributes( array( 'size' => $value ) );
	$choice->set_regular_price( '5' );
	$choice->set_stock_quantity( 3 );
	$choice->set_manage_stock( true );
	$choice->set_status( $status );
	$choices[] = $choice->save();
}
WC_Product_Variable::sync( $main );

$selling   = $simple( 'publish', 'On sale' );
$published = $simple( 'publish' );
$arrival   = $simple( 'pending' );
update_post_meta( $arrival, '_cetech_new_arrival', '1' );
$changed   = $simple( 'draft' );
$ordered   = $simple( 'pending' );
$order     = wc_create_order();
$order->add_product( wc_get_product( $ordered ), 1 );
$order->save();
$in_menu   = $simple( 'draft' );
$menu      = wp_create_nav_menu( uniqid( 'try' ) );
wp_update_nav_menu_item( $menu, 0, array( 'menu-item-object-id' => $in_menu, 'menu-item-object' => 'product', 'menu-item-type' => 'post_type', 'menu-item-status' => 'publish' ) );
$with = wc_get_product( $selling );
$with->set_upsell_ids( array( $draft ) );
$with->save();

// WordPress cleans texts here as it does for nobody signed in: the way back has to bring back the whole text.
$wpdb->query( "UPDATE $wpdb->posts SET post_content = CONCAT(post_content, '<script>1</script>') WHERE ID = $pending" );
$all  = array_merge( $made, $choices );
$past = '2020-01-01 00:00:00';
$wpdb->query( $wpdb->prepare( "UPDATE $wpdb->posts SET post_modified = %s, post_modified_gmt = %s, post_date = %s, post_date_gmt = IF(post_status = 'draft', '0000-00-00 00:00:00', %s) WHERE ID IN (" . implode( ',', $all ) . ')', $past, $past, $past, $past ) );
$wpdb->update( $wpdb->posts, array( 'post_modified_gmt' => '2025-06-01 00:00:00' ), array( 'ID' => $changed ) );
wp_cache_flush();

$list = "$folder/" . uniqid( 'try_list_' ) . '.csv';
$back = "$folder/" . uniqid( 'try_back_' );
$says = array( $draft => 'draft', $pending => 'pending', $main => 'pending', $published => 'pending', $arrival => 'pending', $changed => 'draft', $ordered => 'pending', $in_menu => 'draft', $choices[0] => 'draft', 999999999 => 'draft' );
$text = "# as of 2025-01-01 00:00:00\nproduct_id,state\n";
foreach ( $says as $id => $was ) {
	$text .= "$id,$was\n";
}
file_put_contents( $list, $text );
$before = $print( $all );
$stay   = array( $published, $arrival, $changed, $ordered, $in_menu, $selling );
$still  = $print( $stay );

$said = $run( 'look', $list );
$ok( 'look: three may go, with their sizes', str_contains( $said, '10 on the list, 3 may go, with 3 sizes and colours.' ) );
foreach ( array( "was pending, is publish now: $published", "a new arrival from ERPNext: $arrival", "changed since the list was made: $changed", "an order names it: $ordered", "a menu leads to it: $in_menu", "not a product but a product_variation: {$choices[0]}", 'not at this shop any more: 999999999' ) as $line ) {
	$ok( "look: $line", str_contains( $said, $line ) );
}
$ok( 'look: names the product on sale that names one', str_contains( $said, "Product $selling, on sale, names $draft." ) );
$ok( 'look: changed nothing', $before === $print( $all ) );
$ok( 'a list without its day is refused', str_contains( $run( 'look', $upload['file'] ), 'is not a list' ) );
$ok( 'a file that cannot be made is refused', str_contains( $run( 'do', $list, '/no/such/folder/x' ), 'Say a file' ) && $before === $print( $all ) );

$said = $run( 'do', $list, "$back.1", '1' );
$ok( 'do, one: the draft is in the trash, the others are not', str_contains( $said, '1 products are in the trash' ) && 'trash' === $state( $draft ) && 'pending' === $state( $pending ) );
$ok( 'the same file is never written over', str_contains( $run( 'do', $list, "$back.1" ), 'Say a file' ) );

// As a run that was cut off in the middle of a product leaves it: its line is written, one choice is gone, no more.
$run( 'do', $list, "$back.cut", '2' );
$run( 'undo', "$back.cut" );
$ok( 'undo of two: both are back', 'pending' === $state( $pending ) && 'pending' === $state( $main ) );
wp_trash_post( $choices[0] );
$run( 'do', $list, "$back.2" );
$ok( 'cut off and said again: all of them are in the trash', array( 'trash' ) === array_values( array_unique( array_map( $state, array_merge( array( $draft, $pending, $main ), $choices ) ) ) ) );
$ok( 'said once more: nothing is left to do', str_contains( $run( 'do', $list, "$back.3" ), '0 products are in the trash' ) );
$ok( 'what had to stay is as it was', $still === $print( $stay ) );
$ok( 'the picture and its file are there', get_post( $picture ) && file_exists( $upload['file'] ) );

foreach ( array( '2', 'cut', '1' ) as $n ) {
	$said = $run( 'undo', "$back.$n" );
}
wp_cache_flush();
$ok( 'undo of all files: every value is as it was before', $before === $print( $all ) );
$ok( 'undo again changes nothing', str_contains( $run( 'undo', "$back.1" ), '1 of 1' ) && $before === $print( $all ) );

$run( 'do', $list, "$back.4" );
wp_delete_post( $pending, true );
$ok( 'gone from the trash for good: the picture and its file are still there', get_post( $picture ) && file_exists( $upload['file'] ) );
$said = $run( 'undo', "$back.4" );
$ok( 'undo names the one that is gone and brings back the others', str_contains( $said, "Product $pending is gone" ) && str_contains( $said, '2 of 3' ) && 'draft' === $state( $draft ) );

wp_delete_attachment( $picture, true );
$order->delete( true );
wp_delete_nav_menu( $menu );
foreach ( $made as $id ) {
	$product = wc_get_product( $id );
	$product && $product->delete( true );
}
array_map( 'unlink', array_merge( array( $list ), glob( "$back.*" ) ) );
$wrong ? WP_CLI::error( "$wrong lines are wrong." ) : WP_CLI::success( 'All as it should be.' );
