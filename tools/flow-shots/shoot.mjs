// Takes the pictures for the Plenty Flow page (/flow/) from the app itself, built from its own repo, in a browser at an
// iPhone's size (and one iPad picture). Everything in them is made up: a teacher called Sam, made-up studios and flows,
// and no client's name anywhere. Run by .github/workflows/flow-shots.yml:
//   node shoot.mjs <address the built app is served at> <flow checkout> <folder for the pictures>
import { webkit, chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , URL_, FLOW, OUT] = process.argv;
fs.mkdirSync(OUT, { recursive: true });
const V = await import(pathToFileURL(path.join(FLOW, 'src/engine/vocab.js')).href);
const NOW = '2026-11-18T07:05:00+10:00'; // a Wednesday morning in Brisbane, outside every holiday look

// ------------------------------------------------------------------ made-up data
const at = (d) => `${d}T08:00:00.000Z`;
const setup = {
  levels: V.DEFAULT_LEVELS,
  classTypes: V.DEFAULT_CLASS_TYPES.filter((c) => c.apparatus === 'reformer').slice(0, 3),
  lengths: V.DEFAULT_LENGTHS,
  focuses: V.DEFAULT_FOCUSES,
  targets: V.DEFAULT_TARGETS,
};
const matSetup = { ...setup, classTypes: V.DEFAULT_CLASS_TYPES.filter((c) => c.apparatus === 'mat').slice(0, 2) };
const lvl = (i) => (V.DEFAULT_LEVELS[i] || V.DEFAULT_LEVELS[0]).id;
let n = 0;
const it = (slug, duration, reps, springs, more = {}) => ({ id: `i${++n}`, slug, duration, reps, ...(springs ? { load: { springs } } : {}), ...more });
const R = 'medium', B = 'light', Y = 'xlight', G = 'heavy';

const legs = {
  id: 'c_legs', title: 'Reformer Flow · Strong legs', apparatus: 'reformer', level: lvl(1), lengthMin: 50, classType: setup.classTypes[0]?.id, studioId: 'st_harbour', springBudget: 4,
  notes: 'Keep the standing block moving: no spring change between lunge, skater and side splits.',
  groups: [{ id: 'g_stand', name: 'Standing legs trio', block: 'b_stand' }],
  segments: [
    { id: 's1', name: 'Warm-up', role: 'warmup', minutes: 3, items: [it('pelvic-lift', 150, '10', [R, R, B])] },
    { id: 's2', name: 'Footwork', role: 'warmup', minutes: 8, items: [it('footwork-series', 300, '10 each', [R, R, B]), it('single-leg-press', 120, '8 each side', [R, R, B])] },
    { id: 's3', name: 'Hips & hamstrings', role: 'build', minutes: 7, items: [it('bridging-reformer', 180, '10', [R, R, B]), it('supine-hamstring-curl-straps', 180, '10', [B])] },
    { id: 's4', name: 'Standing & kneeling legs', role: 'build', minutes: 11, bothSides: true, items: [
      it('standing-lunge', 100, '8 each side', [B], { group: 'g_stand', options: [{ id: 'o1', kind: 'regression', title: 'Hands on the footbar' }, { id: 'o2', kind: 'progression', title: 'Add a pulse at the bottom' }] }),
      it('skater', 100, '10 each side', [B], { group: 'g_stand' }),
      it('side-splits', 100, '8', [B], { group: 'g_stand', layers: [{ text: 'Arms reach out to the sides' }] })] },
    { id: 's5', name: 'Arms & back', role: 'build', minutes: 7, items: [it('kneeling-chest-press', 180, '10', [B]), it('swan-long-box', 180, '6', [B])] },
    { id: 's6', name: 'Core', role: 'peak', minutes: 6, items: [it('hundred-reformer', 150, '100 breaths', [B]), it('short-box-round-back', 150, '6', [B])] },
    { id: 's7', name: 'Cool-down', role: 'cooldown', minutes: 5, items: [it('mermaid', 180, '4 each side', [B]), it('kneeling-lunge-stretch', 120, '45 s each side', [B])] },
  ],
  reviews: [{ at: '2026-11-11T21:00:00.000Z', worked: 'The standing legs trio ran with no spring changes and kept everyone moving.', change: 'Give the cool-down the full five minutes.', studioName: 'Harbour Street Studio' }],
  createdAt: at('2026-10-20'), updatedAt: at('2026-11-12'),
};
const fit = {
  id: 'c_fit', title: 'Reformer Fit · Core and arms', apparatus: 'reformer', level: lvl(1), lengthMin: 45, classType: setup.classTypes[1]?.id, studioId: 'st_harbour', fav: true, springBudget: 4,
  segments: [
    { id: 'f1', name: 'Footwork', role: 'warmup', minutes: 5, items: [it('footwork-series', 240, '10 each', [R, R, B])] },
    { id: 'f2', name: 'Jump board', role: 'build', minutes: 7, items: [it('jumping', 300, '3 × 1 min', [R, B])] },
    { id: 'f3', name: 'Arms & back', role: 'build', minutes: 8, items: [it('kneeling-arm-series', 240, '8 each', [Y]), it('rowing-back', 180, '6', [Y])] },
    { id: 'f4', name: 'Core', role: 'peak', minutes: 9, items: [it('plank-knee-tucks', 180, '10', [B]), it('teaser-long-box', 150, '5', [B]), it('ab-curl-in-straps', 150, '8', [Y])] },
    { id: 'f5', name: 'Cool-down', role: 'cooldown', minutes: 4, items: [it('mermaid', 150, '3 each side', [B])] },
  ],
  createdAt: at('2026-10-02'), updatedAt: at('2026-11-10'),
};
const mat = {
  id: 'c_mat', title: 'Mat Basics · Thursday', apparatus: 'mat', level: lvl(0), lengthMin: 45, studioId: 'st_hall',
  segments: [
    { id: 'm1', name: 'Warm-up', role: 'warmup', minutes: 8, items: [it('imprint', 90, '5 breaths'), it('pelvic-curl', 120, '8'), it('cat-cow', 90, '6')] },
    { id: 'm2', name: 'Core', role: 'build', minutes: 15, items: [it('hundred-mat', 120, '100 breaths'), it('roll-up', 120, '6'), it('one-leg-circle', 120, '5 each way'), it('single-leg-stretch', 120, '8 each side')] },
    { id: 'm3', name: 'Back and sides', role: 'peak', minutes: 14, items: [it('swan-prep', 120, '6'), it('swimming', 90, '30 s'), it('side-kick-series', 240, 'each side')] },
    { id: 'm4', name: 'Cool-down', role: 'cooldown', minutes: 8, items: [it('spine-stretch-forward', 120, '5'), it('saw', 120, '4 each side'), it('childs-pose', 120, '5 breaths')] },
  ],
  createdAt: at('2026-09-14'), updatedAt: at('2026-11-05'),
};
const slow = {
  id: 'c_slow', title: 'Slow Sunday Stretch', apparatus: 'reformer', level: lvl(0), lengthMin: 50, studioId: 'st_harbour',
  segments: [
    { id: 'w1', name: 'Warm-up', role: 'warmup', minutes: 10, items: [it('cat-cow-reformer', 120, '6', [B]), it('footwork-series', 240, '8 each', [R, B])] },
    { id: 'w2', name: 'Long and slow', role: 'build', minutes: 25, items: [it('feet-in-straps-stretches', 300, 'slowly', [B]), it('elephant', 180, '6', [B]), it('mermaid', 180, '4 each side', [B])] },
    { id: 'w3', name: 'Cool-down', role: 'cooldown', minutes: 15, items: [it('childs-pose-reformer', 180, '5 breaths', [B])] },
  ],
  createdAt: at('2026-11-01'), updatedAt: at('2026-11-01'),
};
const slot = (id, start, lengthMin, more = {}) => ({ id, start, lengthMin, ...more });
const shift = (id, date, name, studioId, slots, more = {}) => ({ id, date, name, studioId, slots, updatedAt: at(date), ...more });
const taught = (id, d, c, slugs) => ({ id, classId: c.id, title: c.title, at: `${d}T20:00:00.000Z`, studioId: c.studioId, studioName: c.studioId === 'st_hall' ? 'Northside Hall' : 'Harbour Street Studio', minutes: c.lengthMin, slugs });
const legSlugs = ['standing-lunge', 'skater', 'side-splits'];
const DATA = {
  v: 2,
  settings: { welcomed: true, deviceName: 'Sam', seenVersion: '0.8.0', opening: false, holidays: false, theme: process.env.THEME || 'light', accent: 'blue', usualStudio: 'st_harbour',
    lastBackup: '2026-11-18T06:00:00.000Z', lastCopy: '2026-11-17T09:00:00.000Z', savesSinceCopy: 0, timesheet: { on: false, asked: true, count: 'class', rates: {} } },
  studios: [
    { id: 'st_harbour', name: 'Harbour Street Studio', hasReformers: true, brand: 'balanced_body', reformers: 10, props: { box: 4, magic_circle: 6, ball: 6 }, setup, updatedAt: at('2026-09-01') },
    { id: 'st_hall', name: 'Northside Hall', hasReformers: false, apparatus: 'mat', brand: 'balanced_body', reformers: 0, props: { magic_circle: 12, band: 12 }, setup: matSetup, updatedAt: at('2026-09-01') },
  ],
  classes: [legs, fit, mat, slow],
  taught: [taught('t1', '2026-10-27', legs, legSlugs), taught('t2', '2026-11-03', legs, legSlugs), taught('t3', '2026-11-10', legs, legSlugs), taught('t4', '2026-11-12', mat, mat.segments.flatMap((s) => s.items.map((i) => i.slug))), taught('t5', '2026-11-15', fit, [])],
  favMoves: ['mermaid', 'footwork-series', 'hundred-reformer', 'side-splits'],
  notes: { mermaid: 'Cue the reach long before the side bend.' },
  blocks: [{ id: 'b_stand', name: 'Standing legs trio', apparatus: 'reformer', sections: ['lower'], notes: 'One blue spring the whole way through.', items: legs.segments[3].items.map((i) => ({ ...i, group: undefined })), createdAt: at('2026-10-20'), updatedAt: at('2026-10-20') },
    { id: 'b_core', name: 'Core on the long box', apparatus: 'reformer', sections: ['core'], items: [it('teaser-long-box', 150, '5', [B]), it('swan-long-box', 150, '6', [B])], createdAt: at('2026-10-21'), updatedAt: at('2026-10-21') }],
  favBlocks: ['b_stand'],
  shifts: [
    shift('sh_mon', '2026-11-16', 'Monday evening', 'st_harbour', [slot('k1', '18:00', 45, { flowId: 'c_fit', taughtAt: '2026-11-16T08:50:00.000Z', note: 'Jump board was a hit. Keep it.' })]),
    shift('sh_wed', '2026-11-18', 'Wednesday mornings', 'st_harbour', [slot('k2', '06:00', 50, { flowId: 'c_legs' }), slot('k3', '07:00', 45, { flowId: 'c_fit', room: 'Two first-timers, one pregnancy' }), slot('k4', '09:30', 50)], { repeatId: 'r_wed' }),
    shift('sh_thu', '2026-11-19', 'Northside mat', 'st_hall', [slot('k5', '09:00', 45, { flowId: 'c_mat' })]),
    shift('sh_sat', '2026-11-21', 'Saturday mornings', 'st_harbour', [slot('k6', '07:00', 50, { flowId: 'c_legs' }), slot('k7', '08:00', 50, { flowId: 'c_slow' }), slot('k8', '09:00', 45, { flowId: 'c_fit', cover: 'Alex' })]),
    shift('sh_wed2', '2026-11-25', 'Wednesday mornings', 'st_harbour', [slot('k9', '06:00', 50, { flowId: 'c_legs' }), slot('k10', '07:00', 45)], { repeatId: 'r_wed' }),
  ],
  shiftTemplates: [{ id: 'tp_sat', name: 'Saturday mornings', studioId: 'st_harbour', start: '07:00', gapMin: 10, slots: [{ lengthMin: 50 }, { lengthMin: 50 }, { lengthMin: 45 }], updatedAt: at('2026-09-01') }],
  device: { id: 'd_sam', devices: [], calEvents: {} },
};

// ------------------------------------------------------------------ the browser
const engine = process.env.ENGINE === 'chromium' ? chromium : webkit;
const browser = await engine.launch();
const log = [];
async function open(viewport, theme = 'light') {
  const ctx = await browser.newContext({ viewport, deviceScaleFactor: 2, locale: 'en-AU', timezoneId: 'Australia/Brisbane', colorScheme: theme === 'dark' ? 'dark' : 'light', hasTouch: viewport.width < 900, isMobile: false });
  await ctx.clock.install({ time: new Date(NOW) });
  const data = JSON.stringify({ ...DATA, settings: { ...DATA.settings, theme } });
  await ctx.addInitScript((d) => { if (!localStorage.getItem('plentyflow.seeded')) { localStorage.setItem('plentyflow.data', d); localStorage.setItem('plentyflow.seeded', '1'); } }, data);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => log.push('page error: ' + e.message));
  page.on('console', (m) => { if (m.type() === 'error') log.push('console: ' + m.text()); });
  await page.goto(URL_);
  await page.clock.runFor(1500);
  await page.waitForTimeout(800);
  return { ctx, page };
}
async function settle(page) { await page.clock.runFor(1200).catch(() => {}); await page.waitForTimeout(600); }
async function shot(page, name) {
  await settle(page);
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  const text = await page.evaluate(() => document.body.innerText.slice(0, 1500));
  log.push(`== ${name}\n${text}\n`);
}
const tab = async (page, label) => { await page.locator('.tabbar button', { hasText: label }).first().click(); await settle(page); };
const tap = async (page, text, exact = false) => { await page.getByText(text, { exact }).first().click(); await settle(page); };
const step = async (name, fn) => { try { await fn(); } catch (e) { log.push(`!! ${name}: ${e.message.split('\n')[0]}`); } };

const PHONE = { width: 390, height: 844 };
{
  const { page } = await open(PHONE);
  await step('home', async () => shot(page, '01-home'));
  await step('flows', async () => { await tab(page, 'Flows'); await shot(page, '02-flows'); });
  await step('flow', async () => { await tap(page, 'Reformer Flow · Strong legs'); await shot(page, '03-flow'); });
  await step('flow-block', async () => {
    await page.getByText('Standing legs trio').first().scrollIntoViewIfNeeded();
    await page.evaluate(() => { const el = [...document.querySelectorAll('*')].find((e) => e.children.length === 0 && /Standing & kneeling legs/.test(e.textContent || '')); el?.scrollIntoView({ block: 'start' }); });
    await shot(page, '04-flow-block');
  });
  await step('checks', async () => { await page.evaluate(() => window.scrollTo(0, 0)); await page.locator('.stat').first().click(); await settle(page); await shot(page, '05-checks'); });
  await step('play', async () => {
    await tab(page, 'Flows'); await tab(page, 'Flows'); await tap(page, 'Reformer Flow · Strong legs');
    await page.getByLabel('Play this flow').first().click(); await settle(page);
    await shot(page, '06-play-start');
    await page.getByRole('button', { name: /^Start/ }).first().click(); await settle(page);
    await page.clock.runFor(42000).catch(() => {});
    await shot(page, '06-play');
    await page.keyboard.press('Escape').catch(() => {});
  });
  await page.reload(); await settle(page);
  await step('calendar', async () => { await tab(page, 'Calendar'); await shot(page, '07-calendar'); });
  await step('week', async () => { await page.getByRole('button', { name: 'Week', exact: true }).first().click(); await settle(page); await shot(page, '07-week'); });
  await step('shift', async () => { await page.locator(':text("Wednesday mornings"):visible').first().click(); await settle(page); await shot(page, '08-shift'); });
  await step('movements', async () => { await tab(page, 'Movements'); await shot(page, '09-movements'); });
  await step('movement', async () => { await tap(page, 'Mermaid', true); await shot(page, '10-movement'); });
  await step('studios', async () => { await tab(page, 'More'); await shot(page, '11-more'); await tap(page, 'My studios'); await shot(page, '12-studios'); await tap(page, 'Harbour Street Studio'); await shot(page, '13-studio'); });
  await step('settings', async () => { await tab(page, 'More'); await tab(page, 'More'); await tap(page, 'Settings', true); await shot(page, '14-settings'); });
  await step('look', async () => { await tap(page, 'Look and colours'); await shot(page, '15-look'); });
  await step('blocks', async () => { await tab(page, 'Movements'); await tab(page, 'Movements'); await page.getByRole('button', { name: /^Blocks/ }).first().click(); await settle(page); await shot(page, '16-blocks'); await tap(page, 'Standing legs trio'); await shot(page, '16-block'); });
  await step('sheet', async () => { await tab(page, 'Flows'); await tab(page, 'Flows'); await tap(page, 'Reformer Flow · Strong legs'); await page.getByRole('button', { name: 'Settings', exact: true }).first().click(); await settle(page); await shot(page, '17-flow-settings'); await tap(page, 'Run sheet'); await shot(page, '18-run-sheet'); });
}
{
  const { page } = await open(PHONE, 'dark');
  await step('dark-home', async () => shot(page, '19-home-dark'));
  await step('dark-flow', async () => { await tab(page, 'Flows'); await tap(page, 'Reformer Flow · Strong legs'); await shot(page, '20-flow-dark'); });
}
{
  const { page } = await open({ width: 1366, height: 1024 });
  await step('ipad-flow', async () => { await page.locator('.sidebar button', { hasText: 'Flows' }).first().click(); await settle(page); await tap(page, 'Reformer Flow · Strong legs'); await shot(page, '21-ipad-flow'); });
  await step('ipad-movements', async () => { await page.locator('.sidebar button', { hasText: 'Movements' }).first().click(); await settle(page); await tap(page, 'Mermaid', true); await shot(page, '22-ipad-movements'); });
  await step('ipad-calendar', async () => { await page.locator('.sidebar button', { hasText: 'Calendar' }).first().click(); await settle(page); await shot(page, '23-ipad-calendar'); });
}
await browser.close();
fs.writeFileSync(path.join(OUT, 'log.txt'), log.join('\n'));
console.log(log.filter((l) => l.startsWith('!!') || l.startsWith('page') || l.startsWith('console')).join('\n') || 'every step ran');
