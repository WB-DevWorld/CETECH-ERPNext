// The lines a walk prints: what was as it should be, what was not, and what was only written down.
// A walk ends with 1 when a line is not as it should be, like the journeys do.
const { say } = require('./staff');

class Lines {
  constructor(title) {
    this.failed = 0;
    this.passed = 0;
    console.log(`\n${title}\n${new Date().toISOString()}`);
  }

  // is: true or false. what: the rule, in the owner's words where he gave them. seen: what the screen showed.
  check(is, what, seen = '', entry = null) {
    if (is) this.passed += 1;
    else this.failed += 1;
    console.log(`${is ? 'ok   ' : 'FAIL '} ${what}${seen ? `\n      seen: ${seen}` : ''}${entry && entry.picture ? `\n      picture: ${entry.picture}` : ''}`);
    return is;
  }

  note(text, entry = null) {
    console.log(`note  ${text}${entry && entry.picture ? `\n      picture: ${entry.picture}` : ''}`);
  }

  step(entry) {
    if (process.env.WALK_LOUD) console.log(say(entry));
    return entry;
  }

  end(staffs = []) {
    for (const staff of staffs) {
      console.log(`${staff.role}: ${staff.presses} presses, ${staff.entries} entries, ${staff.moves} browser moves`);
      const errors = [...new Set(staff.errors)];
      if (errors.length) console.log(`      errors on the way: ${errors.slice(0, 8).join(' | ')}`);
    }
    console.log(`${this.passed} as they should be, ${this.failed} not.`);
    if (this.failed) process.exitCode = 1;
  }
}

// The words of a product's page (PIM D81): four numbered steps, "Step 2 of 4", and after them "Review
// and publish", which carries no number. The place is read where the page itself says it, above the
// step's title ("Prepare product · Step 2 of 4"), and not from a row of My Work, which says the same
// words about another product. "Stage 2 of 5" stays in the patterns so that a site which still has the
// older page can be walked for a baseline.
const REVIEW = 5;
const WORDS = {
  place: /Prepare product · (?:Step (\d) of (\d)|After the four steps)|\bStage (\d) of (\d)\b/i,
  // "Continue to general details"; at Step 1, while its text is not checked, "Continue without a checked text".
  onward: /(go on|continue) (to|without) /i,
  backAStep: /^Back to (Stage|Step|general|photos|pictures|a shop)/i,
  // Also one group of My Work by its heading: "Return to “Waiting for you to check”".
  toQueue: /^(Back to|Return to) (My Work|Products|All Products|“)|^My Work$/i,
  // A step's button says its name first and its number after it: "Prepare a shop and market Step 3 · Not started".
  stepButton: (n) => new RegExp(`\\b(Stage|Step) ${n}\\b`, 'i'),
  reviewButton: /^Review and publish\b/i,
  // Step 3 asks for the shop before anything else, then for the market and language.
  shopQuestion: /Which shop are you preparing\?/i,
  // "Prepare Matlao shop". Step 3's own button in the row of steps begins with the same word and is not one.
  shopChoice: /^Prepare (?!.*\b(Step|Stage) \d)\S/i,
  marketQuestion: /Which market and language is this for\?/i,
  shopChosen: /Choose another shop/i,
  marketChosen: /Change the market or language/i,
  finish: /^Finish general details$|General details are done/i,
  // Where the browser's address says the same: /desk/pim-home/product/<name>/step-3, and /review.
  address: (n) => new RegExp(`/pim-home/product/[^/]+/${n === REVIEW ? 'review' : `step-${n}`}(/|$|\\?)`),
};

// A group of My Work shows its first rows, and of what waits for a check or an approval the one that has
// waited longest first. What was sent a moment ago may stand behind them: "See all 14" under that heading
// shows it, as it does to a person who looks for it. Nothing is pressed when every name is in sight.
async function inGroup(staff, lines, heading, names) {
  const missing = async () => {
    for (const name of names) if (!(await staff.sees(name, { kind: 'link' }))) return true;
    return false;
  };
  if (!(await missing())) return null;
  const seeAll = staff.page.getByRole('heading', { name: heading }).locator('xpath=..').getByRole('button', { name: /^See all \d+$/ }).first();
  const words = (await seeAll.innerText({ timeout: 3000 }).catch(() => '')).trim();
  if (!words) return null;
  const whole = lines.step(await staff.press(words, { kind: 'button', exact: true }));
  await staff.waitFor(/Return to My Work/, { kind: 'button', ms: 6000 });
  return whole;
}

// 1 to 4 for a step, 5 for "Review and publish", 0 when the screen is not a product's page.
async function placeNow(staff) {
  const text = await staff.read(WORDS.place);
  const found = text.match(WORDS.place);
  if (!found) return 0;
  return Number(found[1] || found[3]) || REVIEW;
}

// The part of the address after the site, without what follows a "?".
function addressOf(entry) {
  return String((entry && entry.address) || '').split('?')[0].replace(/\/$/, '');
}

// Words that say somebody was told. A receipt may say what happened and who has it next; it may not say
// that a person was told unless the page did tell them, and on 26 Dec 2026 nothing does (walk G: the bell
// of the person who checks is empty while products wait).
const TOLD = /\b(notified|was told|were told|has been told|have been told|we told|emailed|e-?mail (was|has been) sent|message (was|has been) sent|informed|let (him|her|them|\S+ \S+|\S+) know)\b/i;

// The page's words from one mark to the next, as a screen reader meets them, in one line. '' when the
// first mark is not on the page.
async function between(staff, from, to) {
  const all = await staff.words(90000);
  const start = all.search(from);
  if (start < 0) return '';
  const rest = all.slice(start);
  const end = to ? rest.slice(1).search(to) : -1;
  return plain(end < 0 ? rest.slice(0, 2500) : rest.slice(0, end + 1));
}

function plain(snapshot) {
  return snapshot
    .split('\n')
    .map((line) =>
      line
        .replace(/^\s*-\s*/, '')
        .replace(/^'|':?$/g, '')
        .replace(/^(paragraph|strong|text|status|term|definition|listitem|list|navigation|region|banner|group)\b:?\s*/, '')
        .replace(/^(heading|button|link) /, '')
        .replace(/\s*\[level=\d\]/, '')
        .replace(/^"|":?$|:$/g, '')
        .trim()
    )
    .filter(Boolean)
    .join(' · ');
}

// The state beside a product's name at the top of its page: Draft, Being checked, Sent back, Approved.
async function stateOf(staff, name) {
  const all = await staff.words(4000);
  const at = all.indexOf(`heading "${name}" [level=1]`);
  if (at < 0) return '';
  const found = all.slice(at).match(/\n\s*- text: (.+)/);
  return found ? found[1].trim() : '';
}

// A product found from My Work by typing its name into the search there, and opened with one press.
const SEARCH = 'Find a product by name, brand or code';
async function openByName(staff, lines, name) {
  lines.step(await staff.type(SEARCH, name));
  await staff.waitFor(/Products that match/i, { kind: 'text', ms: 6000 });
  const opened = lines.step(await staff.press(name, { kind: 'link' }));
  await staff.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
  return opened;
}

module.exports = { inGroup, Lines, WORDS, REVIEW, TOLD, SEARCH, placeNow, addressOf, between, plain, stateOf, openByName };
