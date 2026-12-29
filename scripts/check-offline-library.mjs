/**
 * Check a local pack exported by this repository. File URLs only. Run with
 * --all to visit each English and Chinese edition and seek every input.
 */
import { chromium, firefox, webkit } from '@playwright/test';
import { unzipSync } from 'fflate';
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { derivation } from '../src/lib/paper-portable.ts';
import { comparisonFrame } from '../src/lib/paper-frame.ts';
import { equationKeys } from '../src/data/paper-keys/index.ts';
import { claimFor } from '../src/lib/paper-claim.ts';
import { evidenceChecks } from '../src/data/paper-evidence/index.ts';
import { chartQuestion } from '../src/lib/paper-chart-question.ts';
import { chartSources } from '../src/lib/paper-chart-pages.ts';
import { contrast, rangeOf } from '../src/lib/research-comparison.ts';
import { evidenceTrail } from '../src/lib/paper-portable.ts';
import papers from '../src/data/papers.json' with { type: 'json' };
import { paperSequences } from '../src/data/paper-sequences.ts';
import { stepSolutions } from '../src/data/paper-solutions/index.ts';
import { predictions } from '../src/data/paper-predictions/index.ts';
import { reviewFor } from '../src/data/research/index.ts';
import { demoFor } from '../src/data/paper-experiments.ts';
import { preparePrediction } from '../src/lib/paper-prediction.ts';
import { packProgram } from '../src/lib/paper-pack/index.ts';
import { studioProgram } from '../src/lib/studio-program.ts';
import { paperProgram } from '../src/lib/paper-python.ts';
import { recipes } from '../src/data/paper-python.ts';
import { paperFocusCount, paperModeCount, paperStart } from '../src/lib/paper-equations.ts';
import { traceValue } from '../src/lib/paper-trace.ts';
import { makePlot } from '../src/lib/change-plot.ts';
import { pct, plotLabel } from '../src/lib/plot-label.ts';

const directory = mkdtempSync(join(tmpdir(), 'ai-wiki-offline-'));
const all = process.argv.includes('--all');
const dist = process.env.PAPER_DIST || 'dist';
const archive = process.env.PAPER_PACK || join(dist, 'examples', 'ai-wiki-papers.zip');
const screens = process.env.PAPER_SCREENSHOTS;
const guides = paperSequences.flatMap((s) => s.reading.map((v) => v.id));
const shortlist = [
  'attention-all-you-need',
  'flashattention',
  'switch-transformers',
  'deep-residual-learning-image-recognition',
  'long-short-term-memory',
  'efficient-memory-management-large-language',
  'outrageously-large-neural-networks',
  'causal-diagrams-empirical-research',
  'q-learning',
  'maximum-likelihood-incomplete-data-em',
];
const at = (path) => pathToFileURL(join(directory, path)).href;
let browser;
try {
  const file = readFileSync(archive);
  const files = unzipSync(file);
  assert(file.byteLength < 24 * 1024 * 1024, 'Check asset size');
  const read = (key) => Buffer.from(files[key]).toString('utf8');
  const sum = read('SHA256SUMS').trim().split('\n');
  assert.equal(sum.length, Object.keys(files).length - 1);
  const keys = new Set(sum.map((row) => row.slice(66)));
  assert.equal(keys.size, sum.length);
  for (const line of sum) {
    const name = line.slice(66);
    assert(/^[a-zA-Z0-9._-]+(?:\/[a-zA-Z0-9._-]+)?$/.test(name) && !name.includes('..'));
    assert.equal(createHash('sha256').update(files[name]).digest('hex'), line.slice(0, 64));
    const dest = join(directory, name);
    mkdirSync(dirname(dest), { recursive: true });
    writeFileSync(dest, files[name]);
  }
  assert.deepEqual(
    JSON.parse(read('manifest.json')).paths.flatMap((s) => s.order),
    guides,
  );
  assert.equal(guides.length, 200);
  assert.equal(new Set(guides).size, 200);
  for (const ext of ['ipynb', 'py', 'html'])
    assert.equal(
      [...keys].filter((name) => name.endsWith('.' + ext)).length,
      ext === 'html' ? 402 : 400,
    );
  assert.equal([...keys].filter((name) => name.endsWith('.png')).length, 200);
  const counts = {
    decoded: 0,
    noScript: 0,
    definitions: 0,
    html: 0,
    linked: 0,
    ui: 0,
    snapshots: 0,
    programs: 0,
    figures: 0,
    decisions: 0,
    comparisons: 0,
    pairedFigures: 0,
    chartQuestions: 0,
    citations: 0,
  };
  for (const name of keys) {
    if (!name.endsWith('.html')) continue;
    counts.html++;
    const html = read(name);
    assert(
      !/class="katex-error"|<script(?! src="(?:\.\.\/)?assets\/pack\.js" defer>)/.test(html),
      name,
    );
    for (const [, attribute, target] of html.matchAll(/\b(href|src)="([^"]+)"/g)) {
      if (attribute === 'href' && target.startsWith('https://')) continue;
      const link = new URL(target, at(name));
      assert.equal(link.protocol, 'file:');
      const rel = link.href.split('#')[0].slice(at('index.html').length - 'index.html'.length);
      assert(keys.has(rel), name + ' missing ' + target);
      if (link.hash)
        assert(
          read(rel).includes('id="' + link.hash.slice(1) + '"'),
          name + ' missing anchor ' + target,
        );
      counts.linked++;
    }
  }
  for (const lang of ['en', 'zh'])
    for (const id of guides) {
      const stem = lang + '/' + id;
      const portable = files[stem + '.ipynb'];
      assert(
        Buffer.from(portable).equals(
          readFileSync(dist + '/' + lang + '/examples/papers/' + id + '.ipynb'),
        ),
        stem + ' stale notebook',
      );
      const data = JSON.parse(read(stem + '.ipynb'));
      const fig = data.cells.find((c) => c.id === 'plot').attachments['inputs.png']['image/png'];
      assert(Buffer.from(fig, 'base64').equals(files['plots/' + id + '.png']));
      counts.figures++;
      const parts = data.cells.filter((c) => c.cell_type === 'code').map((c) => c.source);
      assert.equal(read(stem + '.py'), packProgram(parts));
      assert.equal(
        read(stem + '.html').split('<div data-case=').length - 1,
        reference(id).length,
        stem + ' input coverage',
      );
      counts.programs++;
      const row = data.cells.find((c) => c.id === 'path-answer');
      assert.ok(!stepSolutions[id].math || row.source.includes(stepSolutions[id].math));
      const doc = reviewFor.get(id);
      const cited = chartSources(id, doc.fullText ?? papers.find((p) => p.id === id).url, lang);
      const refs = read(stem + '.html').match(/<p class="chart-pages">(.*?)<\/p>/)?.[1] ?? '';
      assert.equal((refs.match(/<a /g) ?? []).length, cited.pages.length, stem);
      for (const c of cited.pages) {
        assert.ok(
          refs.includes('href="' + c.href.replaceAll('&', '&amp;') + '"') && refs.includes(c.label),
          stem,
        );
        assert.ok(data.cells.find((c) => c.id === 'evidence').source.includes(c.href), stem);
      }
      for (const part of evidenceTrail(
        papers.find((p) => p.id === id),
        lang,
      )) {
        for (const item of [part.primary, part.other].filter(Boolean)) {
          assert.ok(
            read(stem + '.html').includes('href="' + item.href.replaceAll('&', '&amp;') + '"'),
            id + ' HTML citation',
          );
          assert.ok(
            data.cells.find((c) => c.id === 'evidence-links').source.includes(item.href),
            id + ' notebook citation',
          );
          counts.citations++;
        }
      }
    }
  console.log(
    'Pack',
    file.byteLength,
    'bytes',
    Object.keys(files).length,
    'files',
    JSON.stringify(counts),
  );
  function reference(id) {
    const r = reviewFor.get(id);
    if (r.model) return r.model.rows.map((row) => [traceValue(row[0]), traceValue(row[3])]);
    const d = demoFor.get(id),
      state = paperStart(d);
    const { metric, points } = makePlot(d, state.mode, d.kind === 'flash' ? 0 : state.focus);
    return points.map(({ x, y }) => [
      traceValue(x),
      metric.unit === 'probability' ? pct(y) : plotLabel(y),
    ]);
  }
  const engine = process.env.PAPER_BROWSER || 'chromium';
  assert.ok(['chromium', 'webkit', 'firefox'].includes(engine));
  browser = await { chromium, webkit, firefox }[engine].launch({
    executablePath: process.env.PAPER_BROWSER_PATH || undefined,
  });
  console.log(engine, browser.version());
  // Reading, formulas, result tables and original code survive even when
  // downloaded-file scripts are disallowed. Browser exercises need scripting.
  const plain = await browser.newContext({
    offline: true,
    javaScriptEnabled: false,
    viewport: { width: 390, height: 870 },
  });
  try {
    const tab = await plain.newPage();
    tab.setDefaultTimeout(12000);
    for (const lang of ['en', 'zh']) {
      await tab.goto(at(lang === 'en' ? 'index.html' : 'zh.html'));
      assert.equal(await tab.locator('li:visible').count(), guides.length);
      assert.equal(await tab.locator('.filters:visible').count(), 0);
      for (const id of ['attention-all-you-need', 'switch-transformers']) {
        await tab.goto(at(lang + '/' + id + '.html'));
        assert.equal(await tab.locator('#method math').count(), 1);
        assert.equal(await tab.locator('#try .choices:visible').count(), 0);
        assert.equal((await tab.locator('#try svg:visible').count()) > 0, true);
        const key = tab.locator('#paper-key');
        await key.locator('summary').press('Enter');
        assert.equal(await key.locator('dd:visible').count(), equationKeys[id].length);
        await tab.locator('#result summary').click();
        assert.equal(await tab.locator('#result tbody tr:visible').count(), 3);
        await tab.locator('#claim-check summary').press('Enter');
        assert(
          (await tab.locator('#claim-reason div').innerText()).includes(
            evidenceChecks[id].why[lang],
          ),
        );
        await tab.locator('.proof-data summary').press('Enter');
        assert.equal(
          await tab.locator('.proof-data tbody tr:visible').count(),
          reviewFor.get(id).comparison.rows.length,
        );
        await tab.locator('#code details:not([hidden]) summary').last().press('Enter');
        assert.equal(await tab.locator('#code pre:visible').count(), 1);
        assert.equal(await tab.locator('.files a[download]').count(), 2);
        counts.noScript++;
      }
    }
  } finally {
    await plain.close();
  }
  const context = await browser.newContext({
    offline: true,
    viewport: { width: 1270, height: 930 },
    reducedMotion: 'reduce',
  });
  const page = await context.newPage();
  const header = '# AI Wiki · MIT · https://github.com/Horace-Maxwell/AI-Wiki\n';
  const errors = [];
  page.setDefaultTimeout(8800);
  // The archive check navigates the same tab through 400 local documents.
  // Give file navigation its normal Playwright budget during process swaps.
  // Keep the tighter deadline for all interactive checks.
  page.setDefaultNavigationTimeout(30000);
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text().slice(0, 185));
  });
  page.on('request', (request) => {
    if (/^https?:/.test(request.url())) errors.push('unexpected network request ' + request.url());
  });
  async function shot(name) {
    if (!screens) return;
    mkdirSync(screens, { recursive: true });
    // A scroll into a long file can precede WebKit painting the new tiles.
    // Capture the diagram after fonts settle and the next frames have painted.
    await page.evaluate(async () => {
      await document.fonts.ready;
      for (let i = 0; i < 4; i++) await new Promise((resolve) => requestAnimationFrame(resolve));
    });
    await page.screenshot({
      path: join(resolve(screens), 'pack-' + name + '.png'),
      caret: 'initial',
    });
  }
  for (const lang of ['en', 'zh']) {
    const home = lang === 'en' ? 'index.html' : 'zh.html';
    await page.setViewportSize({ width: lang === 'en' ? 1270 : 390, height: 930 });
    await page.goto(at(home));
    await page.locator('#query:visible').waitFor();
    assert.equal(await page.locator('li:visible').count(), 200);
    await shot(lang + '-shelf');
    await page.locator('#query').fill('FlashAttention');
    await page.locator('#paths').selectOption('serving');
    const link = page.locator('li:visible a[href$="/flashattention.html"]');
    await link.waitFor();
    const translated = await page.locator('.language').getAttribute('href');
    await Promise.all([
      page.waitForURL(translated, { waitUntil: 'load' }),
      page.locator('.language').click(),
    ]);
    assert.equal(await page.inputValue('#query'), 'FlashAttention');
    assert.equal(await page.inputValue('#paths'), 'serving');
    await page.locator('#reset').click();
    assert.equal(await page.locator('li:visible').count(), 200);
    await page.goto(at(lang + '/attention-all-you-need.html') + '#try');
    await page.locator('button[data-guess=same]').press('Enter');
    assert(await page.locator('#result').evaluate((d) => d.open));
    await page.locator('[data-go]').last().click();
    const final = await page.inputValue('#case');
    const masked = await page.locator('#out').innerText();
    await page.locator('[data-mode="1"]').press('Space');
    await page.locator('#focus').selectOption({ value: '1' });
    assert.notEqual(await page.locator('#out').innerText(), masked);
    const unmasked = await page.locator('#out').innerText();
    const code = await page.locator('#current-code code').textContent();
    assert.ok(
      code.includes('visible = 4') && code.includes('word = 2'),
      'Unexpected mask or focus ' +
        JSON.stringify({ errors, code, focus: await page.inputValue('#focus') }),
    );
    const [download] = await Promise.all([
      page.waitForEvent('download'),
      page
        .locator('#current-code summary')
        .click()
        .then(() => page.locator('#save-current').click()),
    ]);
    assert.equal(readFileSync(await download.path(), 'utf8'), header + code + '\n');
    await page.locator('#basis').selectOption({ index: 4 });
    await page.locator('#versus').selectOption({ index: 0 });
    await page.locator('#magnify').press('Enter');
    const deck = page.locator('#studio-steps');
    await deck.locator('button').nth(1).press('Space');
    assert.equal(await deck.getAttribute('data-stage'), '2');
    const paired = await page.locator('.language').getAttribute('href');
    assert.equal(new URL(paired).searchParams.get('part'), '2');
    await Promise.all([
      page.waitForURL(paired, { waitUntil: 'load' }),
      page.locator('.language').click(),
    ]);
    assert.equal(await page.inputValue('#basis'), '4');
    assert.equal(await page.inputValue('#versus'), '0');
    assert.equal(await page.locator('[data-evidence]').getAttribute('data-zoom'), 'true');
    assert.equal(await deck.getAttribute('data-stage'), '2');
    assert.equal(await page.inputValue('#case'), final);
    assert.equal(await page.inputValue('#focus'), '1');
    assert.equal(await page.locator('[data-mode="1"]').getAttribute('aria-pressed'), 'true');
    assert.equal(await page.locator('#out').innerText(), unmasked);
    await page.locator('#revert').click();
    assert.equal(await deck.getAttribute('data-stage'), '1');
    assert.equal(await page.inputValue('#focus'), '3');
    assert.equal(await page.locator('[data-mode="0"]').getAttribute('aria-pressed'), 'true');
    assert.equal(await page.locator('html').getAttribute('lang'), lang === 'en' ? 'zh' : 'en');
    const list = all ? guides : shortlist;
    for (const [i, id] of list.entries()) {
      const width = all
        ? [320, 390, 768, 1320][(i + (lang === 'en' ? 0 : 1)) % 4]
        : lang === 'en'
          ? 1270
          : 390;
      await page.setViewportSize({ width, height: 942 });
      await page.emulateMedia({ colorScheme: all && i % 3 === 1 ? 'dark' : 'light' });
      const model = reference(id),
        question = preparePrediction(reviewFor.get(id), demoFor.get(id), predictions[id], lang);
      await page.goto(at(lang + '/' + id + '.html') + '#try');
      if (errors.length) throw Error(id + ' ' + errors.slice(0, 3).join(' '));
      const attachments = JSON.parse(read(lang + '/' + id + '.ipynb')).cells.flatMap((c) =>
        Object.values(c.attachments ?? {}).map((a) => a['image/png']),
      );
      const heights = await page.evaluate(
        async (encoded) =>
          Promise.all(
            encoded.map(async (body) => {
              const png = new Image();
              png.src = 'data:image/png;base64,' + body;
              await png.decode();
              return png.naturalHeight;
            }),
          ),
        attachments,
      );
      assert.equal(heights.filter((h) => h === 632 || h === 936).length, 1, id + ' plot');
      assert.ok(
        heights.length === 7 && heights.filter((h) => h === 280).length === 6,
        id + ' step figures',
      );
      counts.decoded += heights.length;
      const proof = reviewFor.get(id).comparison;
      const trial = chartQuestion(reviewFor.get(id), lang);
      if (trial) counts.chartQuestions++;
      const gaps = proof.rows.flatMap((_, a) =>
        proof.rows.map((_, b) => [
          a,
          b,
          contrast(proof, a, b).toFixed(proof.precision).replace(/^-/, '−'),
        ]),
      );
      counts.comparisons += gaps.length;
      counts.definitions += equationKeys[id].length;
      const results = await page.evaluate(
        async ({
          expected,
          runs,
          count,
          gaps,
          canZoom,
          defaultPair,
          percent,
          lang,
          claim,
          terms,
          trial,
          teaching,
        }) => {
          const $ = (key) => document.getElementById(key);
          await document.fonts.ready;
          const issues = [];
          const slider = $('case');
          const code = $('code');
          function verify(condition, msg) {
            if (!condition) issues.push(msg);
          }
          const checkWidth = () =>
            verify(document.documentElement.scrollWidth <= innerWidth + 1, 'page overflow');
          verify(document.querySelectorAll('.case-list [data-case]').length === count, 'rows');
          verify(document.querySelectorAll('.katex-error').length === 0, 'math');
          verify(document.querySelectorAll('.files a[download]').length === 2, 'downloads');
          verify($('result').dataset.correct === expected, 'answer key');
          document.querySelector('[data-guess="' + expected + '"]').click();
          verify($('feedback').textContent.length > 0 && $('result').open, 'answer choice');
          for (const el of document.querySelectorAll('details')) el.open = true;
          checkWidth();
          const modal = $('run-compare');
          const originalInput = slider.value;
          document.querySelector('[data-open-compare]').click();
          verify(modal.open, 'compare both runs');
          const formulas = [[], []];
          const more = modal.querySelector('details');
          const getMath = (el) =>
            Array.from(el.querySelectorAll('annotation'), (a) => a.textContent);
          if (more)
            more
              .querySelectorAll('.rc-panel')
              .forEach((panel, j) => formulas[j].push(...getMath(panel)));
          const steps = modal.querySelectorAll('[data-compare-step]');
          verify(steps.length === 3, 'three controls');
          steps.forEach((button, k) => {
            button.click();
            const row = modal.querySelector('[data-compare-row]:not([hidden])');
            verify(
              row.dataset.compareRow === String(k) &&
                button.getAttribute('aria-pressed') === 'true',
              'step ' + k,
            );
            const panels = row.querySelectorAll('.rc-panel');
            verify(panels.length === 2, 'two figures');
            panels.forEach((panel, j) => {
              verify(
                panel.querySelector('svg')?.getBoundingClientRect().width > 0,
                'drawing ' + [j, k],
              );
              verify(
                panel.querySelector('.rc-setting strong').textContent === runs[j].input,
                'paired input ' + [j, k],
              );
              verify(
                panel.querySelector('.rc-reading strong').textContent === runs[j].values[k],
                'paired value ' + [j, k],
              );
              verify(
                (panel.querySelector('[data-compare-caption]').textContent ||
                  row.querySelector('.rc-note').textContent) === runs[j].notes[k],
                'cue ' + [j, k],
              );
              verify(panel.scrollWidth <= panel.clientWidth + 2, 'panel width ' + [j, k]);
              formulas[j].push(...getMath(panel));
            });
            verify(modal.scrollWidth <= modal.clientWidth + 2, 'modal width');
          });
          runs.forEach((r, j) =>
            verify(JSON.stringify(r.equations) === JSON.stringify(formulas[j]), 'paired math ' + j),
          );
          modal.querySelector('[data-compare-close]').click();
          verify(!modal.open && slider.value === originalInput, 'compare keeps settings');
          const key = $('paper-key');
          const termsList = [...key.querySelectorAll('dd')];
          const markers = key.querySelectorAll('button[data-glyph]');
          verify(markers.length === terms.length, 'term count');
          for (const [ix, [item, label]] of terms.entries()) {
            const b = markers[ix];
            b.click();
            verify(
              b.dataset.glyph === item && b.getAttribute('aria-pressed') === 'true',
              'variable ' + item,
            );
            verify(
              termsList[ix].textContent === label && !termsList[ix].parentElement.hidden,
              'definition ' + item,
            );
            const hits = [...$('method').querySelectorAll('.math .key-lit')]
              .map((a) => a.textContent)
              .join('');
            verify(hits.includes(item), 'highlight ' + item + ' in ' + hits);
          }
          key.querySelector('[data-key-all]').click();
          verify(
            !key.querySelector('dl [hidden]') && !$('method').querySelector('.key-lit'),
            'all definitions',
          );
          checkWidth();
          const exercise = $('claim-check');
          const reasoning = $('claim-reason');
          const options = exercise.querySelectorAll('input');
          const readout = exercise.querySelector('[data-verdict]');
          const retry = exercise.querySelector('button');
          for (const choice of [1 - claim.target, claim.target]) {
            verify(
              options[choice].closest('label').textContent.includes(claim.choices[choice]),
              'inference text',
            );
            options[choice].click();
            verify(
              readout.textContent === (choice === claim.target ? claim.correct : claim.miss),
              'inference verdict',
            );
            verify(
              reasoning.open && reasoning.textContent.includes(claim.reason),
              'inference reasoning',
            );
            checkWidth();
            retry.click();
            verify(
              !reasoning.open && !exercise.querySelector('input:checked') && retry.hidden,
              'inference reset',
            );
          }
          const work = $('row-work');
          verify(!!work === teaching, 'derived chart');
          const lines = work ? [...work.querySelectorAll('[data-row-index]')] : [];
          if (work) {
            work.open = true;
            verify(
              lines.length === Math.sqrt(gaps.length) &&
                lines.every((line) => line.querySelector('math')),
              'derived row formula',
            );
            checkWidth();
          }
          const panel = document.querySelector('[data-evidence]');
          const first = $('basis'),
            second = $('versus');
          verify(!!panel.offsetWidth, 'evidence panel');
          const trialPanel = $('compare-task');
          verify(!!trialPanel === !teaching, 'question about a reported result');
          if (trialPanel) {
            const button = trialPanel.querySelector('button');
            const answer = trialPanel.querySelector('.trial-answer');
            trialPanel.open = true;
            answer.open = true;
            verify(
              trialPanel.querySelector('.trial-question').textContent === trial.ask &&
                answer.querySelector('annotation').textContent === trial.tex &&
                answer.querySelector('p').textContent === trial.why,
              'worked chart question',
            );
            checkWidth();
            button.click();
            verify(
              first.selectedIndex === trial.pair[0] &&
                second.selectedIndex === trial.pair[1] &&
                button.dataset.current === 'true',
              'load exercise rows',
            );
            const frame = panel.getBoundingClientRect();
            const input = first.getBoundingClientRect();
            verify(
              document.activeElement === first && input.top >= 0 && input.bottom <= innerHeight,
              'visible keyboard focus after choosing rows',
            );
            if (frame.height <= innerHeight - 24)
              verify(frame.top >= 0 && frame.bottom <= innerHeight, 'complete comparison fits');
            $('exchange').click();
            verify(button.dataset.current === 'false', 'swap exercise rows');
            $('restore').click();
            answer.open = false;
            trialPanel.open = false;
          }
          verify($('magnify').hidden !== canZoom, 'zoom availability');
          if (canZoom) {
            $('magnify').click();
            verify(panel.dataset.zoom === 'true', 'zoom');
            checkWidth();
          }
          for (const [a, b, value] of gaps) {
            first.selectedIndex = a;
            first.dispatchEvent(new Event('change'));
            second.selectedIndex = b;
            second.dispatchEvent(new Event('change'));
            verify(
              $('difference').textContent.includes(
                ' = ' +
                  value +
                  (percent ? (lang === 'zh' ? ' 个百分点' : ' percentage points') : ''),
              ),
              'delta ' + [a, b, value],
            );
            const href = new URL(document.querySelector('.language').href);
            if (work)
              verify(
                lines.every(
                  (row, index) =>
                    row.dataset.role ===
                      String(
                        index === a && index === b ? 2 : index === a ? 0 : index === b ? 1 : -1,
                      ) && row.hidden === (index !== a && index !== b),
                ),
                'row derivation highlight ' + [a, b],
              );
            verify(href.searchParams.get('rows') === a + 1 + '-' + (b + 1), 'carry rows');
            if (a !== b)
              verify(
                panel.querySelectorAll('[data-band][data-pick="other"]').length === 1,
                'row focus',
              );
          }
          if (work) {
            const toggle = work.querySelector('.row-toggle');
            if (!toggle.hidden) toggle.click();
            verify(
              lines.every((line) => !line.hidden),
              'all rows',
            );
            work.querySelector('details.row-python').open = true;
            verify(
              work.querySelector('pre code').textContent.includes('values ='),
              'row calculations',
            );
            checkWidth();
            work.open = false;
          }
          $('restore').click();
          verify(
            first.selectedIndex === defaultPair[0] &&
              second.selectedIndex === defaultPair[1] &&
              panel.dataset.zoom === 'false',
            'restore',
          );
          $('exchange').click();
          verify(
            first.selectedIndex === defaultPair[1] && second.selectedIndex === defaultPair[0],
            'swap',
          );
          $('restore').click();
          const input = [];
          const live = [];
          for (let j = 0; j < count; j++) {
            slider.value = j;
            slider.dispatchEvent(new Event('input', { bubbles: true }));
            const selected = document.querySelectorAll('[data-case]:not([hidden])');
            verify(
              selected.length === 1 && Number(selected[0].dataset.case) === j,
              'selected ' + j,
            );
            input.push([$('in').textContent, $('out').textContent]);
            const code = $('current-code').querySelector('code').textContent;
            const href = decodeURIComponent($('save-current').href.split(',').slice(1).join(','));
            verify(href.endsWith('\n' + code + '\n'), 'downloaded code ' + j);
            live.push(code);
            verify(
              !!selected[0]?.querySelector('svg') || !!document.querySelector('[data-studio] svg'),
              'drawing ' + j,
            );
            if (j === 0 || j === count - 1 || j === Math.floor(count / 2)) checkWidth();
          }
          verify(!!code.querySelector('pre').textContent.trim(), 'view program');
          verify($('curve').querySelector('img').naturalWidth > 0, 'chart');
          for (const tag of document.querySelectorAll('details')) tag.open = false;
          document.querySelectorAll('[data-go]')[0].click();
          return { input, issues, live };
        },
        {
          count: model.length,
          expected: question.direction,
          runs: question.values.map((v, j) => ({
            input: v.x,
            values: question.comparison.map((row) => row.cells[j].text),
            notes: question.comparison.map((_, k) =>
              comparisonFrame(reviewFor.get(id), demoFor.get(id), lang, v.url, k).note.trim(),
            ),
            equations: derivation(reviewFor.get(id), demoFor.get(id), lang, v.url).flatMap(
              (part) => part.equations,
            ),
          })),
          terms: equationKeys[id].map(([key, en, cn]) => [key, lang === 'zh' ? cn : en]),
          claim: claimFor(id, evidenceChecks[id], lang),
          gaps,
          trial: trial && { ask: trial.ask, pair: trial.pair, tex: trial.tex, why: trial.why },
          teaching: proof.kind === 'example',
          canZoom: rangeOf(proof).dots,
          defaultPair: proof.pair,
          percent: proof.unit === '%',
          lang,
        },
      );
      assert.deepEqual(
        results.issues,
        [],
        lang + '/' + id + ' ' + width + ' ' + results.issues.join(' '),
      );
      assert.deepEqual(results.input, model, id);
      const trace = reviewFor.get(id).model;
      if (trace) {
        for (let i = 0; i < model.length; i++)
          assert.equal(results.live[i], paperProgram(trace, recipes[id], i, lang), id + ' ' + i);
        counts.snapshots += model.length;
      } else {
        const demo = demoFor.get(id);
        const start = paperStart(demo);
        if (demo.kind === 'flash') start.focus = 0;
        const { points, metric } = makePlot(demo, start.mode, start.focus);
        const states = [];
        for (const [i, { n }] of points.entries()) {
          assert.equal(
            results.live[i],
            studioProgram(demo, { ...start, value: n }, lang).code,
            id + ' ' + i,
          );
          for (let mode = 0; mode < paperModeCount(demo.kind); mode++)
            for (let focus = 0; focus < paperFocusCount(demo.kind, n); focus++) {
              const state = { value: n, mode, focus };
              const snap = studioProgram(demo, state, lang);
              const out = metric.read(n, mode, focus);
              states.push({
                i,
                mode,
                focus,
                code: snap.code,
                out: metric.unit === 'probability' ? pct(out) : plotLabel(out),
              });
            }
        }
        const turns = page.locator('#studio-steps .numbers button');
        assert.equal(await turns.count(), 3, id);
        const frames = new Set();
        for (const k of [1, 2, 0]) {
          const turn = turns.nth(k);
          await turn.press(k === 2 ? 'Space' : 'Enter');
          assert.equal(await turn.getAttribute('aria-pressed'), 'true');
          const view = page.locator('#studio-steps');
          const measured = await view.evaluate((el) => ({
            plot: el.querySelector('svg').innerHTML,
            note: el.querySelector('p').textContent,
            pressed: el.querySelectorAll('button[aria-pressed=true]').length,
            wide: [el, ...el.querySelectorAll('button')].some(
              (n) => n.scrollWidth > n.clientWidth + 1,
            ),
          }));
          assert.equal(measured.pressed, 1, id);
          assert.ok(measured.note.trim(), id);
          assert.ok(!measured.wide, lang + ' ' + id + ' step ' + k);
          frames.add(measured.plot);
        }
        assert.equal(frames.size, 3, id + ' studio frames');
        const trouble = await page.evaluate(
          ({ states }) => {
            const $ = (id) => document.getElementById(id);
            const change = (id, v) => {
              const input = $(id);
              if (input && input.value !== String(v)) {
                input.value = v;
                input.dispatchEvent(
                  new Event(id === 'case' ? 'input' : 'change', { bubbles: true }),
                );
              }
            };
            const failures = [];
            for (const { i, mode, focus, code, out } of states) {
              change('case', i);
              const tab = document.querySelector('[data-mode="' + mode + '"]');
              if (tab?.getAttribute('aria-pressed') === 'false') tab.click();
              change('focus', focus);
              change('pixel-row', Math.floor(focus / 9));
              change('pixel-col', focus % 9);
              const sample = document.querySelector('[data-studio]');
              const live = $('current-code').querySelector('code').textContent;
              const file = decodeURIComponent($('save-current').href.split(',').slice(1).join(','));
              const fail =
                live !== code
                  ? 'program'
                  : !file.endsWith('\n' + code + '\n')
                    ? 'file'
                    : $('out').textContent !== out
                      ? 'output'
                      : sample.querySelector('.numbers li:last-child b').textContent !== out
                        ? 'number'
                        : sample.querySelector('.katex-error') ||
                            sample.querySelectorAll('.katex').length < 2
                          ? 'math'
                          : !sample.querySelector('svg')
                            ? 'drawing'
                            : '';
              if (fail) {
                const diff = live
                  .split('\n')
                  .map((text, i) => [text, code.split('\n')[i]])
                  .filter(([a, b]) => a !== b)
                  .slice(0, 2);
                failures.push({
                  i,
                  mode,
                  focus,
                  fail,
                  diff,
                  body: $('out').textContent,
                  wanted: out,
                });
                break;
              }
            }
            $('revert').click();
            return failures;
          },
          { states },
        );
        assert.deepEqual(trouble, [], id + ' ' + JSON.stringify(trouble));
        counts.snapshots += states.length;
      }
      counts.decisions += 2;
      counts.ui++;
      counts.pairedFigures += 6;
      if (
        screens &&
        ['attention-all-you-need', 'switch-transformers', 'flashattention'].includes(id)
      ) {
        await page.locator('[data-guess="' + question.direction + '"]').click();
        await page.locator('#try').evaluate((el) => el.scrollIntoView());
        await shot(lang + '-' + id);
        await page.locator('.dial').evaluate((el) => el.scrollIntoView());
        await shot(lang + '-lab-' + id);
        await page
          .locator('[data-evidence]')
          .evaluate((el) => el.scrollIntoView({ block: 'center' }));
        await shot(lang + '-evidence-' + id);
      }
    }
  }
  if (errors.length) throw Error(errors.slice(0, 4).join('; '));
  console.log('Offline checks passed', JSON.stringify(counts));
} finally {
  await browser?.close();
  rmSync(directory, { recursive: true, force: true });
}
