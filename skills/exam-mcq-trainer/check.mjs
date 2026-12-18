// Smoke test for a built exam-prep page: node check.mjs <abs html path> <screenshot prefix>
// Needs `playwright` installed next to this file (npm i playwright). Uses the installed headless shell
// automatically if the bundled browser version is missing; CHROME=<path> overrides.
import { chromium } from 'playwright';
import { existsSync, readdirSync } from 'fs';
import { homedir } from 'os';
const [f, out] = process.argv.slice(2);
if (!f || !out) { console.log('usage: node check.mjs <abs html path> <screenshot prefix>'); process.exit(2); }

function findShell() {
  const root = homedir() + '/Library/Caches/ms-playwright';
  if (!existsSync(root)) return null;
  for (const d of readdirSync(root).filter(d => d.startsWith('chromium_headless_shell-')).sort().reverse())
    for (const sub of readdirSync(`${root}/${d}`)) {
      const p = `${root}/${d}/${sub}/chrome-headless-shell`;
      if (existsSync(p)) return p;
    }
  return null;
}
let b;
try { b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {}); }
catch (e) { const p = findShell(); if (!p) throw e; b = await chromium.launch({ executablePath: p }); }

const pg = await b.newPage({ viewport: { width: 1280, height: 900 } });
const errs = [], fails = [];
pg.on('pageerror', e => errs.push(String(e)));
pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
const expect = (ok, msg) => { if (!ok) fails.push(msg); };
const url = 'file://' + f;

// 1. Practice: answer one question, see the explanation, open the notes drawer.
await pg.goto(url); await pg.waitForTimeout(800);
await pg.click('#qcard .opt'); await pg.waitForTimeout(300);
expect(await pg.isVisible('#qcard .expl'), 'practice: no explanation after answering');
await pg.screenshot({ path: out + '_quiz.png' });
await pg.click('#notes'); await pg.waitForTimeout(500); await pg.screenshot({ path: out + '_notes.png' });
await pg.keyboard.press('Escape'); await pg.waitForTimeout(300);

// 2. Exam simulation: answer every question with the first option, finish, check the grade line.
await pg.click('[data-m="exam"]'); await pg.waitForTimeout(300);
for (let i = 0; i < 500 && !(await pg.$('#fin')); i++) {
  await pg.click('#qcard .opt'); await pg.click('#next');
}
await pg.click('#qcard .opt'); await pg.click('#fin'); await pg.waitForTimeout(300);
const grade = await pg.innerText('#qcard .score').catch(() => '');
const [, got, outof] = grade.match(/(-?[\d.]+) \/ ([\d.]+)/) || [];
expect(got !== undefined, `exam: no "x / outof" grade shown (got "${grade}")`);
expect(got === undefined || +got <= +outof + 1e-9, `exam: grade ${got} is above outof ${outof}`);
await pg.screenshot({ path: out + '_exam.png' });

// 2b. Every restart reshuffles: question order and option order differ between rounds.
const sig = () => pg.$$eval('#qcard .qtext, #qcard .opt', els => els.map(e => e.textContent).join('|'));
const rounds = new Set();
for (let r = 0; r < 4; r++) {
  if (await pg.$('#again')) await pg.click('#again'); else await pg.click('[data-m="practice"]');
  await pg.waitForTimeout(150); rounds.add(await sig());
}
expect(rounds.size > 1, 'restart: questions/options were not reshuffled between rounds');

// 3. Saved mistakes survive a reload (they're keyed by question id).
await pg.reload(); await pg.waitForTimeout(600);
await pg.click('[data-m="missed"]'); await pg.waitForTimeout(300);
expect(!(await pg.innerText('#qcard')).includes('No mistakes saved yet'), 'review: mistakes from the exam were not saved');

// 4. Theory tab.
await pg.goto(url + '#theory'); await pg.waitForTimeout(500); await pg.screenshot({ path: out + '_theory.png' });

console.log('errors:', errs, '| fails:', fails, '| count:', await pg.innerText('#count'), '| exam grade:', grade);
await b.close();
process.exit(errs.length || fails.length ? 1 : 0);
