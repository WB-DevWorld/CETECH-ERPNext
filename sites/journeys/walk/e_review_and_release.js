// The owner's test E, "Review and release", as far as today's pages lead. See README.md.
//
//   WALK_SET=<n> WALK_ADDRESS=<address of the bench container> WALK_OUT=<private folder> node e_review_and_release.js
//
// Four people, each in a browser of their own: an Editor sends a prepared product for review from Review
// and publish; a Reviewer finds it in My Work and passes it on, and sends a second product back with a
// reason; the Editor finds the one sent back, with the reason; a Manager approves the first, and Review
// and publish then says how far it is at each shop. After every press that hands the product to somebody
// the walk reads the receipt: what happened, who has it next, and never that somebody was told.
//
// It needs a set of the made-up toothbrushes that no walk has used: `toothbrush.py --again <n>` makes
// "Journeys toothbrush Sensitive <n>" (its shop's words written, not sent) and "Journeys toothbrush
// Whitening <n>" (sent for review by the script). The presses are real: afterwards the first is approved
// and the second is sent back, so a set serves this walk once.
//
// Not walked here yet: correcting the thing asked for and sending it again, a reason about one shop's
// words in one language, a second approver, and what the shop itself shows after the store app's round.
const { Staff } = require('./staff');
const { Lines, WORDS, REVIEW, TOLD, placeNow, addressOf, between, stateOf, openByName, inGroup } = require('./checks');

const SET = (process.env.WALK_SET || '').trim();
const FIRST = `Journeys toothbrush Sensitive ${SET}`;
const SECOND = `Journeys toothbrush Whitening ${SET}`;
const REASON = `QA walk E, set ${SET}: the pack of 6 has no picture of its own. Add one and send it again.`;
const ABOUT = 'Step 4: Choose and check pictures';
const RECEIPT = /- status:\n\s+- strong:/;
const AFTER_RECEIPT = /heading "How far it is"/;

// What a receipt has to do, in three lines. happened: the words of the press's own receipt. next: how the
// page names who has it now. Both are looked for in what stands from the receipt to "How far it is".
async function receipt(lines, staff, press, happened, next, entry) {
  const said = await between(staff, RECEIPT, AFTER_RECEIPT);
  const shown = said.slice(0, 420) || 'no receipt on the page';
  lines.check(happened.test(said), `${press}: the receipt says what happened`, shown, entry);
  const who = said.match(next);
  lines.check(Boolean(who), `${press}: the page says who has it next`, who ? who[0] : shown, entry);
  const told = said.match(TOLD);
  lines.check(Boolean(said) && !told, `${press}: nothing says that somebody was told`, told ? `"${told[0]}" in: ${shown}` : said ? 'no such words' : 'no receipt to read', entry);
  return said;
}

const names = (text) => (text || '').replace(/\.$/, '').trim();

(async () => {
  const lines = new Lines('E. Review and release: send for review, pass on, request changes with a reason, find it sent back, approve, how far it is at each shop');
  if (!SET) {
    lines.check(false, 'The walk has a set of toothbrushes of its own', 'WALK_SET is not given. Make a set with toothbrush.py --again <n> and give its number.');
    lines.end();
    return;
  }
  const staffs = [];
  const open = async (role) => {
    const staff = await Staff.open(role, { name: `e_${role}_1280` });
    staffs.push(staff);
    return staff;
  };
  let last = null;
  try {
    // ---- The Editor: from My Work to Review and publish, and Send for review.
    const editor = await open('editor');
    lines.step(await editor.signIn());
    const opened = await openByName(editor, lines, FIRST);
    last = opened;
    if (opened.missing) throw new Error(`My Work's search did not find "${FIRST}". Is the set made (toothbrush.py --again ${SET})?`);
    const stood = await placeNow(editor);
    const way = [];
    for (let i = 0; i < 8 && (await placeNow(editor)) !== REVIEW; i += 1) {
      const asks = await editor.sees(WORDS.shopQuestion, { kind: 'text' });
      const carry = asks ? await editor.find(/^Carry on with /i, { kind: 'button' }) : null;
      const sell = await editor.find(/^Sell it at /i, { kind: 'button' });
      const on = await editor.find(WORDS.onward, { kind: 'button' });
      const pressNow = carry ? /^Carry on with /i : sell ? /^Sell it at /i : on ? WORDS.onward : null;
      if (!pressNow) break;
      const label = (await (carry || sell || on).locator.innerText()).replace(/\s+/g, ' ').trim();
      way.push(label);
      last = lines.step(await editor.press(pressNow, { kind: 'button' }));
      await editor.waitFor(WORDS.place, { kind: 'text', ms: 6000 });
    }
    const atReview = await editor.look('review-and-publish');
    lines.check((await placeNow(editor)) === REVIEW && WORDS.address(REVIEW).test(addressOf(atReview)), `From Step ${stood}, where My Work opened it, the page's own buttons lead to Review and publish`, `pressed: ${way.join(' > ') || 'nothing'}; now ${await editor.read(WORDS.place)} at ${addressOf(atReview)}`, atReview);
    const whoChecks = names(((await editor.read(/Somebody else checks it/i)).match(/checks it: ([^.]+)\./i) || [])[1]);
    lines.check(Boolean(whoChecks), 'Before the press, the page says who will check it and how the Editor learns the outcome', (await editor.read(/Somebody else checks it/i)).slice(0, 300) || 'no such sentence', atReview);
    const sent = lines.step(await editor.press(/^Send (it )?for review/i, { kind: 'button' }));
    last = sent;
    await editor.waitFor(/Sent for review/i, { kind: 'text', ms: 8000 });
    const afterSend = await editor.look('sent-for-review', { full: true });
    const saidSend = await receipt(lines, editor, 'Send for review', /Sent for review/i, /it is with [^·]+/i, afterSend);
    lines.check((await stateOf(editor, FIRST)) === 'Being checked', 'The product now reads Being checked beside its name', await stateOf(editor, FIRST), afterSend);
    const withNow = names((saidSend.match(/it is with ([^·]+)/i) || [])[1]);
    lines.check(Boolean(whoChecks) && whoChecks === withNow, 'The people named before the press are the people it is with after it', `before: ${whoChecks || 'nobody named'}; after: ${withNow || 'nobody named'}`, afterSend);
    lines.check(await editor.sees(WORDS.toQueue, { kind: 'button' }), 'The Editor has one visible way back to My Work from there', afterSend.buttons_in_view.slice(0, 12).join(' | '), afterSend);

    // ---- The Reviewer: finds both in My Work, passes the first on, sends the second back with a reason.
    const reviewer = await open('reviewer');
    const reviewerHome = lines.step(await reviewer.signIn());
    last = reviewerHome;
    await reviewer.waitFor(/Waiting for you to check/i, { kind: 'text' });
    await inGroup(reviewer, lines, /Waiting for you to check/i, [FIRST, SECOND]);
    lines.check((await reviewer.sees(/Waiting for you to check/i, { kind: 'text' })) && (await reviewer.sees(FIRST, { kind: 'link' })) && (await reviewer.sees(SECOND, { kind: 'link' })), 'The Reviewer finds both products in My Work, under what waits to be checked, without searching', reviewerHome.headings.join(' | '), reviewerHome);
    const before = reviewer.presses;
    lines.step(await reviewer.press(FIRST, { kind: 'link' }));
    await reviewer.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
    const toCheck = await reviewer.look('to-check');
    last = toCheck;
    lines.check(reviewer.presses - before === 1 && (await placeNow(reviewer)) === REVIEW && (await reviewer.sees(/^Pass on for approval$/i, { kind: 'button' })) && (await reviewer.sees(/^Request changes$/i, { kind: 'button' })), 'One press opens it at Review and publish, with Pass on for approval and Request changes', `${await reviewer.read(WORDS.place)} · ${toCheck.buttons_in_view.slice(-4).join(' | ')}`, toCheck);
    const goesTo = names(((await reviewer.read(/It then goes to/i)).match(/goes to (.+?) for approval/i) || [])[1]);
    lines.step(await reviewer.press(/^Pass on for approval$/i, { kind: 'button' }));
    await reviewer.waitFor(/Passed on for approval/i, { kind: 'text', ms: 8000 });
    const afterPass = await reviewer.look('passed-on', { full: true });
    last = afterPass;
    const saidPass = await receipt(lines, reviewer, 'Pass on for approval', /Passed on for approval/i, /it is with [^·]+/i, afterPass);
    lines.check((await stateOf(reviewer, FIRST)) === 'Waiting for approval', 'The product now reads Waiting for approval beside its name', await stateOf(reviewer, FIRST), afterPass);
    const approvers = names((saidPass.match(/it is with ([^·]+)/i) || [])[1]);
    lines.check(Boolean(goesTo) && goesTo === approvers, 'Who the page said it goes to for approval, before the press, are the people it is with after it', `before: "It then goes to ${goesTo || '(nobody named)'} for approval"; after: it is with ${approvers || '(nobody named)'}`, afterPass);

    const back = lines.step(await reviewer.press(WORDS.toQueue, { kind: 'button' }));
    last = back;
    lines.check(!(await reviewer.sees(FIRST, { kind: 'link' })) && (await reviewer.sees(SECOND, { kind: 'link' })), 'Back in My Work the one passed on is gone from the Reviewer\'s list and the other still waits', back.headings.join(' | '), back);
    lines.step(await reviewer.press(SECOND, { kind: 'link' }));
    await reviewer.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
    const asked = lines.step(await reviewer.press(/^Request changes$/i, { kind: 'button' }));
    last = asked;
    const asksWhy = await reviewer.waitFor(/What has to change\?/i, { kind: 'text', ms: 5000 });
    lines.check(asksWhy, 'Request changes asks for the reason before anything is sent back', (asked.says || []).join(' | ') || asked.headings.slice(0, 3).join(' | '), asked);
    const typed = lines.step(await reviewer.type('Say what is wrong and what you expect', REASON));
    if (/not tied/.test(typed.how || '')) lines.note('The box for the reason has no name of its own: its label is not tied to it, so a screen reader meets a box without a name.', typed);
    // Which step it is about is answered by the person, because whoever puts it right is led there.
    const unanswered = lines.step(await reviewer.press(/^Send back$/i, { kind: 'button' }));
    lines.check(await reviewer.sees(/Choose the step first/i, { kind: 'text' }), 'Without a step the window asks for it and keeps the reason', await reviewer.read(/Choose the step first[^\n]*/i), unanswered);
    lines.step(await reviewer.choose('Which step is it about?', ABOUT));
    lines.step(await reviewer.press(/^Send back$/i, { kind: 'button' }));
    await reviewer.waitFor(/Sent back with what has to change/i, { kind: 'text', ms: 8000 });
    const afterBack = await reviewer.look('sent-back', { full: true });
    last = afterBack;
    await receipt(lines, reviewer, 'Request changes', /Sent back with what has to change/i, /it is (back )?with [^·]+/i, afterBack);
    lines.check((await stateOf(reviewer, SECOND)) === 'Sent back', 'The product now reads Sent back beside its name', await stateOf(reviewer, SECOND), afterBack);
    const kept = await between(reviewer, /sent it back:/i, /paragraph: Prepare product ·/);
    lines.check(kept.includes(REASON), 'The Reviewer reads the reason on the page as it was typed, with who gave it', kept.slice(0, 260) || 'the reason is not on the page', afterBack);

    // ---- The Editor again: the one sent back, with the reason, and the step it is about.
    lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    const home = lines.step(await editor.refresh());
    last = home;
    await editor.waitFor(/Hello /i, { kind: 'text', ms: 8000 });
    const rows = editor.page.getByRole('link').filter({ hasText: SECOND });
    const row = ((await rows.first().innerText().catch(() => '')) || '').replace(/\s+/g, ' ').trim();
    const atHome = await editor.look('sent-back-to-you');
    lines.check((await editor.sees(/Sent back to you/i, { kind: 'text' })) && /came back|sent back/i.test(row), 'My Work lists it for the Editor under "Sent back to you", and the row says to read why', row || atHome.headings.join(' | '), atHome);
    const pressesBefore = editor.presses;
    lines.step(await editor.press(SECOND, { kind: 'link' }));
    await editor.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
    const cameBack = await editor.look('came-back');
    last = cameBack;
    const why = await between(editor, /sent it back:/i, /paragraph: Prepare product ·/);
    lines.check(editor.presses - pressesBefore === 1 && why.includes(REASON), 'One press opens it with the reason in sight, and who gave it', why.slice(0, 300) || 'no reason on the page', cameBack);
    const stepsOffered = (why.match(/Step \d: [^·]+/g) || []).map((one) => one.trim());
    lines.check(/It is about this step/i.test(why) && !stepsOffered.length, 'The page says that the reason is about the step it opened', stepsOffered.length ? `it offers ${stepsOffered.length} steps and leaves the choice to the reader: ${stepsOffered.join(' | ')}` : why.slice(-160), cameBack);
    lines.check((await placeNow(editor)) === 4 && !(await editor.sees(/You are looking back/i, { kind: 'text' })), 'It opens at the step the Reviewer named, and is not called looking back', await editor.read(WORDS.place), cameBack);
    lines.check(await editor.sees(/^Send (it )?for review|^Continue to review and publish/i, { kind: 'button' }), 'From there the Editor can send it for review again, or go on to where it is sent', cameBack.buttons_in_view.slice(-6).join(' | '), cameBack);

    // ---- The Manager: approves the first; Review and publish then says how far it is at each shop.
    const manager = await open('manager');
    const managerHome = lines.step(await manager.signIn());
    last = managerHome;
    await manager.waitFor(/Waiting for you to approve/i, { kind: 'text' });
    await inGroup(manager, lines, /Waiting for you to approve/i, [FIRST]);
    lines.check((await manager.sees(/Waiting for you to approve/i, { kind: 'text' })) && (await manager.sees(FIRST, { kind: 'link' })), 'The Manager finds it in My Work, under what waits for approval, without searching', managerHome.headings.join(' | '), managerHome);
    lines.step(await manager.press(FIRST, { kind: 'link' }));
    await manager.waitFor(WORDS.place, { kind: 'text', ms: 8000 });
    const toApprove = await manager.look('to-approve');
    lines.check((await placeNow(manager)) === REVIEW && (await manager.sees('Approve', { kind: 'button', exact: true })), 'One press opens it at Review and publish, with Approve', `${await manager.read(WORDS.place)} · ${toApprove.buttons_in_view.slice(-4).join(' | ')}`, toApprove);
    const saysBefore = await manager.read(/Approving also/i);
    lines.check(/shop/i.test(saysBefore), 'Before the press, the page says what approving sets going', saysBefore.slice(0, 220) || 'no such sentence', toApprove);
    lines.step(await manager.press('Approve', { kind: 'button', exact: true }));
    await manager.waitFor(/Approved, and made ready for the shops/i, { kind: 'text', ms: 10000 });
    const afterApprove = await manager.look('approved', { full: true });
    last = afterApprove;
    await receipt(lines, manager, 'Approve', /Approved/i, /(the store app sends it|it is with|waits for)[^·]+/i, afterApprove);
    lines.check((await stateOf(manager, FIRST)) === 'Approved', 'The product now reads Approved beside its name', await stateOf(manager, FIRST), afterApprove);
    const shops = await between(manager, /heading "How far it is in each shop"/, /heading "The words written for each shop"/);
    const soldAt = (shops.match(/(It sells there as: |Sent through )[^·]+/g) || []).length;
    const states = shops.match(/\b(Done|Not sent yet|To do|Waiting|Sent|Refused|Not for this shop)\b/g) || [];
    lines.check(soldAt >= 1 && states.length >= 5, 'Review and publish says how far it is at each shop: the shop it sells at with each step and its state, and a shop it is not for', shops.slice(0, 520) || 'no such part on the page', afterApprove);

    // ---- The Editor once more: the page promised "When it is approved, its state here says Approved."
    lines.step(await editor.press(WORDS.toQueue, { kind: 'button' }));
    await openByName(editor, lines, FIRST);
    const outcome = await editor.look('outcome');
    last = outcome;
    lines.check((await stateOf(editor, FIRST)) === 'Approved', 'The Editor learns the outcome as the page promised: the product reads Approved', await stateOf(editor, FIRST), outcome);
  } catch (error) {
    lines.check(false, 'The walk came to its end', String(error).split('\n')[0], last);
  } finally {
    for (const staff of staffs) await staff.close();
    lines.end(staffs);
  }
})();
