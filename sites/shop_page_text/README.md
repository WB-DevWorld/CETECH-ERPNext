# Changing the words of a shop's page, with a way back

For the pages a customer agrees to or relies on before paying (returns, delivery, payment), when they no longer say what the checkout does. `page_text.php` changes one page of a WordPress shop by a written plan and can take it back. For a page somebody can edit in ten minutes by hand, the editor is quicker; the program is for a change that is read and approved beforehand, tried on a copy, and then made on the real shop exactly so.

| Word | What it does |
|---|---|
| `look <plan>` | Shows the lines that would go (`-`) and come (`+`). Changes nothing. |
| `do <plan> <file>` | Writes the old text into the file, then changes the page and reads it back. |
| `undo <file>` | Puts the old text back, unless somebody changed the page since. |

A plan is a JSON file for one page, named by its number and its address, so that it can never land on another page:

```json
{
  "page": 12,
  "slug": "payment-and-delivery",
  "replace": [
    {"from": "<p>Flat fee of 25.</p>", "to": "<p>The fee is shown at the checkout.</p>"}
  ]
}
```

Each `from` has to stand in the page exactly once (or `"times"` times); otherwise nothing at all is changed. A page can also be given a whole new text with `"content"`. Then `"made_for"` is compulsory: the SHA-256 of the text the plan was written for, which `look` and `do` print. If somebody edited the page in the meantime, the plan is refused.

**Why not `wp post update`:** WordPress cleans the text that nobody signed in saves, and takes out parts of a theme's own blocks (drawings, form boxes, style values) without a word. The program switches that off for its one write and compares what was kept, letter for letter.

On a real shop: the owner has read the new words and said yes, a backup, the copy first, `look` before `do`, the file for the way back outside the folder the web server shows. WordPress keeps the earlier text under **Revisions** too. Then open the page as a guest; a page cache or Cloudflare may still show the old one.

## Tried

`try.php` makes a page with a theme's block on a practice shop, walks every word and what is refused, and removes it again. Fourteen lines have to say ok (28 December 2026, WordPress 7.2).

```bash
docker cp sites/shop_page_text woo-shop:/tmp/page
docker exec -u www-data -w /var/www/html -e THIS_IS_A_PRACTICE_SHOP=yes woo-shop \
  php -d memory_limit=1G /usr/local/bin/wp-cli.phar eval-file /tmp/page/try.php /tmp
```
