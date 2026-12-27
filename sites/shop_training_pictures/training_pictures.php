<?php
/**
 * Lists every address of the training site that this shop's database still names, and copies the pictures
 * among them into this shop's own uploads folder, at the same place. It changes no text: `wp search-replace`
 * does that afterwards (see README.md).
 *
 *   wp eval-file training_pictures.php https://training.example/ look
 *   wp eval-file training_pictures.php https://training.example/ copy
 *
 * `look` writes nothing. `copy` writes only files that are missing here; a file that is here already is never
 * overwritten. A drawing (SVG) that holds a script is not copied.
 */
global $wpdb;
$from = rtrim( $args[0] ?? '', '/' );
$copy = ( $args[1] ?? 'look' ) === 'copy';
if ( ! preg_match( '~^https?://[^/]+~', $from ) || 0 === strpos( home_url( '/' ), $from . '/' ) ) {
	WP_CLI::error( 'Name the training address first, for example https://training.example/ . It is never this shop itself.' );
}
$bare  = preg_replace( '~^https?://~', '', $from );
$found = array();
$where = array(
	array( $wpdb->posts, 'ID', 'post_content', "post_type <> 'revision'" ),
	array( $wpdb->posts, 'ID', 'post_excerpt', "post_type <> 'revision'" ),
	array( $wpdb->postmeta, 'meta_id', 'meta_value', '1=1' ),
	array( $wpdb->termmeta, 'meta_id', 'meta_value', '1=1' ),
	array( $wpdb->term_taxonomy, 'term_taxonomy_id', 'description', '1=1' ),
	array( $wpdb->options, 'option_id', 'option_value', "option_name NOT LIKE '%transient%'" ),
);
foreach ( $where as list( $table, $id, $column, $only ) ) {
	foreach ( array( $bare, str_replace( '/', '\/', $bare ) ) as $spelling ) {
		$rows = $wpdb->get_results( $wpdb->prepare( "SELECT $id AS id, $column AS text FROM $table WHERE $only AND $column LIKE %s", '%' . $wpdb->esc_like( $spelling ) . '%' ) ); // phpcs:ignore
		foreach ( $rows as $row ) {
			preg_match_all( '~' . preg_quote( $bare, '~' ) . '(?![a-z0-9.\-])[^\s"\'<>()\\\\,;&]*~i', str_replace( '\/', '/', $row->text ), $all );
			foreach ( array_unique( $all[0] ) as $address ) {
				$found[ $address ][] = "$table.$column $row->id";
			}
		}
	}
}
ksort( $found );
$base  = wp_get_upload_dir()['basedir'];
$tally = array( 'here already' => 0, 'copied' => 0, 'missing here' => 0, 'NOT COPIED' => 0 );
foreach ( $found as $address => $places ) {
	$places = array_unique( $places );
	$says   = 'a link, not a picture';
	if ( preg_match( '~^' . preg_quote( $bare, '~' ) . '/wp-content/uploads/([^?#]+\.(?:svg|jpe?g|png|webp|gif|avif|ico))~i', $address, $m ) && false === strpos( $m[1], '..' ) ) {
		$file = $base . '/' . rawurldecode( $m[1] );
		if ( file_exists( $file ) ) {
			$says = 'here already';
		} elseif ( ! $copy ) {
			$says = 'missing here';
		} else {
			$answer = wp_remote_get( "$from/wp-content/uploads/$m[1]", array( 'timeout' => 60 ) );
			$body   = is_wp_error( $answer ) ? '' : wp_remote_retrieve_body( $answer );
			$svg    = preg_match( '~\.svg$~i', $file );
			$right  = 200 === (int) wp_remote_retrieve_response_code( $answer ) && '' !== $body
				&& ( $svg ? false !== stripos( $body, '<svg' ) && ! preg_match( '~<script|javascript:|<foreignObject|\son[a-z]+\s*=~i', $body ) : false !== @getimagesizefromstring( $body ) );
			if ( $right && wp_mkdir_p( dirname( $file ) ) && false !== file_put_contents( $file, $body ) ) {
				$says = 'copied';
			} else {
				$says = 'NOT COPIED';
				$why  = is_wp_error( $answer ) ? $answer->get_error_message() : 'answer ' . wp_remote_retrieve_response_code( $answer ) . ', ' . strlen( $body ) . ' bytes' . ( $right ? ', the folder cannot be written' : ', not a clean picture' );
				WP_CLI::warning( "$address: $why" );
			}
		}
		++$tally[ $says ];
	}
	WP_CLI::line( str_pad( $says, 24 ) . $address . '   in ' . count( $places ) . ' place(s): ' . implode( ', ', array_slice( $places, 0, 4 ) ) );
}
WP_CLI::line( '' );
foreach ( $tally as $what => $count ) {
	WP_CLI::line( "$what: $count" );
}
if ( $tally['NOT COPIED'] ) {
	WP_CLI::error( 'Some pictures were not copied. Change no address yet: customers would see an empty place.' );
}
