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

// Words that may change while the page is rebuilt: "Stage 2 of 5" today, "Step 2 of 4" tomorrow.
const WORDS = {
  place: /\b(Stage|Step) (\d) of (\d)\b/i,
  onward: /(go on|continue) to /i,
  backAStep: /^Back to (Stage|Step|general|photos|pictures|a shop)/i,
  toQueue: /^(Back to|Return to) (My Work|Products|All Products)|^My Work$/i,
  stepButton: (n) => new RegExp(`^(Stage|Step) ${n}\\b`, 'i'),
};

async function placeNow(staff) {
  const text = await staff.read(WORDS.place);
  const found = text.match(WORDS.place);
  return found ? Number(found[2]) : 0;
}

module.exports = { Lines, WORDS, placeNow };
