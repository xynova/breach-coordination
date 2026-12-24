// Runs index.html in headless Chrome against the repo's CSV files, with a stand-in for the
// dashboard type's `dash` library. Usage, from dashboard/:  npm install && node check.mjs [--shot DIR]
import {chromium} from 'playwright-core';
import {readFileSync, writeFileSync, mkdtempSync, mkdirSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const DATASETS = {incidents: 'incidents', months_postings: 'postings-by-month', postings: 'ransomware-live-postings',
  group_profiles: 'group-profiles', law_by_group: 'law-enforcement-by-group', hygiene: 'hygiene-by-group',
  coord_tests: 'coordination-tests', shared_victims: 'shared-victims'};
const page = process.argv.includes('--page') ? process.argv[process.argv.indexOf('--page') + 1] : join(here, 'index.html');
const shot = process.argv.includes('--shot') ? process.argv[process.argv.indexOf('--shot') + 1] : null;

const d3 = readFileSync(join(here, 'node_modules/d3/dist/d3.min.js'), 'utf8');
const csv = Object.fromEntries(Object.entries(DATASETS).map(([id, f]) => [id, readFileSync(join(here, '..', f + '.csv'), 'utf8')]));

const stub = `
window.__errors = [];
window.onerror = (m, s, l, c, e) => { __errors.push(String(e && e.stack || m)); };
const CSV = ${JSON.stringify(csv).replace(/</g, '\\u003c')};
const calcs = {}, draws = {}, listeners = [], cache = {}; let params = {month: '2026-12'};
window.dash = {
  calc(id, c) { calcs[id] = c; },
  data(id) {
    if (cache[id]) return cache[id];
    try {
      if (CSV[id] != null) { const p = d3.csvParse(CSV[id]); const rows = p.map((r) => Object.fromEntries(p.columns.map((k) => [k, r[k] === '' ? null : r[k]]))); return cache[id] = {status: 'ok', data: rows, columns: p.columns}; }
      const c = calcs[id]; if (!c) { __errors.push('no dataset or calc: ' + id); return {status: 'missing', data: []}; }
      const inputs = c.inputs.map((i) => dash.data(i).data);
      return cache[id] = {status: 'ok', data: c.fn(...structuredClone(inputs))};
    } catch (e) { __errors.push(id + ': ' + e.stack); return {status: 'error', data: []}; }
  },
  draw(name, d) { draws[name] = d; },
  onData(fn) { listeners.push(fn); },
  params: () => ({...params}),
  setParams(p) { Object.assign(params, p); for (const k in cache) delete cache[k]; render(); },
};
const mounted = new Map();
function render() {
  for (const el of document.querySelectorAll('[data-draw]')) {
    const d = draws[el.dataset.draw]; if (!d) { __errors.push('no draw: ' + el.dataset.draw); continue; }
    try {
      if (typeof d === 'function') d(el);
      else { if (!mounted.has(el)) mounted.set(el, d.mount(el)); d.update(el, mounted.get(el)); }
    } catch (e) { __errors.push(el.dataset.draw + ': ' + e.stack); }
  }
  for (const fn of listeners) try { fn(); } catch (e) { __errors.push('onData: ' + e.stack); }
}
window.__render = render;
`;

const body = readFileSync(page, 'utf8');
const scripts = [...body.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
const markup = body.replace(/<script>[\s\S]*?<\/script>/g, '');
const tag = (s) => '<script>' + s + '</' + 'script>';
const html = '<!DOCTYPE html><meta charset="utf-8"><body style="margin:16px;font-family:system-ui"><div id="dash-root">' + markup
  + '</div>' + tag(d3) + tag(stub) + scripts.map((s) => tag('{' + s + '}')).join('') + tag('__render()');
const dir = mkdtempSync(join(tmpdir(), 'dashcheck-'));
writeFileSync(join(dir, 'page.html'), html);

// Figures worked out here from the CSV files, apart from the page's own code. A new cut-off date changes CUTOFF.
const CUTOFF = '2026-12-23', PATCH = '2026-12-08';
function expected() {
  const d3csv = (id) => parse(csv[id]);
  const inc = d3csv('incidents'), posts = d3csv('months_postings');
  const dec = inc.filter((r) => r.month === '2026-12');
  const conf = dec.filter((r) => r.claim_only === 'no' && r.advisory === 'no');
  const n = Number(CUTOFF.slice(8));
  const perDay = (m) => (posts.filter((r) => r.discovered_utc.startsWith(m) && Number(r.discovered_utc.slice(8, 10)) <= n).length / n).toFixed(1);
  const names = (r, w) => (r.victim + ' ' + r.summary).toLowerCase().includes(w);
  const after = conf.filter((r) => r.date >= PATCH), au = conf.filter((r) => r.country.split(';').includes('AU'));
  const days = n - Number(PATCH.slice(8)) + 1;
  return {
    'monthly.f10_per_day.0': perDay('2026-10'), 'monthly.f10_per_day.1': perDay('2026-11'), 'monthly.f10_per_day.2': perDay('2026-12'),
    'means.confirmed_per_day.0': (conf.filter((r) => r.date < PATCH).length / 7).toFixed(1),
    'means.confirmed_per_day.1': (after.length / days).toFixed(1),
    'yotpo.victims.0': String(conf.filter((r) => names(r, 'yotpo')).length),
    'yotpo.au.0': String(au.filter((r) => names(r, 'yotpo')).length),
    'au_summary.incidents.0': String(au.length),
    'shared_n.victims.0': String(d3csv('shared_victims').length),
    'notices_n.claims.0': String(inc.filter((r) => r.confirmed_by_notice === 'yes').length),
  };
}
function parse(text) {
  const rows = [[]]; let cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') q = false; else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',') { rows.at(-1).push(cell); cell = ''; }
    else if (c === '\n') { rows.at(-1).push(cell.replace(/\r$/, '')); cell = ''; rows.push([]); }
    else cell += c;
  }
  const [head, ...body] = rows.filter((r) => r.length > 1);
  return body.map((r) => Object.fromEntries(head.map((k, i) => [k, r[i]])));
}
let checked = 0;

// Each constraint in AGENTS.md states what it requires, how it is enforced and what to do when broken.
const agentProblems = readFileSync(join(here, 'AGENTS.md'), 'utf8').split(/^(?=\*\*CONSTRAINT)/m).slice(1)
  .filter((b) => !/\b(MUST|NEVER|ALWAYS)\b/.test(b) || !b.includes('Enforcement:') || !b.includes('Violation:'))
  .map((b) => 'AGENTS.md constraint incomplete: ' + b.slice(0, 80));

const browser = await chromium.launch({channel: 'chrome', headless: true});
const problems = [...agentProblems];
let rules = [];
for (const width of [1280, 400]) {
  const p = await browser.newPage({viewport: {width, height: 900}});
  p.on('pageerror', (e) => problems.push('page error: ' + e.message));
  await p.goto('file://' + join(dir, 'page.html') + '#check');
  await p.waitForTimeout(1500);
  problems.push(...(await p.evaluate(() => window.__errors)).map((e) => width + 'px ' + e));
  const got = await p.evaluate(() => window.checkRules ? window.checkRules() : null);
  if (!got) problems.push('page has no checkRules()');
  else rules.push(...got.map((r) => ({...r, width})));
  const drawn = await p.evaluate(() => [...document.querySelectorAll('[data-draw="num"]')].map((e) => [e.dataset.source + '.' + e.dataset.field + '.' + (e.dataset.row || 0), e.textContent.replace(/,/g, '')]));
  for (const [key, want] of Object.entries(expected())) {
    const got = drawn.filter(([k]) => k === key);
    if (!got.length) problems.push(`${width}px number not on the page: ${key}`);
    for (const [, v] of got) { checked++; if (v !== want) problems.push(`${width}px ${key}: page says ${v}, data says ${want}`); }
  }
  if (shot) {
    mkdirSync(shot, {recursive: true});
    await p.screenshot({path: join(shot, width + '.png'), fullPage: true});
    writeFileSync(join(shot, width + '.txt'), await p.evaluate(() => document.getElementById('dash-root').innerText));
  }
  await p.close();
}
await browser.close();
for (const r of rules) if (!r.ok) problems.push(`${r.width}px rule failed: ${r.rule} (${r.detail})`);
for (const x of problems) console.log(x);
console.log(`${checked} page numbers checked against the data, ${rules.length} rule results, ${problems.length} problems`);
process.exit(problems.length ? 1 : 0);
