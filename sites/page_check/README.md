# Page check: the staff pages in a real browser

It opens twelve pages of the PIM, the store app and ERPNext's own forms as an editor, a reviewer and a manager, **on a test site**, and fails when:

- a page has a script error, does not open, or gets an error from the server;
- script that somebody typed into a product runs. The test product has it in its name, texts and details, once saved the normal way and once put straight into the database;
- a script or style file comes uncompressed, or a built file may not be kept for a year;
- our own shared files weigh more than 60 KB on the wire. They were 41 KB of 1,290 KB on 25 December 2026. The rest is Frappe's and ERPNext's.

The [Integration](../../.github/workflows/integration.yml) workflow runs it on every suite image, after the two suites, so before a release reaches a site. It needs PIM 0.35.0 and Bridge 0.29.0 or later, and fails on an older image.

By hand, on a throwaway bench whose site has `allow_tests`:

```bash
# in the bench container, from the sites folder
PAGE_PASSWORD=<made up> ../env/bin/python prepare.py <test site> --this-is-a-test-site   # prints the product's code
# from a machine with Chrome
npm ci
PAGE_BASE=http://<address>:8080 PAGE_PASSWORD=<the same> node check.js <product code>
```

`PAGE_BROWSER=<path>` when Chrome is somewhere else. It takes about half a minute.

It does not look at how a page is laid out, at a phone, or at pages it does not name: add a page to `PAGES` in `check.js`. Live updates are not running, so their errors are left out. A real site also has a proxy in front, which can change how long files are kept.
