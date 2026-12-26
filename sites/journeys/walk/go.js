// One walk, step by step, from the command line. See README.md.
//
//   node go.js <role> <width>x<height> <name> <step> [<step> ...]
//
// The walk always begins at the ordinary sign-in page. Steps:
//   press:<words>              the first visible control with these words (button, link, tab ... then plain text)
//   press:<kind>:<words>       only that kind: button, link, tab, menuitem, option, checkbox, radio, row, text
//   press:<kind>:<words>#2     the second one with these words
//   press:<kind>:=<words>      these words and no others ("=Close" is not "Open or close Orders")
//   type:<label>=<text>        type into the box with that label or grey words; "=<text>!" also presses Enter
//   twice:<words>              two presses in a row on the button with these words
//   choose:<label>=<option>    choose from the drop-down list with that label
//   key:<key>                  one key, such as Enter, Escape or Tab
//   back | forward | refresh   the browser's own
//   scroll:<pixels|bottom|top>
//   look:<label>               a picture without pressing; look:<label>:full for the whole page
//   words[:<count>]            print the page's words, as a screen reader meets them
//   wait:<milliseconds>
//   link:<address>             the test of a direct link (not a staff press; counted as a move)
//   again                      sign out by clearing the session and sign in again through the sign-in page
const { Staff, say } = require('./staff');

(async () => {
  const [role, size, name, ...steps] = process.argv.slice(2);
  if (!role || !size || !name) throw new Error('node go.js <role> <width>x<height> <name> <step> ...');
  const [width, height] = size.split('x').map(Number);
  const staff = await Staff.open(role, { width, height, name });
  let missing = 0;
  try {
    console.log(say(await staff.signIn()));
    for (const step of steps) {
      const [verb, ...rest] = step.split(':');
      const tail = rest.join(':');
      let entry = null;
      if (verb === 'press') {
        const kinds = ['button', 'link', 'tab', 'menuitem', 'option', 'checkbox', 'radio', 'row', 'text', 'any'];
        let kind = 'any';
        let words = tail;
        if (kinds.includes(rest[0]) && rest.length > 1) {
          kind = rest[0];
          words = rest.slice(1).join(':');
        }
        let nth = 0;
        const numbered = words.match(/^(.*)#(\d+)$/);
        if (numbered) {
          words = numbered[1];
          nth = Number(numbered[2]) - 1;
        }
        const exact = words.startsWith('=');
        if (exact) words = words.slice(1);
        entry = await staff.press(words, { kind, nth, exact });
      } else if (verb === 'type') {
        const at = tail.indexOf('=');
        let text = tail.slice(at + 1);
        const enter = text.endsWith('!');
        if (enter) text = text.slice(0, -1);
        entry = await staff.type(tail.slice(0, at), text, { enter });
      } else if (verb === 'twice') {
        entry = await staff.pressTwice(tail, { kind: 'button' });
      } else if (verb === 'choose') {
        const at = tail.indexOf('=');
        entry = await staff.choose(tail.slice(0, at), tail.slice(at + 1));
      } else if (verb === 'key') entry = await staff.key(tail);
      else if (verb === 'back') entry = await staff.back();
      else if (verb === 'forward') entry = await staff.forward();
      else if (verb === 'refresh') entry = await staff.refresh();
      else if (verb === 'scroll') entry = await staff.scroll(tail);
      else if (verb === 'look') entry = await staff.look(rest[0] || 'look', { full: rest[1] === 'full' });
      else if (verb === 'words') console.log(await staff.words(Number(tail) || 6000));
      else if (verb === 'wait') await staff.page.waitForTimeout(Number(tail) || 1000);
      else if (verb === 'link') entry = await staff.link(tail);
      else if (verb === 'again') {
        await staff.context.clearCookies();
        entry = await staff.signIn();
      } else throw new Error(`No such step: ${step}`);
      if (entry) {
        console.log(say(entry));
        if (entry.missing) missing += 1;
      }
    }
  } finally {
    if (staff.errors.length) console.log(`errors on the way:\n   ${[...new Set(staff.errors)].slice(0, 12).join('\n   ')}`);
    console.log(`presses ${staff.presses}, entries ${staff.entries}, browser moves ${staff.moves}; record ${await staff.close()}`);
  }
  if (missing) process.exitCode = 1;
})().catch((error) => {
  console.error(String(error && error.stack ? error.stack : error).slice(0, 800));
  process.exit(1);
});
