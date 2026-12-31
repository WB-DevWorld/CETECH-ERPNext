<?php
/**
 * Tries page_text.php on a practice shop, never on a real one, with a page it makes and removes again.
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
	$line = 'eval-file ' . implode( ' ', array_map( 'escapeshellarg', array_merge( array( __DIR__ . '/page_text.php' ), $words ) ) );
	$said = WP_CLI::runcommand( $line, array( 'launch' => true, 'return' => 'all', 'exit_error' => false ) );
	wp_cache_flush();
	return (object) array( 'fine' => 0 === $said->return_code, 'text' => $said->stdout . $said->stderr );
};
$plan = "$folder/page_text_plan.json";
$back = "$folder/page_text_back.json";
@unlink( $back ); // phpcs:ignore

// What a theme's blocks bring with them, and WordPress takes out when nobody is signed in.
$theme = '<!-- wp:wd/title {"css":"a\u0022b","x":"C:\\\\d"} --><div style="display:grid;--wd-gap:3px" data-x="1"><svg viewBox="0 0 1 1"><path d="M0 0"/></svg><input type="text" value="é ₵ \'"/></div><!-- /wp:wd/title -->';
$text  = $theme . "\n<!-- wp:paragraph --><p>Flat fee of GH₵ 25.</p><!-- /wp:paragraph -->\n<!-- wp:paragraph --><p>We are closed on Sundays.</p><!-- /wp:paragraph -->";
kses_remove_filters();
$id = wp_insert_post( wp_slash( array( 'post_type' => 'page', 'post_status' => 'publish', 'post_title' => 'Page text try', 'post_name' => 'page-text-try', 'post_content' => $text ) ) );
$now   = fn() => get_post( $id )->post_content;
$write = fn( $values ) => file_put_contents( $plan, wp_json_encode( array_merge( array( 'page' => $id, 'slug' => 'page-text-try' ), $values ) ) );

try {
	$check( 'the practice page holds the theme\'s own block', $text === $now() );
	$fee = array( 'from' => '<p>Flat fee of GH₵ 25.</p>', 'to' => '<p>The fee is shown at the checkout.</p>' );

	$write( array( 'replace' => array( $fee ) ) );
	$said = $run( 'look', $plan );
	$check( 'look shows the old and the new line, and changes nothing', $said->fine && str_contains( $said->text, '- Flat fee of GH₵ 25.' ) && str_contains( $said->text, '+ The fee is shown' ) && ! str_contains( $said->text, 'Sundays' ) && $text === $now() );
	$check( 'do without a file for the way back is refused', ! $run( 'do', $plan )->fine && $text === $now() );
	$said  = $run( 'do', $plan, $back );
	$after = str_replace( $fee['from'], $fee['to'], $text );
	$check( 'do changes that line and not one letter beside it', $said->fine && $after === $now() );
	$check( 'a second time is refused, because the line is gone', ! $run( 'do', $plan, "$back.2" )->fine && ! file_exists( "$back.2" ) );
	$check( 'WordPress keeps the earlier text under Revisions', count( wp_get_post_revisions( $id ) ) > 0 );

	wp_update_post( wp_slash( array( 'ID' => $id, 'post_content' => "$after<p>By a person</p>" ) ) );
	$check( 'undo leaves alone what somebody changed since', ! $run( 'undo', $back )->fine && "$after<p>By a person</p>" === $now() );
	wp_update_post( wp_slash( array( 'ID' => $id, 'post_content' => $after ) ) );
	$check( 'undo brings back the old text, letter for letter', $run( 'undo', $back )->fine && $text === $now() );
	unlink( $back );

	$write( array( 'replace' => array( $fee, array( 'from' => 'not there', 'to' => 'x' ) ) ) );
	$check( 'a plan of which one step does not fit changes nothing', ! $run( 'do', $plan, $back )->fine && $text === $now() && ! file_exists( $back ) );
	$write( array( 'replace' => array( $fee ), 'slug' => 'another-page' ) );
	$check( 'a plan for another page is refused', ! $run( 'do', $plan, $back )->fine && $text === $now() );
	$write( array( 'content' => '<p>New</p>' ) );
	$check( 'a whole new text without "made_for" is refused', ! $run( 'do', $plan, $back )->fine && $text === $now() );
	$write( array( 'content' => '<p>New</p>', 'made_for' => hash( 'sha256', 'other' ) ) );
	$check( 'a whole new text for a page that was changed is refused', ! $run( 'do', $plan, $back )->fine && $text === $now() );
	$write( array( 'content' => '<p>New "text" with \\ in it</p>', 'made_for' => hash( 'sha256', $text ) ) );
	$check( 'a whole new text goes on', $run( 'do', $plan, $back )->fine && '<p>New "text" with \\ in it</p>' === $now() );
	$check( 'and comes off again', $run( 'undo', $back )->fine && $text === $now() );
} finally {
	wp_delete_post( $id, true );
	@unlink( $plan ); // phpcs:ignore
	@unlink( $back ); // phpcs:ignore
}
$wrong ? WP_CLI::error( "$wrong wrong." ) : WP_CLI::success( 'All as it should be.' );
