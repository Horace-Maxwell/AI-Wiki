/** Real post-hydration checks. Compatible with the preview or a static build. */
import { chromium } from '@playwright/test';
import { readdirSync } from 'node:fs';
import { register } from 'tsx/esm/api';
register();
const { paperExperiments } = await import('../src/data/paper-experiments.ts');
const papers = Object.fromEntries(
  paperExperiments.map((e) => ['paper:' + e.paper, ['initial', 'last', 'first']]),
);

const projects = Object.fromEntries(
  readdirSync('src/data/projects')
    .filter((x) => x.endsWith('.json'))
    .map((file) => ['project:' + file.slice(0, -5), ['default', 'changed']]),
);
const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('Invalid preview port');
const base = 'http://127.0.0.1:' + port;
const { demos } = await import('../src/data/demos.ts');
const { labs } = await import('../src/data/labs.ts');
const exercises = Object.fromEntries(
  labs.map((x) => ['lab:' + x.id, ['initial', 'max', 'min', 'end']]),
);
const entries = {
  ...exercises,
  gallery: demos.flatMap((d) => [
    d.id + '@0',
    d.id + '@' + Math.floor(d.end / 2),
    d.id + '@' + d.end,
  ]),
  ...projects,
  ...papers,
  generate: ['reverse', 'fresh', 'guided', 'forward', 'gan', 'vae', 'compare', 'interpolate'],
  search: ['bfs', 'dfs', 'ucs', 'greedy', 'astar', 'trial1', 'trial20'],
  retrieval: ['words', 'meaning', 'both'],
  classic: ['line', 'near', 'tree', 'margin', 'rbf', 'means', 'pca'],
  rewards: ['plan', 'q', 'sarsa', 'arms'],
  chance: ['test', 'negative', 'network', 'weather', 'missing', 'initial'],
  optimizers: ['sgd', 'momentum', 'nesterov', 'adagrad', 'rmsprop', 'adam'],
  memory: [
    'rnn-new',
    'gru-reset',
    'gru-keep',
    'gru-new',
    'lstm-write',
    'lstm-keep',
    'lstm-new',
    'lstm-show',
  ],
  convolution: ['maps1', 'pool1', 'maps2', 'pool2', 'score'],
  backpropagation: [
    'layer-h',
    'layer-g',
    'output',
    'loss',
    'dp',
    'dg',
    'dh',
    'w-0-1-0',
    'b-2-0',
    'w-1-0-2',
    'b-0-2',
  ],
  transformer: ['head', 'shift'],
  'kv-cache': ['heads', 'reuse', 'pages', 'compress', 'rounding', 'long'],
  'train-gpt': ['data', 'tokens', 'attention', 'loss', 'backprop', 'train', 'generate'],
};
const requested = process.argv
  .slice(2)
  .flatMap((k) =>
    k === 'labs'
      ? Object.keys(exercises)
      : k === 'projects'
        ? Object.keys(projects)
        : k === 'papers'
          ? Object.keys(papers)
          : k === 'explainers'
            ? Object.keys(entries).filter((k) => !k.includes(':') && k !== 'gallery')
            : [k],
  );
for (const name of requested) if (!Object.hasOwn(entries, name)) throw Error(name);
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const errors = [],
  scrolls = new Set(),
  seen = new Map();
let inspected = 0,
  layouts = 0,
  equations = 0;
function note(...issue) {
  errors.push(issue);
  if (errors.length <= 35) console.log(...issue);
}
async function visit(lang) {
  const page = await browser.newPage({
    reducedMotion: 'reduce',
    colorScheme: lang === 'zh' ? 'dark' : 'light',
  });
  page.setDefaultTimeout(20000);
  page.on('pageerror', (e) => note(page.url(), e.message.slice(0, 220)));
  page.on('console', (m) => {
    if (m.type() === 'error')
      note(page.url(), m.text().slice(0, 160), m.text().length > 160 ? m.text().slice(-850) : '');
  });
  for (const entry of requested.length ? requested : Object.keys(entries)) {
    const name = entry.replace(/^(project|paper|lab):/, '');
    const isLab = Object.hasOwn(exercises, entry);
    const isPaper = Object.hasOwn(papers, entry);
    const isProject = Object.hasOwn(projects, entry);
    const route =
      name === 'gallery'
        ? '/' + lang + '/explainers/'
        : '/' +
          lang +
          (isProject ? '/projects/' : isPaper ? '/papers/' : isLab ? '/labs/' : '/explainers/') +
          name +
          '/';
    const response = await page.goto(base + route);
    if (!response?.ok()) throw Error(route + ' HTTP ' + response?.status());
    await page.locator('astro-island[client=load][ssr]').first().waitFor({ state: 'detached' });
    // Astro removes its SSR attribute before React's effects have necessarily committed.
    // Opening native details in that gap can itself change the markup to be hydrated.
    if (isLab) await page.locator('.xl-lab[data-ready=true]').waitFor();
    if (name === 'generate') await page.locator('.gn-lab[data-ready=true]').waitFor();
    if (isProject) await page.locator('.pt-demo[data-ready=true]').waitFor();
    if (isPaper) await page.locator('.read-demo[data-ready=true]').waitFor();
    for (const id of entries[entry]) {
      const tab = id === 'rounding' ? 'compress' : id;
      const step = page.locator('[data-step="' + tab + '"]');
      if (isLab) {
        const adjust = page.locator('.xl-settings input[type=range]');
        const trace = page.locator('.xl-explore input');
        if (id === 'max' || id === 'min')
          for (const el of await adjust.all()) await el.press(id === 'min' ? 'Home' : 'End');
        if (id === 'end' && (await trace.isEnabled())) await trace.press('End');
        if (id === 'min' && (await trace.isEnabled())) await trace.press('Home');
      } else if (name === 'gallery') {
        const [demo, at] = id.split('@');
        const panel = page.locator('.demo-panel[data-ready=true]');
        await panel.waitFor();
        if ((await panel.getAttribute('data-demo')) !== demo) {
          const menu = page.locator('.demo-menu');
          if (await menu.isVisible()) await menu.click();
          await page.locator('[data-select="' + demo + '"]').click();
        }
        const knob = panel.locator('.demo-controls input');
        await knob.fill(at);
        await page
          .locator('.demo-panel[data-demo="' + demo + '"] .demo-equations')
          .waitFor({ state: 'attached' });
      } else if (isPaper) {
        if (id !== 'initial') {
          const demo = page.locator('.read-demo');
          const key = id === 'first' ? 'Home' : 'End';
          await demo.locator('.read-knob input').press(key);
          for (const extra of await demo.locator('.read-axes input').all()) await extra.press(key);
          const switches = await demo.locator('.studio-switch,.read-graph,.read-attention').all();
          for (const s of switches) {
            const buttons = s.locator('button');
            await (id === 'first' ? buttons.first() : buttons.last()).click();
          }
        }
      } else if (isProject) {
        if (id === 'changed') {
          const demo = page.locator('.pt-demo');
          const edit = demo.locator('.pt-entry input,.pt-entry textarea');
          const options = demo.locator('.pt-options button');
          const slider = demo.locator('input[type=range]');
          if (name === 'model-service') await edit.fill('{"soft":5,"smell":4.99}');
          else if (name === 'text-classification') await edit.fill('\\pi_1 % $x^2$ \\frac{}{&}');
          else if (name === 'retrieval') await edit.fill('no-match \\theta %');
          else if (name === 'generative') await slider.last().press('Home');
          else if (name === 'reproduction') await slider.last().press('Home');
          else if (name === 'small-language-model')
            await demo.locator('.pt-options').first().locator('button').last().click();
          else if (name === 'image-classification') await slider.first().press('End');
          else if (name === 'tabular' || name === 'reinforcement-learning')
            await slider.first().press('Home');
          else if (name === 'causal') await slider.last().press('End');
          else if (name === 'recommendation') await options.last().click();
          else if (name === 'time-series') await options.first().click();
        }
      } else if (name === 'generate') {
        const choose = async (i) => page.locator('.gn-toolbar .ex-steps button').nth(i).click();
        if (id === 'fresh') await page.locator('.gn-config input[type=checkbox]').check();
        if (id === 'guided')
          await page.locator('.gn-config .knob-choice').first().locator('button').last().click();
        if (id === 'forward') await page.locator('.gn-mode .knob-choice button').first().click();
        if (id === 'gan') await choose(1);
        if (['vae', 'compare', 'interpolate'].includes(id)) {
          await choose(2);
          if (id !== 'vae') await page.locator('.ex-vae input[type=checkbox]').check();
          if (id === 'interpolate') await page.locator('.gn-panels button').nth(3).click();
        }
      } else if (name === 'search') {
        if (id.startsWith('trial')) await page.locator('.pf-trial input').fill(id.slice(5));
        else {
          await page.locator('.pf-bar .ex-steps button').nth(entries.search.indexOf(id)).click();
          await page.locator('.pf-transport input').fill('10');
        }
      } else if (name === 'retrieval') {
        await page.locator('.rt-mode .ex-steps button').nth(entries.retrieval.indexOf(id)).click();
        if (id === 'words') await page.locator('.rt-words button').last().click();
        if (id === 'meaning') await page.locator('.rt-vector button').first().press('End');
      } else if (name === 'classic') {
        const k = entries.classic.indexOf(id);
        if (k < 4) await page.locator('.ml-methods button').nth(k).click();
        else if (id === 'rbf')
          await page.locator('.ml-solve .knob-choice').first().locator('button').last().click();
        else if (id === 'means') {
          await page.locator('.ml-point-choice select').selectOption('2');
          await page.locator('.ml-advance button').first().click();
        } else {
          await page
            .locator('.ml-lab .ex-bare .knob-choice')
            .first()
            .locator('button')
            .last()
            .click();
          await page.locator('.ml-lab .ex-bare input[type=range]').fill('55');
        }
      } else if (name === 'rewards') {
        if (id === 'arms')
          await page.locator('.rl-lab .ex-bare .tx-examples button').nth(1).click();
        else if (id !== 'plan') {
          await page
            .locator('.rl-toolbar .ex-steps button')
            .nth(id === 'q' ? 1 : 2)
            .click();
          await page.locator('.rl-opts .tx-examples button').first().click();
        }
      } else if (name === 'chance') {
        if (id === 'negative') await page.locator('.pr-check .knob-choice button').last().click();
        else if (id === 'network' || id === 'weather')
          await page
            .locator('.pr-lab .ex-steps button')
            .nth(id === 'network' ? 1 : 2)
            .click();
        else if (id === 'missing' || id === 'initial')
          await page
            .locator('.pr-sequences button')
            .nth(id === 'missing' ? 4 : 0)
            .click();
      } else if (name === 'optimizers') {
        const i = entries.optimizers.indexOf(id);
        await page.locator('.op-math .knob-choice button').nth(i).click();
        if (i % 2)
          await page
            .locator('.op-settings .knob-choice')
            .last()
            .locator('button')
            .nth(i % 3)
            .click();
        if (i > 3)
          await page
            .locator('.op-reg .knob-choice button')
            .nth(i - 3)
            .click();
      } else if (name === 'memory') {
        const [net, part] = id.split('-');
        await page.locator('.ex-nets button').nth(['rnn', 'gru', 'lstm'].indexOf(net)).click();
        await page.locator('[data-gate="' + part + '"]').click();
        if (!(await page.locator('.rec-sens-grid').count()))
          await page.locator('.rec-trace header button').click();
        if (id === 'lstm-show') {
          await page.locator('.ex-pick .knob-choice button').last().click();
          await page.locator('.ex-learn .knob-choice button').last().click();
        }
      } else if (name === 'convolution') {
        await page.locator('.cv-layers button').nth(entries.convolution.indexOf(id)).click();
        if (id === 'score') {
          for (const group of await page.locator('.ex-slide .knob-choice').all())
            await group.locator('button').last().click();
          await page.locator('.cv-scan input').press('End');
        }
      } else if (name === 'backpropagation') {
        const index = entries[name].indexOf(id);
        if (index < 7) await page.locator('.lab-phases button').nth(index).click();
        else {
          await page.locator('#ex-part').selectOption(id);
          await page.locator('.bp-sweep').evaluate((el) => (el.open = true));
          await page.locator('.bp-h-list button').last().click();
          await page
            .locator('.bp-compare > div')
            .first()
            .locator('.knob-choice button')
            .first()
            .click();
        }
      } else if (name === 'transformer') {
        await page.locator('.head-probe').waitFor();
        if (id === 'shift') {
          await page.locator('.probe-tools select').selectOption({ value: '23' });
          await page.locator('.probe-edit input').press('End');
          await page.locator('button.probe-col').first().click();
        }
      } else {
        await step.click();
        await page.locator('[data-step="' + tab + '"][aria-pressed=true]').waitFor();
      }
      if (id === 'rounding')
        await page.locator('.kv-lab .studio-tools .studio-switch button').last().click();
      if (id === 'reuse') await page.locator('.cache-drill').waitFor();
      if (id === 'train' && name === 'train-gpt') await page.locator('[data-single]').click();
      await page.evaluate(() => {
        for (const d of document.querySelectorAll('details:has(.worked-math)')) d.open = true;
      });
      await page.locator('.worked-math:visible').first().waitFor();
      await page.evaluate(() =>
        document
          .querySelectorAll('.worked-math .worked-head button[aria-expanded=false]')
          .forEach((b) => b.click()),
      );
      await page.waitForFunction(() =>
        [...document.querySelectorAll('.worked-math')].every((n) =>
          n.querySelector('.worked-source code'),
        ),
      );
      await page.evaluate(() => document.fonts.ready);
      const result = await page.evaluate(() => {
        const bad = [],
          tex = [];
        for (const line of document.querySelectorAll('.worked-math')) {
          const source = line.querySelector('.worked-source code').textContent;
          const expected = [...line.querySelectorAll('.katex annotation')]
            .map((x) => '\\[' + x.textContent + '\\]')
            .join('\n');
          const id = line.querySelector('.worked-head button').getAttribute('aria-controls');
          if (
            expected !== source ||
            !expected ||
            !line.contains(document.getElementById(id)) ||
            /(?:NaN|Infinity|undefined)/.test(source)
          )
            bad.push(source.slice(0, 90));
          tex.push(source);
        }
        if (document.querySelector('astro-error-overlay,.katex-error')) bad.push('render error');
        return { bad, tex };
      });
      inspected++;
      const key = entry + ' ' + id;
      if (!result.tex.length || result.bad.length) note(lang, key, result.bad);
      // Compare authored rules. A localized example can change the values.
      const rules = result.tex.map((s) => s.split('\n')[0]);
      if (seen.has(key) && JSON.stringify(seen.get(key)) !== JSON.stringify(rules))
        note(lang, key, 'rules differ', rules.slice(0, 2));
      seen.set(key, rules);
      equations += result.tex.length;
      for (const width of [320, 390, 740, 1024, 1490]) {
        await page.setViewportSize({ width, height: 935 });
        const state = await page.evaluate(async () => {
          await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
          const bad = [],
            scroll = [];
          if (document.documentElement.scrollWidth > innerWidth) bad.push('page overflow');
          for (const el of document.querySelectorAll(
            '.xl-note .live-tex,.xl-tex,.xl-work,.xl-explore,.xl-substitution,.demo-formula,.demo-frames,.demo-stage .live-tex,.demo-stage,.demo-top,.demo-read,.read-choose,.read-tiles,.read-graph,.read-attention button,.read-flow > div,.read-computation,.read-knob,.read-fork,.read-solve,.pt-calc,.pt-ticket,.pt-formula,.pt-calc>div,.pt-bar-control,.pt-demo .pt-screen,.ml-point-choice,.ml-point-choice select,.ml-lab .ex-votes .live-tex,.rl-lab .rl-pair .live-tex,.pf-calc,.rt-combo .live-tex,.rt-factor .live-tex,.rt-words button,.gn-pixel,.gn-tiles figure,.gn-pixel-math,.gn-mean,.gn-equation,.worked-math,.worked-lines,.worked-head,.worked-math button,.worked-source code,.worked-lines .live-tex,.bp-h-list,.bp-h-list button,.probe-layout,.probe-edit input,.probe-read,.probe-col,.gpt-summands button,.train-chain,.train-chain button,.gradient-context,.rec-parts,.rec-parts td .live-tex,.rec-derive,.rec-rule,.rec-rule .live-tex,.cv-formula .live-tex,.cv-scan .live-tex',
          )) {
            if (!el.getClientRects().length) continue;
            const over = el.scrollWidth - el.clientWidth;
            if (over <= 3 || el.clientWidth <= 2) continue;
            const tex = el.querySelector('annotation')?.textContent;
            if (el.matches('.live-tex') && getComputedStyle(el).overflowX === 'auto') {
              scroll.push(tex);
              continue;
            }
            bad.push([el.className || el.tagName, over, (tex || el.innerText).slice(0, 35)]);
          }
          for (const el of document.querySelectorAll(
            '.worked-math :is(.katex-html,.base,.mord,.sqrt svg)',
          )) {
            if (!el.getClientRects().length) continue;
            const d = getComputedStyle(el).display;
            if ((d.includes('flex') && !el.matches('.vbox,.hbox,.thinbox')) || d.includes('grid'))
              bad.push('flex collision');
            if (el.tagName.toLowerCase() === 'svg' && el.getBoundingClientRect().height < 4)
              bad.push('radical height');
          }
          return { bad: bad.slice(0, 3), scroll };
        });
        layouts++;
        if (state.bad.length) note(lang, key, width, JSON.stringify(state.bad));
        for (const line of state.scroll) scrolls.add(key + ' ' + line?.slice(0, 83));
      }
    }
  }
  await page.close();
}
try {
  await Promise.all(['en', 'zh'].map(visit));
} finally {
  await browser.close();
}
console.log({
  inspected,
  layouts,
  equations,
  scrolls: [...scrolls].slice(0, 10),
  errors: errors.length,
});
if (errors.length) process.exitCode = 1;
