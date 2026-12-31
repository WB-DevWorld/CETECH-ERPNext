<?php
/**
 * Reads, from inside a WooCommerce test shop, whom it can reach: mail, money, other systems.
 * Changes nothing and prints no key: a secret is only said to be there, and whether it is a test one.
 * Run: wp eval-file read_shop.php <live shop's host> [<more hosts it must not reach>]
 */
$never = array_map( 'strtolower', $args ?? array() );
$bad   = 0;
$say   = function ( $kind, $what ) use ( &$bad ) {
	$bad += 'WRONG' === $kind ? 1 : 0;
	echo str_pad( $kind, 7 ), $what, "\n";
};
if ( ! $never ) {
	$say( 'WRONG', 'Name the live shop\'s host after the file, or nothing can be said about it.' );
	exit( 2 );
}

echo "== The shop\n";
$home = home_url();
$say( in_array( strtolower( wp_parse_url( $home, PHP_URL_HOST ) ), $never, true ) ? 'WRONG' : 'fine', "address $home" );
echo 'WordPress ', get_bloginfo( 'version' ), ', WooCommerce ', defined( 'WC_VERSION' ) ? WC_VERSION : 'NONE', ', theme ', wp_get_theme()->get( 'Name' ),
	', kind ', wp_get_environment_type(), ', database ', DB_HOST, ' / ', DB_NAME, "\n";
echo 'mail constants: ', implode( ', ', array_filter( array( 'WPMS_ON', 'WP_HTTP_BLOCK_EXTERNAL', 'DISABLE_WP_CRON' ), fn( $c ) => defined( $c ) && constant( $c ) ) ) ?: 'none', "\n";
foreach ( array_merge( (array) get_option( 'active_plugins' ), array_map( fn( $f ) => 'mu: ' . $f, array_keys( get_mu_plugins() ) ) ) as $plugin ) {
	echo "  plugin $plugin\n";
}

echo "== Mail\n";
$hooks = array();
foreach ( array( 'pre_wp_mail', 'phpmailer_init', 'wp_mail' ) as $hook ) {
	foreach ( $GLOBALS['wp_filter'][ $hook ]->callbacks ?? array() as $at ) {
		foreach ( $at as $one ) {
			$f = $one['function'];
			if ( is_array( $f ) && 'handle_multipart' === $f[1] ) {
				continue; // WooCommerce's own mails, one each
			}
			$hooks[] = $hook . ' ' . ( is_array( $f ) ? ( is_object( $f[0] ) ? get_class( $f[0] ) : $f[0] ) . '::' . $f[1] : ( is_string( $f ) ? $f : 'closure' ) );
		}
	}
}
echo 'who touches mail: ', $hooks ? implode( '; ', $hooks ) : 'nobody', "\n";
$stopped = apply_filters( 'pre_wp_mail', null, array( 'to' => 'nobody@example.test', 'subject' => 'x', 'message' => 'x', 'headers' => '', 'attachments' => array() ) );
$say( null === $stopped ? 'LOOK' : 'fine', null === $stopped ? 'no filter stops mail before it leaves: see the constants, the mail plugin and the server' : 'mail is stopped before it leaves' );

echo "== Money\n";
if ( function_exists( 'WC' ) ) {
	foreach ( WC()->payment_gateways()->payment_gateways() as $gateway ) {
		if ( 'yes' !== $gateway->enabled ) {
			continue;
		}
		$held = array();
		foreach ( (array) $gateway->settings as $key => $value ) {
			if ( is_string( $value ) && preg_match( '/^(sk|pk|rk)_(live|test)_/', $value, $m ) ) {
				$held[] = "$key " . $m[2];
				if ( 'live' === $m[2] ) {
					$say( 'WRONG', "{$gateway->id} holds a LIVE key in $key" );
				}
			} elseif ( preg_match( '/^(test_?mode|sandbox|mode|environment)$/', $key ) ) {
				$held[] = "$key = $value";
			}
		}
		$say( 'LOOK', "way to pay on: {$gateway->id} \"{$gateway->title}\"" . ( $held ? ' (' . implode( ', ', $held ) . ')' : '' ) );
	}
}

echo "== Whom it tells\n";
if ( class_exists( 'WC_Data_Store' ) ) {
	foreach ( WC_Data_Store::load( 'webhook' )->search_webhooks( array( 'limit' => -1 ) ) as $id ) {
		$hook = wc_get_webhook( $id );
		$host = strtolower( (string) wp_parse_url( $hook->get_delivery_url(), PHP_URL_HOST ) );
		$say( in_array( $host, $never, true ) && 'active' === $hook->get_status() ? 'WRONG' : 'LOOK', "message $id {$hook->get_topic()} to $host, {$hook->get_status()}" );
	}
}

echo "== Settings that name a live system or hold a live key\n";
global $wpdb;
foreach ( array_merge( array_map( fn( $h ) => "/$h", $never ), array( 'sk_live_', 'pk_live_', 'rk_live_' ) ) as $word ) {
	$names = $wpdb->get_col( $wpdb->prepare( "SELECT option_name FROM {$wpdb->options} WHERE option_value LIKE %s AND option_name NOT LIKE %s ORDER BY option_name LIMIT 60", '%' . $wpdb->esc_like( $word ) . '%', '%transient%' ) );
	$say( ! $names ? 'fine' : ( str_contains( $word, '_live_' ) ? 'WRONG' : 'LOOK' ), "$word: " . ( $names ? implode( ', ', $names ) : 'in no setting' ) );
}

echo "== What stands there\n";
foreach ( array( 'product', 'product_variation' ) as $type ) {
	echo $type, ': ', wp_json_encode( array_filter( array_map( 'intval', (array) wp_count_posts( $type ) ) ) ), "\n";
}
echo $bad ? "\n$bad WRONG: nothing is switched on here until each is put right\n" : "\nNothing wrong. Each LOOK is for a person.\n";
exit( $bad ? 1 : 0 );
