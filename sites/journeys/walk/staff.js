// A member of staff at the practice system, in a real browser. See README.md.
//
// It signs in through the ordinary sign-in page with one login of the practice system, presses only what a
// person can see, found by its words, counts the presses and keeps a picture after each one. It never calls
// the server itself and never opens an inside address, except with `link`, which is the test of a direct
// link and is written down as one.
//
// The pictures and the record of the walk go to the folder in WALK_OUT, which must lie outside this
// repository: the pictures show practice records and are private.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const HOST = process.env.WALK_HOST || 'journeys.localhost';
const SITE = `http://${HOST}:8000`;
const PASSWORD = process.env.WALK_PASSWORD || 'journeys-0001'; // the practice system's, from prepare.py
const REPOSITORY = path.resolve(__dirname, '..', '..', '..');

// A grey drawing for the practice products' pictures, whose addresses are made up.
const STAND_IN =
  '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600"><rect width="600" height="600" fill="#d9dde3"/>' +
  '<circle cx="300" cy="260" r="110" fill="#aab2bd"/><rect x="170" y="400" width="260" height="60" rx="12" fill="#aab2bd"/></svg>';

function outFolder() {
  const folder = process.env.WALK_OUT;
  if (!folder) throw new Error('Set WALK_OUT to a private folder for the pictures, outside the repository.');
  const full = path.resolve(folder);
  if (full === REPOSITORY || full.startsWith(REPOSITORY + path.sep)) {
    throw new Error('WALK_OUT lies inside the repository. The pictures are private: choose a folder outside it.');
  }
  fs.mkdirSync(full, { recursive: true });
  return full;
}

function slug(words) {
  return String(words).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'x';
}

class Staff {
  // role: the part of the login before the @, such as editor or storekeeper.
  static async open(role, { width = 1280, height = 900, name } = {}) {
    const address = process.env.WALK_ADDRESS;
    if (!address) throw new Error('Set WALK_ADDRESS to the address of the bench container (docker inspect).');
    const staff = new Staff();
    staff.role = role;
    staff.name = name || `${role}_${width}`;
    staff.out = outFolder();
    staff.presses = 0; // what a person pressed: buttons, links, rows, tabs
    staff.entries = 0; // what a person typed or chose
    staff.moves = 0; // the browser's own Back, Forward and refresh
    staff.pictures = 0;
    staff.errors = [];
    staff.record = [];
    staff.browser = await chromium.launch({ args: [`--host-resolver-rules=MAP ${HOST} ${address}`, '--no-proxy-server'] });
    staff.context = await staff.browser.newContext({
      viewport: { width, height },
      hasTouch: width < 600,
      isMobile: width < 600,
    });
    const pictures = process.env.WALK_PICS;
    await staff.context.route(/example\.com/, (route) => {
      if (pictures) {
        const file = /carton|box|pack/.test(route.request().url()) ? 'b' : /lantern|torch|candle/.test(route.request().url()) ? 'c' : 'a';
        return route.fulfill({ status: 200, contentType: 'image/jpeg', body: fs.readFileSync(path.join(pictures, `${file}.jpg`)) });
      }
      return route.fulfill({ status: 200, contentType: 'image/svg+xml', body: STAND_IN });
    });
    staff.page = await staff.context.newPage();
    staff.page.on('pageerror', (error) => staff.errors.push(String(error).slice(0, 300)));
    staff.page.on('response', (response) => {
      if (response.status() >= 400 && !/favicon|socket\.io/.test(response.url())) {
        staff.errors.push(`${response.status()} ${response.url().replace(SITE, '').slice(0, 160)}`);
      }
    });
    staff.page.on('dialog', async (dialog) => {
      staff.errors.push(`browser box: ${dialog.type()} "${dialog.message().slice(0, 200)}"`);
      await dialog.dismiss().catch(() => {});
    });
    return staff;
  }

  async settle(ms = 900) {
    await this.page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
    await this.page.waitForTimeout(ms);
  }

  // The ordinary sign-in page: the two boxes and the button, by their words. With here: true the page is
  // not opened first, for a person whom a link has already sent to the sign-in page.
  async signIn({ here = false } = {}) {
    if (!here) await this.page.goto(`${SITE}/login`, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await this.page.getByRole('textbox', { name: 'Email' }).fill(`${this.role}@journeys.test`);
    await this.page.getByRole('textbox', { name: 'Password' }).fill(PASSWORD);
    await Promise.all([
      this.page.waitForURL((url) => !url.pathname.startsWith('/login'), { timeout: 60000 }),
      this.page.getByRole('button', { name: 'Continue' }).click(),
    ]);
    await this.settle(1500);
    return this.look('signed-in', { how: 'signed in' });
  }

  // Signed out, as after a night: the session is gone, the page stays as it was until the next press.
  async signedOut() {
    await this.context.clearCookies();
  }

  // The first visible text that fits, or '' when there is none. For reading where the screen says we are.
  async read(pattern) {
    const all = this.page.getByText(pattern);
    const count = await all.count();
    for (let i = 0; i < count; i += 1) {
      if (await all.nth(i).isVisible().catch(() => false)) return (await all.nth(i).innerText()).replace(/\s+/g, ' ').trim();
    }
    return '';
  }

  async sees(words, options = {}) {
    return Boolean(await this.find(words, options));
  }

  // Wait until these words can be seen, as a person waits for a page to finish. False when they never come.
  async waitFor(words, { kind = 'any', ms = 8000 } = {}) {
    const until = Date.now() + ms;
    while (Date.now() < until) {
      if (await this.find(words, { kind })) return true;
      await this.page.waitForTimeout(300);
    }
    return false;
  }

  // The first control with these words that a person can see. kind: button, link, tab, menuitem, option,
  // checkbox, radio, row, text, or any (tried in that order). Words in /slashes/ are a pattern.
  async find(words, { kind = 'any', exact = false, nth = 0, within } = {}) {
    const name = words instanceof RegExp ? words : /^\/.*\/[i]?$/.test(words) ? new RegExp(words.replace(/^\/|\/[i]?$/g, ''), 'i') : words;
    const root = within ? this.page.locator(within) : this.page;
    const kinds = kind === 'any' ? ['button', 'link', 'tab', 'menuitem', 'option', 'checkbox', 'radio', 'text'] : [kind];
    for (const one of kinds) {
      const all = one === 'text' ? root.getByText(name, { exact }) : root.getByRole(one, { name, exact });
      const count = await all.count();
      let seen = 0;
      for (let i = 0; i < count; i += 1) {
        if (await all.nth(i).isVisible().catch(() => false)) {
          if (seen === nth) return { locator: all.nth(i), kind: one, matches: count };
          seen += 1;
        }
      }
    }
    return null;
  }

  async press(words, options = {}) {
    const found = await this.find(words, options);
    if (!found) {
      const entry = await this.look(`no-${slug(words)}`, { how: `LOOKED FOR "${words}" (${options.kind || 'any'}) AND DID NOT FIND IT` });
      entry.missing = true;
      return entry;
    }
    await found.locator.scrollIntoViewIfNeeded().catch(() => {});
    await found.locator.click({ timeout: 10000 }).catch(async (error) => {
      this.errors.push(`press "${words}": ${String(error).split('\n')[0].slice(0, 200)}`);
    });
    this.presses += 1;
    await this.settle();
    return this.look(slug(words), { how: `pressed "${words}" (a ${found.kind}${found.matches > 1 ? `, ${found.matches} with these words` : ''})` });
  }

  // The box that belongs to these words: by its label, its grey words, or, where a form does not tie a label
  // to its box (ERPNext's own forms do not), the first box after the words as the page is read.
  async box(label, nth = 0) {
    const tries = [
      this.page.getByLabel(label, { exact: true }),
      this.page.getByLabel(label),
      this.page.getByPlaceholder(label),
      this.page.getByRole('textbox', { name: label }),
      this.page.getByRole('combobox', { name: label }),
    ];
    for (const all of tries) {
      const count = await all.count();
      let seen = 0;
      for (let i = 0; i < count; i += 1) {
        if (await all.nth(i).isVisible().catch(() => false)) {
          if (seen === nth) return { locator: all.nth(i), tied: true };
          seen += 1;
        }
      }
    }
    const texts = this.page.getByText(label, { exact: true });
    const count = await texts.count();
    let seen = 0;
    for (let i = 0; i < count; i += 1) {
      if (!(await texts.nth(i).isVisible().catch(() => false))) continue;
      const after = texts.nth(i).locator('xpath=following::*[self::input or self::textarea or self::select or @contenteditable="true"][1]');
      if (await after.isVisible().catch(() => false)) {
        if (seen === nth) return { locator: after, tied: false };
        seen += 1;
      }
    }
    return null;
  }

  // Two presses in a row on the same control, as an impatient hand does.
  async pressTwice(words, options = {}) {
    const found = await this.find(words, options);
    if (!found) {
      const entry = await this.look(`no-${slug(words)}`, { how: `LOOKED FOR "${words}" AND DID NOT FIND IT` });
      entry.missing = true;
      return entry;
    }
    await found.locator.scrollIntoViewIfNeeded().catch(() => {});
    await found.locator.dblclick({ timeout: 10000 }).catch((error) => this.errors.push(`press twice "${words}": ${String(error).split('\n')[0].slice(0, 200)}`));
    this.presses += 2;
    await this.settle(2000);
    return this.look(`twice-${slug(words)}`, { how: `pressed "${words}" twice in a row` });
  }

  // Type into the box with this label or these grey words.
  async type(label, text, { nth = 0, enter = false } = {}) {
    const found = await this.box(label, nth);
    if (!found) {
      const entry = await this.look(`no-box-${slug(label)}`, { how: `LOOKED FOR A BOX "${label}" AND DID NOT FIND IT` });
      entry.missing = true;
      return entry;
    }
    const box = found.locator;
    await box.scrollIntoViewIfNeeded().catch(() => {});
    await box.click({ timeout: 8000 }).catch((error) => this.errors.push(`box "${label}": ${String(error).split('\n')[0].slice(0, 160)}`));
    // Key by key, as a person types: some boxes listen for the keys and not for the finished text.
    await box.fill('').catch(() => {});
    await box.pressSequentially(text, { delay: 15 }).catch(async () => {
      await this.page.keyboard.type(text);
    });
    if (enter) await box.press('Enter');
    this.entries += 1;
    await this.settle();
    return this.look(`typed-${slug(label)}`, { how: `typed "${text}" into "${label}"${enter ? ' and Enter' : ''}${found.tied ? '' : ' (the label is not tied to its box; found as the first box after the words)'}` });
  }

  // Choose from a drop-down list that belongs to these words.
  async choose(label, option, { nth = 0 } = {}) {
    const found = await this.box(label, nth);
    if (!found) {
      const entry = await this.look(`no-list-${slug(label)}`, { how: `LOOKED FOR A LIST "${label}" AND DID NOT FIND IT` });
      entry.missing = true;
      return entry;
    }
    await found.locator.selectOption({ label: option }).catch((error) => this.errors.push(`list "${label}": ${String(error).split('\n')[0].slice(0, 160)}`));
    this.entries += 1;
    await this.settle();
    return this.look(`chose-${slug(label)}`, { how: `chose "${option}" in "${label}"${found.tied ? '' : ' (the label is not tied to its list)'}` });
  }

  async key(key) {
    await this.page.keyboard.press(key);
    this.entries += 1;
    await this.settle();
    return this.look(`key-${slug(key)}`, { how: `key ${key}` });
  }

  async back() {
    await this.page.goBack({ waitUntil: 'domcontentloaded', timeout: 30000 }).catch(() => {});
    this.moves += 1;
    await this.settle();
    return this.look('browser-back', { how: "the browser's Back" });
  }

  async forward() {
    await this.page.goForward({ waitUntil: 'domcontentloaded', timeout: 30000 }).catch(() => {});
    this.moves += 1;
    await this.settle();
    return this.look('browser-forward', { how: "the browser's Forward" });
  }

  async refresh() {
    await this.page.reload({ waitUntil: 'domcontentloaded', timeout: 60000 }).catch(() => {});
    this.moves += 1;
    await this.settle(1500);
    return this.look('refresh', { how: 'refresh' });
  }

  // The test of a direct link, such as one kept from yesterday or sent by a colleague. Not a staff press.
  async link(address) {
    await this.page.goto(address.startsWith('http') ? address : SITE + address, { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(() => {});
    this.moves += 1;
    await this.settle(1500);
    return this.look('direct-link', { how: `DIRECT LINK ${address}` });
  }

  // The mouse wheel over the middle of the page, as a person scrolls: pixels, or top or bottom.
  async scroll(where) {
    const size = this.page.viewportSize();
    await this.page.mouse.move(Math.round(size.width * 0.55), Math.round(size.height * 0.6));
    const by = where === 'bottom' ? 30000 : where === 'top' ? -30000 : Number(where);
    if (this.context._options && this.context._options.isMobile) {
      await this.page.evaluate((dy) => {
        const all = [document.scrollingElement, ...document.querySelectorAll('*')].filter((el) => el && el.scrollHeight > el.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(el).overflowY + (el === document.scrollingElement ? 'auto' : '')));
        const el = all.sort((a, b) => b.clientHeight * b.clientWidth - a.clientHeight * a.clientWidth)[0] || document.scrollingElement;
        el.scrollBy(0, dy);
      }, by);
    } else {
      await this.page.mouse.wheel(0, by);
    }
    await this.page.waitForTimeout(600);
    return this.look(`scroll-${slug(where)}`, { how: `scrolled ${where}` });
  }

  // What is on the screen now: a picture, and its words for the record.
  async look(label, { how = 'looked', full = false } = {}) {
    this.pictures += 1;
    const file = path.join(this.out, `${this.name}_${String(this.pictures).padStart(2, '0')}_${label}.png`);
    await this.page.screenshot({ path: file, fullPage: full }).catch(() => {});
    const seen = await this.page
      .evaluate(() => {
        const visible = (el) => {
          const box = el.getBoundingClientRect();
          const style = getComputedStyle(el);
          return box.width > 1 && box.height > 1 && style.visibility !== 'hidden' && style.display !== 'none' && Number(style.opacity) > 0.05;
        };
        const inView = (el) => {
          const box = el.getBoundingClientRect();
          return box.bottom > 0 && box.top < window.innerHeight && box.right > 0 && box.left < window.innerWidth;
        };
        const words = (el) => (el.innerText || el.getAttribute('aria-label') || el.value || '').replace(/\s+/g, ' ').trim().slice(0, 90);
        const list = (selector, cap, view) =>
          [...document.querySelectorAll(selector)]
            .filter((el) => visible(el) && (!view || inView(el)))
            .map(words)
            .filter(Boolean)
            .filter((text, i, all) => all.indexOf(text) === i)
            .slice(0, cap);
        const focus = document.activeElement;
        return {
          address: location.pathname + location.search + location.hash,
          title: document.title,
          headings: list('h1, h2, h3, h4, .page-title .title-text, [role=heading]', 14),
          buttons_in_view: list('button, [role=button], input[type=submit], a.btn', 40, true),
          buttons_below: list('button, [role=button], input[type=submit], a.btn', 80).length,
          says: list('.modal.show .modal-title, .modal.show .msgprint, .modal.show .modal-body, .alert, .desk-alert, [role=alert], [role=status], .frappe-toast, .indicator-pill', 10),
          focus: focus && focus !== document.body ? `${focus.tagName.toLowerCase()} "${words(focus)}"` : '',
          tall: document.documentElement.scrollHeight,
          high: window.innerHeight,
          wide_overflow: document.documentElement.scrollWidth > window.innerWidth + 2,
        };
      })
      .catch(() => ({}));
    const entry = { at: new Date().toISOString(), how, picture: file, presses: this.presses, entries: this.entries, moves: this.moves, ...seen };
    this.record.push(entry);
    return entry;
  }

  // The words of the page as a screen reader meets them, for choosing what to press next.
  async words(max = 6000, within = 'body') {
    const text = await this.page.locator(within).first().ariaSnapshot().catch(() => '');
    return text.length > max ? `${text.slice(0, max)}\n... (${text.length - max} more)` : text;
  }

  async close() {
    const file = path.join(this.out, `${this.name}.json`);
    fs.writeFileSync(file, JSON.stringify({ role: this.role, presses: this.presses, entries: this.entries, moves: this.moves, errors: this.errors, record: this.record }, null, 1));
    await this.browser.close();
    return file;
  }
}

function say(entry) {
  const lines = [`[${entry.presses}p ${entry.entries}e ${entry.moves}m] ${entry.how}`, `   ${entry.at}  ${entry.address}  "${entry.title}"`, `   picture ${entry.picture}`];
  if (entry.headings && entry.headings.length) lines.push(`   headings: ${entry.headings.join(' | ')}`);
  if (entry.buttons_in_view && entry.buttons_in_view.length) lines.push(`   buttons in view: ${entry.buttons_in_view.join(' | ')}  (+${Math.max(0, entry.buttons_below - entry.buttons_in_view.length)} out of view)`);
  if (entry.says && entry.says.length) lines.push(`   says: ${entry.says.join(' | ')}`);
  if (entry.focus) lines.push(`   focus: ${entry.focus}`);
  if (entry.tall > entry.high + 40) lines.push(`   page ${entry.tall} high, screen ${entry.high}${entry.wide_overflow ? ', WIDER THAN THE SCREEN' : ''}`);
  else if (entry.wide_overflow) lines.push('   WIDER THAN THE SCREEN');
  return lines.join('\n');
}

module.exports = { Staff, say, SITE };
