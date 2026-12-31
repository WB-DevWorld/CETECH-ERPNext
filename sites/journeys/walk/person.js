// One member of staff who stays signed in and is told one act at a time, each act counted. See README.md.
//
//   node person.js <role> <port>            then, from another window:
//   curl -s localhost:<port> -d '{"press": "Receive the goods"}'
//
//   {"press": "<words>", "kind": "button", "nth": 0}   the first control in sight with these words
//   {"type": ["<label>", "<text>"]}                    into the box with that label or grey words
//   {"choose": ["<label>", "<option>"]}
//   {"key": "Enter"}   {"back": 1}   {"scroll": "bottom"}   {"wait": 2000}
//   {"look": 1}        a picture and what is dark on the screen
//   {"words": 1}       the page's words
//   {"count": 1}       the sum so far, and every act with how the person came to it
//   {"end": 1}
//
// Of every press it writes down how the person could know to make it: it was the one dark button, a dark
// button among several, a line of the person's own list, or something the person had to find. Do the same
// task on two versions of the apps, in the same way, and compare the two sums.
const http = require('http');
const { Staff } = require('./staff');

const HELD = 100; // milliseconds: a hand holds the mouse about this long, and pages do lose such a press
const LIST_LINES = '.pim-row, .cb-row, .cb-way, .list-row';

const darkButtons = () => {
  const inSight = (el) => {
    const box = el.getBoundingClientRect();
    if (!box.width || box.bottom < 0 || box.top > innerHeight || getComputedStyle(el).visibility === 'hidden') return false;
    const top = document.elementFromPoint(
      Math.min(innerWidth - 1, Math.max(0, box.left + box.width / 2)),
      Math.min(innerHeight - 1, Math.max(0, box.top + box.height / 2)),
    );
    return Boolean(top) && (el.contains(top) || top.contains(el));
  };
  const dark = (el) => {
    const [r, g, b, a = 1] = (getComputedStyle(el).backgroundColor.match(/[\d.]+/g) || [255, 255, 255]).map(Number);
    return a > 0.9 && r * 0.3 + g * 0.59 + b * 0.11 < 70;
  };
  return [...document.querySelectorAll('button, a.btn')]
    .filter((el) => !el.disabled && dark(el) && inSight(el))
    .map((el) => el.innerText.trim().replace(/\s+/g, ' '))
    .filter(Boolean);
};

const printOf = (page) =>
  page
    .evaluate(() => {
      const shown = (all) => [...document.querySelectorAll(all)].filter((el) => el.offsetParent || el.classList.contains('show'));
      return [location.href, shown('.page-container, .modal.show, .desk-alert').map((el) => el.innerText).join('').length, shown('input, textarea').length].join('|');
    })
    .catch(() => 'the page is changing');

(async () => {
  const [role, port] = process.argv.slice(2);
  if (!role || !port) throw new Error('node person.js <role> <port>');
  const staff = await Staff.open(role, { width: 1366, height: 900, name: `person-${role}` });
  await staff.signIn();
  const acts = [];

  const press = async (ask) => {
    const found = await staff.find(ask.press, { kind: ask.kind, nth: ask.nth || 0, exact: ask.exact });
    if (!found) throw new Error(`not in sight: ${ask.press}`);
    const button = found.locator;
    const words = (await button.innerText().catch(() => '')).trim().replace(/\s+/g, ' ') || ask.press;
    const box = await button.boundingBox();
    const out = !box || box.y < 0 || box.y + box.height > 900;
    if (out) await button.scrollIntoViewIfNeeded();
    const dark = await staff.page.evaluate(darkButtons);
    const line = await button.evaluate((el, lines) => Boolean(el.closest(lines)), LIST_LINES);
    const led = dark.includes(words) ? (dark.length === 1 ? 'the one dark button' : 'a dark button among several') : line ? 'a line of the own list' : 'found alone';
    await button.click({ delay: HELD });
    return { did: 'press', words: words.slice(0, 90), led, scrolled: out };
  };

  const act = async (ask) => {
    const before = await printOf(staff.page);
    const address = staff.page.url();
    let note = null;
    if (ask.press) note = await press(ask);
    else if (ask.type) note = (await staff.type(...ask.type), { did: 'type', words: ask.type[0] });
    else if (ask.choose) note = (await staff.choose(...ask.choose), { did: 'choose', words: ask.choose[0] });
    else if (ask.key) note = (await staff.key(ask.key), { did: 'key', words: ask.key });
    else if (ask.back) note = (await staff.back(), { did: 'back', words: '' });
    else if (ask.scroll) note = (await staff.scroll(ask.scroll), { did: 'scroll', words: '' });
    if (ask.wait) await staff.page.waitForTimeout(ask.wait);
    await staff.settle();
    if (note) {
      note.nothing_happened = note.did === 'press' && before === (await printOf(staff.page));
      note.other_page = address !== staff.page.url();
      acts.push(note);
    }
    const { picture } = await staff.look(String(ask.press || 'look').replace(/[^a-z0-9]+/gi, '-').slice(0, 40));
    return { ...note, page: new URL(staff.page.url()).pathname, dark: await staff.page.evaluate(darkButtons), picture };
  };

  const count = () => {
    const presses = acts.filter((one) => one.did === 'press');
    const led = {};
    for (const one of presses) led[one.led] = (led[one.led] || 0) + 1;
    return {
      presses: presses.length,
      led,
      nothing_happened: presses.filter((one) => one.nothing_happened).length,
      typed: acts.filter((one) => ['type', 'choose'].includes(one.did)).length,
      went_back: acts.filter((one) => one.did === 'back').length,
      had_to_scroll: acts.filter((one) => one.scrolled || one.did === 'scroll').length,
      pages: acts.filter((one) => one.other_page).length,
      acts,
    };
  };

  const answer = async (ask) => {
    if (ask.count) return count();
    if (ask.words) return { words: await staff.words() };
    return act(ask);
  };

  http
    .createServer((request, response) => {
      let body = '';
      request.on('data', (part) => (body += part));
      request.on('end', async () => {
        const ask = JSON.parse(body || '{}');
        const said = ask.end ? 'signed out' : await answer(ask).catch((error) => ({ failed: String(error.message).slice(0, 300) }));
        response.end(`${JSON.stringify(said, null, 1)}\n`);
        if (ask.end) await staff.close().then(() => process.exit(0));
      });
    })
    .listen(Number(port), '127.0.0.1', () => console.log(`${role} is signed in and waits for the first act on port ${port}`));
})();
