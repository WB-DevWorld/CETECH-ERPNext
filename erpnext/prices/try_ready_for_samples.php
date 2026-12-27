<?php
/**
 * Tries ready_for_samples.php on a practice shop, never on a real one, with B2BKing's free edition if it is
 * active there. WoodMart is paid and is not there: this file stands in for its settings and its kind of post,
 * so it proves what is written and taken back, not that WoodMart reads it.
 *
 *   wp eval-file try_ready_for_samples.php <shop.json> <a folder it may write in>
 */

defined( 'ABSPATH' ) || exit;

if ( ! str_ends_with( (string) wp_parse_url( home_url(), PHP_URL_HOST ), '.localhost' ) && 'yes' !== getenv( 'THIS_IS_A_PRACTICE_SHOP' ) ) {
	WP_CLI::error( 'Only for a practice shop.' );
}
list( $sheet, $folder ) = $args;
$back  = rtrim( $folder, '/' ) . '/ready_way_back_' . uniqid();
$wrong = 0;
$check = function ( $said, $true, $seen = '' ) use ( &$wrong ) {
	WP_CLI::log( ( $true ? 'ok    ' : 'WRONG ' ) . $said . ( $true ? '' : '  [' . wp_json_encode( $seen ) . ']' ) );
	$wrong += $true ? 0 : 1;
};
if ( ! post_type_exists( 'b2bking_group' ) ) {
	register_post_type( 'b2bking_group', array( 'public' => false ) );
}
$had_group = (int) get_option( 'b2bking_b2bgroup_id_setting', 0 );
$first     = $had_group && get_post( $had_group ) ? $had_group : wp_insert_post( array( 'post_type' => 'b2bking_group', 'post_status' => 'publish', 'post_title' => 'B2B Users' ) );
$settings  = get_option( 'xts-woodmart-options' );
update_option( 'xts-woodmart-options', array( 'something_else' => 'stays', 'discounts_enabled' => '0' ) );
update_post_meta( $first, 'b2bking_group_payment_method_bacs', '1' );
update_post_meta( $first, 'b2bking_group_payment_method_cod', '0' );
$args = array();
include __DIR__ . '/ready_for_samples.php';

$before = cetech_ready_groups();
$rule   = wp_insert_post( array( 'post_type' => 'wd_woo_discounts', 'post_status' => 'publish', 'post_title' => 'Practice: a rule somebody made' ) );
$plan   = cetech_ready_plan( $sheet );
$check( 'It stops where a published rule would start to work', 1 === count( $plan[3] ), $plan );
wp_delete_post( $rule, true );
$plan = cetech_ready_plan( $sheet );
$check( 'Looking changes nothing', $before === cetech_ready_groups() && array( 'something_else' => 'stays', 'discounts_enabled' => '0' ) === get_option( 'xts-woodmart-options' ) );
$check( 'Nothing stands in the way, and the groups to make are the ones of the sheet', array() === $plan[3] && true === $plan[0] && $plan[1] && ! array_intersect( $plan[1], array_keys( $before ) ), $plan );
$done = cetech_ready_run( array( 'on', $sheet, "$back.1" ) );
$check( 'The switch is on and the other settings are as they were', array( 'something_else' => 'stays', 'discounts_enabled' => '1' ) === get_option( 'xts-woodmart-options' ) );
$same = true;
foreach ( $done['groups'] as $id ) {
	foreach ( array( 'bacs' => '1', 'cod' => '0' ) as $way => $value ) {
		$same = $same && $value === get_post_meta( $id, "b2bking_group_payment_method_$way", true );
	}
	$same = $same && 'publish' === get_post_status( $id );
}
$check( 'Each new group has the ways to pay of the group that was there', $same && count( $done['groups'] ) === count( $plan[1] ), $done );
$again = cetech_ready_run( array( 'on', $sheet, "$back.2" ) );
$check( 'Again: nothing is made twice', array() === $again['groups'] && null === $again['switch'], $again );
$name  = array_key_first( $done['groups'] );
$buyer = wp_insert_user( array( 'user_login' => 'ready_' . uniqid(), 'user_pass' => wp_generate_password(), 'role' => 'customer' ) );
update_user_meta( $buyer, 'b2bking_customergroup', $done['groups'][ $name ] );
cetech_ready_run( array( 'undo', "$back.1" ) );
$left = cetech_ready_groups();
$check( 'Taken back: the switch is as it was, and only the group with a customer stays', array( 'something_else' => 'stays', 'discounts_enabled' => '0' ) === get_option( 'xts-woodmart-options' ) && array( $name ) === array_values( array_diff( array_keys( $left ), array_keys( $before ) ) ), $left );

require_once ABSPATH . 'wp-admin/includes/user.php';
wp_delete_user( $buyer );
wp_delete_post( $done['groups'][ $name ], true );
if ( $first !== $had_group ) {
	wp_delete_post( $first, true );
}
false === $settings ? delete_option( 'xts-woodmart-options' ) : update_option( 'xts-woodmart-options', $settings );
array_map( 'unlink', glob( "$back.*" ) );
$wrong ? WP_CLI::error( "$wrong wrong" ) : WP_CLI::success( 'All as it should be.' );
