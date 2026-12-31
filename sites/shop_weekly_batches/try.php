<?php
/**
 * Tries weekly_batches.php on a PRACTICE shop: makes products of every kind, walks every word and removes them.
 * README.md says how to run it. It refuses to run anywhere else.
 */
defined( 'ABSPATH' ) || exit;
if ( 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only on a practice shop.' );
}
$dir  = $args[0] ?? sys_get_temp_dir();
$bad  = 0;
$made = array();
$ok   = function ( $said, $true ) use ( &$bad ) {
	WP_CLI::log( ( $true ? 'ok   ' : 'BAD  ' ) . $said );
	$bad += $true ? 0 : 1;
};
$run  = function ( ...$words ) {
	wp_cache_flush_runtime();
	$r = WP_CLI::runcommand( 'eval-file ' . escapeshellarg( __DIR__ . '/weekly_batches.php' ) . ' ' . implode( ' ', array_map( 'escapeshellarg', $words ) ), array( 'return' => 'all', 'exit_error' => false ) );
	wp_cache_flush_runtime();
	return $r->stdout . $r->stderr;
};
$new  = function ( $name, $stock, $status = 'publish', $price = '10' ) use ( &$made ) {
	$p = new WC_Product_Simple();
	$p->set_name( "Try $name" );
	$p->set_status( $status );
	$p->set_regular_price( $price );
	$p->set_manage_stock( null !== $stock );
	$p->set_stock_quantity( $stock );
	$p->set_stock_status( 0 === $stock ? 'outofstock' : 'instock' );
	$made[] = $p->save();
	return end( $made );
};
$vari = function ( $name, $own, $counts ) use ( &$made ) {
	$a = new WC_Product_Attribute();
	$a->set_name( 'Size' );
	$a->set_options( array_map( 'strval', array_keys( $counts ) ) );
	$a->set_variation( true );
	$p = new WC_Product_Variable();
	$p->set_name( "Try $name" );
	$p->set_attributes( array( $a ) );
	$p->set_manage_stock( null !== $own );
	$p->set_stock_quantity( $own );
	$id     = $p->save();
	$made[] = $id;
	$ids    = array( $id );
	foreach ( $counts as $size => $stock ) {
		$v = new WC_Product_Variation();
		$v->set_parent_id( $id );
		$v->set_attributes( array( 'size' => (string) $size ) );
		$v->set_regular_price( '5' );
		$v->set_status( 'off' === $stock ? 'private' : 'publish' );
		$v->set_manage_stock( is_int( $stock ) );
		$v->set_stock_quantity( is_int( $stock ) ? $stock : null );
		$v->set_stock_status( 0 === $stock || 'out' === $stock ? 'outofstock' : 'instock' );
		$ids[] = $v->save();
	}
	WC_Product_Variable::sync( $id );
	return $ids;
};
$is   = function ( $id, $counted, $stock, $in ) {
	$p = wc_get_product( $id );
	return $counted === (bool) $p->get_manage_stock( 'edit' ) && ( null === $stock || (float) $stock === (float) $p->get_stock_quantity( 'edit' ) ) && $in === $p->is_in_stock();
};
$all  = function () use ( &$made ) {
	$s = array();
	foreach ( $made as $id ) {
		$p = wc_get_product( $id );
		foreach ( array_merge( array( $id ), $p->get_children() ) as $one ) {
			$o         = wc_get_product( $one );
			$s[ $one ] = array( $o->get_manage_stock( 'edit' ), $o->get_stock_quantity( 'edit' ), $o->get_stock_status( 'edit' ), $o->get_backorders( 'edit' ), $o->get_price( 'edit' ), $o->get_name(), $o->get_status() );
		}
	}
	return $s;
};

$s1    = $new( 'a count of 2000', 2000 );
$s2    = $new( 'a count of 0', 0 );
$s3    = $new( 'no count', null );
$v1    = $vari( 'sizes counted, own count 0', 0, array( 'S' => 0, 'M' => 500, 'L' => 0, 'X' => 'off' ) );
$v2    = $vari( 'sizes go by the product', 60, array( 'S' => 'follow', 'M' => 'follow' ) );
$l5    = $vari( 'later, by the product, one size sold out', 9, array( 'S' => 'follow', 'M' => 'follow' ) );
update_post_meta( $l5[2], '_stock_status', 'outofstock' );
clean_post_cache( $l5[2] );
$v3    = $vari( 'by the product, one size sold out', 9, array( 'S' => 'follow', 'M' => 'follow' ) );
update_post_meta( $v3[2], '_stock_status', 'outofstock' );
clean_post_cache( $v3[2] );
$zero  = $vari( 'one size at 0.00', 9, array( 'S' => 'follow', 'M' => 'follow' ) );
$p     = wc_get_product( $zero[2] );
$p->set_regular_price( '0' );
$p->save();
$odd   = $vari( 'one size with a wrong price', null, array( 'S' => 5, 'M' => 6 ) );
$odd1  = $new( 'a wrong price', 4 );
$loose = $new( 'later, called sold out with 30', 30 );
update_post_meta( $loose, '_stock_status', 'outofstock' );
clean_post_cache( $loose );
$hand  = $new( 'later, closed by hand after the way back', 8 );
$back  = $new( 'later, back orders', 3 );
$b     = wc_get_product( $back );
$b->set_backorders( 'notify' );
$b->save();
$draft = $new( 'a draft', 5, 'draft' );
$free  = $new( 'without a price', 5, 'publish', '' );
$l1    = $new( 'later, 30', 30 );
$l2    = $new( 'later, 0', 0 );
$l3    = $vari( 'later, sizes', null, array( 'S' => 12, 'M' => 0, 'L' => 'follow' ) );
$l4    = $vari( 'later, by the product', 9, array( 'S' => 'follow', 'M' => 'follow' ) );
$out   = $new( 'outside', 7 );
$plan  = "$dir/plan.csv";
$gone  = 99999999;
file_put_contents( $plan, "batch,product_id\n" . implode( "\n", array_map( fn( $id ) => "1,$id", array( $s1, $s2, $s3, $v1[0], $v2[0], $v3[0], $zero[0], $draft, $free, $gone, $odd[0], $odd1 ) ) ) . "\n0,$odd[2]\n0,$odd1" . "\n" . implode( "\n", array_map( fn( $id ) => "2,$id", array( $l1, $l2, $l3[0], $l4[0], $l5[0], $loose, $hand, $back ) ) ) . "\n" );
array_map( 'unlink', glob( "$dir/way_*" ) );
$start = $all();

$said = $run( 'look', $plan );
$ok( 'look changes nothing and names the draft and the missing product', $all() === $start && str_contains( $said, "$draft;not published" ) && str_contains( $said, "$gone;no such product" ) );
$run( 'open', $plan, '1', '20', "$dir/way_1a", '2' );
$ok( 'only as many as were said', $is( $s1, true, 20, true ) && $is( $s2, true, 20, true ) && $is( $s3, false, null, true ) );
$run( 'open', $plan, '1', '20', "$dir/way_1b" );
$ok( 'a product without a count has 20', $is( $s3, true, 20, true ) );
$ok( 'each size has 20 and the product goes by its sizes', $is( $v1[1], true, 20, true ) && $is( $v1[2], true, 20, true ) && $is( $v1[3], true, 20, true ) && $is( $v1[0], false, null, true ) );
$ok( 'a size that is switched off stays as it was', $all()[ $v1[4] ] === $start[ $v1[4] ] );
$ok( 'sizes that went by their product have 20 each', $is( $v2[1], true, 20, true ) && $is( $v2[2], true, 20, true ) && $is( $v2[0], false, null, true ) );
$ok( 'a size at 0.00 is closed and the others open', $is( $zero[1], true, 20, true ) && $is( $zero[2], false, null, false ) && $is( $zero[0], false, null, true ) );
$ok( 'a product without a price is closed', $is( $free, false, null, false ) );
$ok( 'what the plan names in batch 0 is closed, and the other size opens', $is( $odd[1], true, 20, true ) && $is( $odd[2], false, null, false ) && $is( $odd[0], false, null, true ) && $is( $odd1, false, null, false ) );
$ok( 'the draft is untouched', $all()[ $draft ] === $start[ $draft ] );
$ok( 'later batches are untouched', $all()[ $l1 ] === $start[ $l1 ] );

wc_update_product_stock( $s1, 3, 'decrease' );
wc_update_product_stock( $v1[2], 20, 'decrease' );
$again = $all();
$said  = $run( 'open', $plan, '1', '20', "$dir/way_1c" );
$ok( 'a second run gives sold pieces back to nobody', $all() === $again && $is( $s1, true, 17, true ) );
$ok( 'one size sold out leaves the others open', $is( $v1[2], true, 0, false ) && $is( $v1[1], true, 20, true ) && $is( $v1[0], false, null, true ) );

$run( 'hold', $plan, 'plan', "$dir/way_2" );
$ok( 'later products are out of stock', $is( $l1, false, null, false ) && $is( $l3[0], false, null, false ) && $is( $l3[1], false, null, false ) && $is( $l3[3], false, null, false ) && $is( $l4[0], false, null, false ) && $is( $l4[1], false, null, false ) );
$ok( 'what is outside the plan stays with "plan"', $is( $out, true, 7, true ) );
$ok( 'batch 1 stays open', $is( $s1, true, 17, true ) && $is( $v2[1], true, 20, true ) );
wc_get_product( $loose )->save();
$ok( '"out of stock" beside a count of 30 does not open at the next save', $is( $loose, false, null, false ) );
wc_get_product( $l1 )->save();
wc_get_product( $l3[1] )->save();
wc_get_product( $l3[0] )->save();
$ok( 'saving a held product does not open it', $is( $l1, false, null, false ) && $is( $l3[0], false, null, false ) && $is( $l3[1], false, null, false ) );
// As a run leaves a product that was cut off between its first size and its last.
$l = wc_get_product( $l3[0] );
$l->update_meta_data( '_cetech_batch_held', $l->get_meta( '_cetech_batch_held' ) + array( 'unfinished' => true, 'before' => $l->get_meta( '_cetech_batch_held' ), 'noted' => array() ) );
$l->save();
$l = wc_get_product( $l3[3] );
$l->delete_meta_data( '_cetech_batch_held' );
$l->set_stock_status( 'instock' );
$l->save();
$run( 'hold', $plan, 'plan', "$dir/way_2b" );
$ok( 'a run that was cut off goes on where it stopped', $is( $l3[3], false, null, false ) && $is( $l3[0], false, null, false ) );
putenv( "LEAVE_OPEN=$out" );
$run( 'hold', $plan, 'everything', "$dir/way_2c" );
$ok( 'a product that is to be left open stays open', $is( $out, true, 7, true ) );
putenv( 'LEAVE_OPEN' );
$run( 'hold', $plan, 'everything', "$dir/way_3" );
$ok( '"everything" closes what is outside the plan too', $is( $out, false, null, false ) && $is( $s1, true, 17, true ) );

$run( 'check', $plan, '1', '20', "$dir/way_r1.csv" );
$rows = array_map( fn( $l ) => str_getcsv( $l, ',', '"', '' ), file( "$dir/way_r1.csv" ) );
$find = fn( $id ) => array_values( array_filter( $rows, fn( $r ) => (string) $id === $r[2] ) )[0];
$ok( 'the report: sold since, no price, not published', 'Success' === $find( $s1 )[12] && str_contains( $find( $s1 )[13], 'changed since' ) && 'Pending' === $find( $free )[12] && str_contains( $find( $free )[13], 'no price' ) && str_contains( implode( '', array_merge( ...$rows ) ), 'not published' ) );

$l = wc_get_product( $l3[1] );
$l->set_manage_stock( true );
$l->set_stock_quantity( 4 );
$l->save();
$run( 'open', $plan, '2', '20', "$dir/way_4" );
$ok( 'the next batch opens', $is( $l1, true, 20, true ) && $is( $l2, true, 20, true ) && $is( $l3[2], true, 20, true ) && $is( $l3[3], true, 20, true ) && $is( $l3[0], false, null, true ) && $is( $l4[1], true, 20, true ) );
$ok( 'a count that staff typed meanwhile stays', $is( $l3[1], true, 4, true ) );
$ok( 'the batch before is as it was', $is( $s1, true, 17, true ) && $is( $v1[2], true, 0, false ) );
$run( 'hold', $plan, 'plan', "$dir/way_5" );
$ok( 'holding again closes nothing that was opened', $is( $l1, true, 20, true ) && $is( $l3[0], false, null, true ) );

$p = wc_get_product( $zero[2] );
$p->set_regular_price( '6' );
$p->save();
wc_update_product_stock( $zero[1], 2, 'decrease' );
$run( 'open', $plan, '1', '20', "$dir/way_6" );
$ok( 'once it has a price that size opens too, and the other keeps what is left', $is( $zero[2], true, 20, true ) && $is( $zero[1], true, 18, true ) );
wc_update_product_stock( $zero[1], 2, 'increase' );
file_put_contents( "$dir/plan_odd.csv", "1,$odd[0]\n0,$gone\n" );
$ok( 'a mistyped number in batch 0 stops the run', str_contains( $run( 'open', "$dir/plan_odd.csv", '1', '20', "$dir/way_7" ), 'not at the shop' ) && $is( $odd[2], false, null, false ) );
file_put_contents( "$dir/plan_odd.csv", "1,$odd[0]\n" );
$run( 'open', "$dir/plan_odd.csv", '1', '20', "$dir/way_8" );
$ok( 'once batch 0 no longer names a size it opens', $is( $odd[2], true, 20, true ) );
$p = wc_get_product( $zero[2] );
$p->set_regular_price( '0' );
$p->save();
$said = $run( 'undo', "$dir/way_6" );
$ok( 'one of two files that belong together is not undone alone', str_contains( $said, "$zero[0] (part" ) && $is( $zero[1], true, 20, true ) );
$run( 'undo', "$dir/way_4" );
$ok( 'undo of batch 2: on hold again', $is( $l1, false, null, false ) && $is( $l4[1], false, null, false ) && $is( $l4[0], false, null, false ) );
$run( 'undo', "$dir/way_1a", "$dir/way_1b", "$dir/way_2", "$dir/way_2b", "$dir/way_3", "$dir/way_6", "$dir/way_8" );
$p = wc_get_product( $hand );
$p->set_manage_stock( false );
$p->set_stock_status( 'outofstock' );
$p->save();
$run( 'undo', "$dir/way_2" );
$ok( 'undone twice: what staff closed by hand since stays closed', $is( $hand, false, null, false ) );
$end  = $all();
$ok( 'undo gives every old count back, except what was sold or typed since', array( $s1, $v1[2], $hand, $l3[1] ) === array_keys( array_filter( $start, fn( $was, $id ) => $was != $end[ $id ], ARRAY_FILTER_USE_BOTH ) ) );
if ( $bad ) {
	foreach ( $start as $id => $was ) {
		if ( $was != $end[ $id ] ) {
			WP_CLI::log( "$id " . wp_json_encode( $was ) . ' ' . wp_json_encode( $end[ $id ] ) );
		}
	}
}
$said = $run( 'open', $plan, '1', '20', "$dir/way_1a" );
$ok( 'an earlier way back is never written over', str_contains( $said, 'never written over' ) );

foreach ( $made as $id ) {
	$p = wc_get_product( $id );
	array_map( fn( $c ) => wp_delete_post( $c, true ), $p->get_children() );
	$p->delete( true );
}
$bad ? WP_CLI::error( "$bad lines are not as they should be." ) : WP_CLI::success( 'All as it should be.' );
