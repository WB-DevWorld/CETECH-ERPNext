<?php
/**
 * Changes the text of one page of a WordPress shop by a written plan, with a way back. README.md says how a plan
 * is written.
 *
 *   wp eval-file page_text.php look <plan>
 *   wp eval-file page_text.php do   <plan> <file for the way back>
 *   wp eval-file page_text.php undo <the same file>
 *
 * "look" changes nothing. "do" writes the old text into the file first, and changes nothing when the page is not
 * the one the plan was written for.
 *
 * Copyright (c) 2026, CETECH Ghana. License: MIT.
 */

defined( 'ABSPATH' ) || exit;

if ( ! function_exists( 'cetech_page_text' ) ) {

	function cetech_page_refuse( $why ) {
		WP_CLI::error( "$why Nothing was changed." );
	}

	function cetech_page_read( $file ) {
		$said = $file && is_readable( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
		is_array( $said ) || cetech_page_refuse( "The file \"$file\" cannot be read." );
		return $said;
	}

	function cetech_page_of( $id, $slug ) {
		$page = get_post( (int) $id );
		if ( ! $page || 'page' !== $page->post_type || $slug !== $page->post_name ) {
			cetech_page_refuse( "Page $id is not \"$slug\" at this shop." );
		}
		return $page;
	}

	/** The text as the plan wants it, from the text that stands there now. */
	function cetech_page_new_text( $plan, $now ) {
		if ( isset( $plan['made_for'] ) && hash( 'sha256', $now ) !== $plan['made_for'] ) {
			cetech_page_refuse( 'The page is not the one the plan was written for: somebody changed it since.' );
		}
		if ( isset( $plan['content'] ) ) {
			isset( $plan['made_for'] ) || cetech_page_refuse( 'A plan with a whole new text needs "made_for".' );
			return $plan['content'];
		}
		$text = $now;
		foreach ( $plan['replace'] ?? array() as $n => $step ) {
			$found = substr_count( $text, $step['from'] );
			if ( ( $step['times'] ?? 1 ) !== $found ) {
				cetech_page_refuse( 'Step ' . ( $n + 1 ) . " of the plan looks for \"" . mb_substr( wp_strip_all_tags( $step['from'] ), 0, 80 ) . "\" and finds it $found times." );
			}
			$text = str_replace( $step['from'], $step['to'], $text );
		}
		return $text;
	}

	/** The words a visitor reads, line by line. */
	function cetech_page_lines( $text ) {
		$text = preg_replace( array( '/<!--.*?-->/s', '#</(p|li|h[1-6]|td|th|div)>|<br\s*/?>#' ), array( '', "\n" ), $text );
		return array_values( array_filter( array_map( 'trim', explode( "\n", html_entity_decode( wp_strip_all_tags( $text ), ENT_QUOTES ) ) ) ) );
	}

	function cetech_page_say_difference( $before, $after ) {
		$old = cetech_page_lines( $before );
		$new = cetech_page_lines( $after );
		foreach ( array_diff( $old, $new ) as $line ) {
			WP_CLI::log( "- $line" );
		}
		foreach ( array_diff( $new, $old ) as $line ) {
			WP_CLI::log( "+ $line" );
		}
	}

	/** Writes the text exactly as given. WordPress cleans what nobody signed in saves, and would cut a theme's own blocks. */
	function cetech_page_write( $id, $text ) {
		kses_remove_filters();
		$done = wp_update_post( wp_slash( array( 'ID' => $id, 'post_content' => $text ) ), true );
		clean_post_cache( $id );
		return ! is_wp_error( $done ) && get_post( $id )->post_content === $text;
	}

	function cetech_page_text( $args ) {
		$word = $args[0] ?? '';
		if ( 'undo' === $word ) {
			$kept = cetech_page_read( $args[1] ?? '' );
			home_url() === ( $kept['shop'] ?? '' ) || cetech_page_refuse( 'This way back belongs to another shop.' );
			$page = cetech_page_of( $kept['page'], $kept['slug'] );
			if ( hash( 'sha256', $page->post_content ) !== $kept['left_as'] ) {
				cetech_page_refuse( 'Somebody changed the page since. Its earlier texts are under Revisions in the editor.' );
			}
			cetech_page_write( $page->ID, $kept['before'] ) || WP_CLI::error( 'WordPress did not keep the old text as it was. Look at Revisions in the editor.' );
			WP_CLI::success( "The old text of {$page->post_name} is back." );
			return;
		}
		if ( ! in_array( $word, array( 'look', 'do' ), true ) ) {
			cetech_page_refuse( 'Say look, do or undo.' );
		}
		$plan  = cetech_page_read( $args[1] ?? '' );
		$page  = cetech_page_of( $plan['page'] ?? 0, $plan['slug'] ?? '' );
		$now   = $page->post_content;
		$after = cetech_page_new_text( $plan, $now );
		$after !== $now || cetech_page_refuse( 'The page says this already.' );
		WP_CLI::log( "{$page->post_name}, page {$page->ID}, last changed {$page->post_modified}, text " . hash( 'sha256', $now ) );
		cetech_page_say_difference( $now, $after );
		if ( 'look' === $word ) {
			return;
		}
		$file = $args[2] ?? '';
		if ( ! $file || file_exists( $file ) ) {
			cetech_page_refuse( 'Say a file for the way back that is not there yet.' );
		}
		$kept = wp_json_encode( array( 'shop' => home_url(), 'page' => $page->ID, 'slug' => $page->post_name, 'left_as' => hash( 'sha256', $after ), 'before' => $now ) );
		if ( false === $kept || false === file_put_contents( $file, $kept ) || json_decode( file_get_contents( $file ), true )['before'] !== $now ) {
			cetech_page_refuse( "The way back could not be written to $file." );
		}
		if ( ! cetech_page_write( $page->ID, $after ) ) {
			$back = cetech_page_write( $page->ID, $now );
			WP_CLI::error( 'WordPress did not keep the text as the plan has it. ' . ( $back ? 'The old text is back.' : 'The old text could not be put back either: look at Revisions in the editor.' ) );
		}
		WP_CLI::success( "Done. Look at the page as a guest. Way back: undo $file" );
	}
}

cetech_page_text( $args ?? array() );
