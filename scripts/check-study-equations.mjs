/** In-browser numeric substitutions, TeX source and layout checks for the small
 * experiments on the home page and the four stages of every study diagram. */
import { chromium } from '@playwright/test';
import { stages } from '../src/data/study.ts';
import { miniQuestions, questionById } from '../src/data/experiments.ts';
import { studyEquations, exampleEquation } from '../src/lib/study-equations.ts';
const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('Invalid preview port');
const base = 'http://127.0.0.1:' + port;
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const failures = [],
  layouts = [320, 390, 768, 1024, 1440],
  scrolls = new Set();
let checked = 0,
  substitutions = 0;
function warn(...args) {
  if (failures.length < 10) console.log(...args);
  failures.push(args);
}
async function run(lang) {
  const page = await browser.newPage({
    reducedMotion: 'reduce',
    colorScheme: lang === 'zh' ? 'dark' : 'light',
  });
  page.on('pageerror', (e) => warn(page.url(), e.message.slice(0, 140)));
  page.on('console', (m) => {
    if (m.type() === 'error') warn(page.url(), m.text().slice(0, 140));
  });
  async function check(id, expected, opener = '') {
    const scope = page.locator(opener || 'body');
    await scope.locator('.worked-head button').first().waitFor();
    await scope.locator('.worked-head button[aria-expanded="false"]').evaluateAll((nodes) =>
      nodes.forEach((e) => {
        if (e instanceof HTMLButtonElement) e.click();
        else throw Error('Missing TeX button');
      }),
    );
    await scope.locator('.worked-source code').first().waitFor();
    const actual = await scope.evaluate((el) =>
      [...el.querySelectorAll('.worked-math')].map((node) => {
        const tex = [...node.querySelectorAll('annotation')].map((e) => e.textContent);
        const source = node.querySelector('.worked-source code')?.textContent;
        const control = node.querySelector('.worked-head button').getAttribute('aria-controls');
        if (
          !node.contains(document.getElementById(control)) ||
          tex.length !== 2 ||
          source !== tex.map((t) => '\\[' + t + '\\]').join('\n')
        )
          return null;
        return tex;
      }),
    );
    if (
      !actual.length ||
      actual.some((item) => !item) ||
      (expected && JSON.stringify(actual) !== JSON.stringify([[expected.rule, expected.value]]))
    )
      warn(lang, id, actual, expected);
    substitutions += actual.length;
    for (const width of opener ? [320, 1024] : layouts) {
      await page.setViewportSize({ width, height: 920 });
      const result = await scope.evaluate(async (el) => {
        await document.fonts.ready;
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        const bad = [],
          wide = [];
        if (document.documentElement.scrollWidth > innerWidth) bad.push('page overflow');
        for (const e of el.querySelectorAll(
          '.worked-math,.worked-head,.worked-head button,.worked-lines,.worked-source,.worked-source code,.live-tex,.stand-days,.stand-results dl,.stand-sketch,.stand-help',
        )) {
          if (e.clientWidth && e.scrollWidth > e.clientWidth + 3) {
            if (e.matches('.live-tex') && getComputedStyle(e).overflowX === 'auto')
              wide.push(e.querySelector('annotation')?.textContent);
            else bad.push([e.className || e.tagName, e.scrollWidth - e.clientWidth]);
          }
        }
        for (const e of el.querySelectorAll('.katex-html,.katex .base,.katex .mord')) {
          if (!e.getClientRects().length) continue;
          if (/flex|grid/.test(getComputedStyle(e).display)) {
            bad.push('style collision');
            break;
          }
        }
        if (document.querySelector('.katex-error,astro-error-overlay,vite-error-overlay'))
          bad.push('render failure');
        return { bad, wide };
      });
      if (result.bad.length) warn(lang, id, width, result.bad.slice(0, 4));
      for (const tex of result.wide) scrolls.add(id + ' ' + tex);
      checked++;
    }
  }
  await page.goto(base + '/' + lang + '/#explore');
  await page.locator('astro-island[ssr]:has(.stand-help)').first().waitFor({ state: 'detached' });
  await page.locator('.stand-help summary').click();
  for (const n of [0, 2, 4]) {
    await page.locator('.stand-days input').nth(n).check();
    await page
      .locator('.stand-sliders input')
      .first()
      .fill(String([0, 0, 2.6, 0, 3.6][n]));
    await check('stand-' + n);
  }
  for (const q of miniQuestions) {
    await page.evaluate((id) => {
      history.replaceState({}, '', location.pathname + '?try=' + id + '#explore');
      window.dispatchEvent(new PopStateEvent('popstate'));
    }, q.id);
    await page
      .locator('.question-demo h3')
      .filter({ hasText: q.title[lang] })
      .waitFor({ state: 'attached' });
    const knob = page.locator('#example-knob');
    await knob.waitFor();
    await knob.fill(String(q.initial));
    await check(q.id, exampleEquation(q.id, q.initial));
    if (['network', 'memory', 'attention', 'base'].includes(q.id)) {
      await page.locator('.question-knob button').last().click();
      await page.locator('#expanded-knob').press('Home');
      await check(q.id, exampleEquation(q.id, q.min), 'dialog.question-full[open]');
      await page.keyboard.press('Escape');
    }
  }
  for (const s of stages) {
    const q = questionById.get(s.experiments[0]);
    await page.goto(base + '/' + lang + '/study/' + s.id + '/');
    await page.locator('astro-island[ssr]:has(.study-lab)').first().waitFor({ state: 'detached' });
    for (let i = 0; i < 4; i++) {
      const n = [q.initial, q.min, q.max, q.id === 'network' ? -0.1 : q.initial][i];
      await page.locator('#example-knob').fill(String(n));
      await page.locator('.trace-steps button').nth(i).click();
      await check(s.id + i, studyEquations(q.id, n)[i]);
    }
    await page
      .getByRole('button', { name: lang === 'zh' ? '放大图解' : 'Enlarge diagram' })
      .click();
    await page.locator('#expanded-knob').press('End');
    await check(s.id + ' full', studyEquations(q.id, q.max)[3], 'dialog.trace-full[open]');
  }
  await page.close();
}
try {
  await Promise.all(['en', 'zh'].map(run));
} finally {
  await browser.close();
}
console.log({
  checked,
  substitutions,
  scrolls: [...scrolls].slice(0, 10),
  failures: failures.length,
});
if (failures.length) process.exitCode = 1;
