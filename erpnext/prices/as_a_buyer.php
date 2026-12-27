<?php
/**
 * For charged_at_the_shop.php, which loads it before WordPress starts (wp --require). For the length of that
 * one call an administrator counts as a member of a B2BKing group. Nothing is written about them: B2BKing's
 * notes on that person are answered here, and what it would remember about them is not kept.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

if ( ! class_exists( 'WP_CLI' ) || ! preg_match( '/^(\d+):(\d+)$/', (string) getenv( 'CETECH_BUYER' ), $cetech_buyer ) ) {
	return;
}
$cetech_buyer_says = array( 'b2bking_customergroup' => $cetech_buyer[2], 'b2bking_b2buser' => 'yes' );
WP_CLI::add_wp_hook( 'determine_current_user', fn() => (int) $cetech_buyer[1], 99 );
WP_CLI::add_wp_hook(
	'get_user_metadata',
	fn( $value, $user, $key ) => (int) $user === (int) $cetech_buyer[1] && isset( $cetech_buyer_says[ $key ] ) ? array( $cetech_buyer_says[ $key ] ) : $value,
	10,
	3
);
// Writing about the administrator, and B2BKing's own short memory, are both turned away.
WP_CLI::add_wp_hook( 'update_user_metadata', fn( $check, $user ) => (int) $user === (int) $cetech_buyer[1] ? false : $check, 10, 2 );
WP_CLI::add_wp_hook( 'add_user_metadata', fn( $check, $user ) => (int) $user === (int) $cetech_buyer[1] ? false : $check, 10, 2 );
WP_CLI::add_wp_hook(
	'shutdown',
	function () use ( $cetech_buyer ) {
		global $wpdb;
		$names = $wpdb->get_col( $wpdb->prepare( "SELECT option_name FROM {$wpdb->options} WHERE option_name LIKE %s AND option_name LIKE %s", '\_transient\_%b2bking%', '%' . $wpdb->esc_like( '_' . $cetech_buyer[1] ) . '%' ) );
		foreach ( $names as $name ) {
			delete_transient( preg_replace( '/^_transient_(timeout_)?/', '', $name ) );
		}
	},
	99
);
