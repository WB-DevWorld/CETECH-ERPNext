<?php
/**
 * Plugin Name: Sample pictures from this shop's own folder (test shops only)
 * Description: A test shop that may call no outside address still gets the pictures of the sample products: they are read from its own uploads folder.
 * Version: 1.0.0
 * License: MIT
 *
 * For a test shop that is a copy of the real one and has WP_HTTP_BLOCK_EXTERNAL on. It goes into
 * wp-content/mu-plugins/ while samples are sent, and is taken out afterwards.
 *
 * WordPress asks here before it calls anybody:
 * - a picture under another shop's /wp-content/uploads/ is answered with the same file of this shop's uploads;
 * - a picture of this repository's sites/sample_products/pictures/ with the one in uploads/sample-products/;
 * - every other address goes on as before, and one of these two is never called: a missing file is an error
 *   that names it.
 *
 * It does nothing until a person says at the test shop that this is the one, and nothing at a shop with another
 * address, so a copied database or file does no harm:
 *
 *   wp option update cetech_sample_pictures_for "$(wp option get home)"
 *
 * Copyright (c) 2026, CETECH Ghana.
 */

defined( 'ABSPATH' ) || exit;

add_filter( 'pre_http_request', 'cetech_sample_picture', 5, 3 );

/** The file in this shop's uploads that stands for an address, or '' when the address is none of ours. */
function cetech_sample_picture_file( $url ) {
	$parts = wp_parse_url( $url );
	if ( empty( $parts['host'] ) || empty( $parts['path'] ) || wp_parse_url( home_url(), PHP_URL_HOST ) === $parts['host'] ) {
		return '';
	}
	$path = rawurldecode( $parts['path'] );
	if ( ! preg_match( '~\.(jpe?g|png|webp|gif)$~i', $path ) || false !== strpos( $path, '..' ) ) {
		return '';
	}
	if ( preg_match( '~/sites/sample_products/pictures/([\w.-]+)$~', $path, $found ) ) {
		return 'sample-products/' . $found[1];
	}
	return preg_match( '~/wp-content/uploads/(.+)$~', $path, $found ) ? $found[1] : '';
}

/** Answers WordPress in the place of the outside address, as a download to a file or as a body. */
function cetech_sample_picture( $answer, $args, $url ) {
	if ( false !== $answer || untrailingslashit( home_url() ) !== untrailingslashit( (string) get_option( 'cetech_sample_pictures_for' ) ) ) {
		return $answer;
	}
	$name = cetech_sample_picture_file( $url );
	if ( '' === $name ) {
		return $answer;
	}
	$folder = realpath( wp_get_upload_dir()['basedir'] );
	$file   = realpath( $folder . '/' . $name );
	if ( ! $file || 0 !== strpos( $file, $folder . '/' ) || ! is_file( $file ) ) {
		return new WP_Error( 'cetech_sample_picture', "This test shop calls no outside address, and its own uploads folder has no $name." );
	}
	$streamed = ! empty( $args['stream'] ) && ! empty( $args['filename'] );
	if ( $streamed && ! copy( $file, $args['filename'] ) ) {
		return new WP_Error( 'cetech_sample_picture', "$name could not be copied." );
	}
	return array(
		'headers'  => array(
			'content-type'   => (string) wp_check_filetype( $file )['type'],
			'content-length' => (string) filesize( $file ),
		),
		'body'     => $streamed ? '' : file_get_contents( $file ),
		'response' => array( 'code' => 200, 'message' => 'OK' ),
		'cookies'  => array(),
		'filename' => $streamed ? $args['filename'] : null,
	);
}
