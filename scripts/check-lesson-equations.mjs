// Inspect after KaTeX and web fonts have loaded. Test both visible and folded
// examples with real layout metrics. The formulas are in HTML even without JS.
import { chromium } from '@playwright/test';
import { lessonOrder } from '../src/data/lessons.ts';
const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('Invalid preview port');
const base = 'http://127.0.0.1:' + port;
const ids = process.argv.length > 2 ? process.argv.slice(2) : lessonOrder.map((t) => t.lesson.id);
if (!ids.every((id) => lessonOrder.some((t) => t.lesson.id === id)))
  throw Error('Unknown lesson id');
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
let pages = 0,
  views = 0,
  inline = 0,
  display = 0,
  live = 0,
  scrolls = 0;
const errors = [],
  scrolling = new Set(),
  groups = new Map();
function flag(url, ...message) {
  errors.push([url, ...message]);
  if (errors.length < 26) console.log(url, ...message);
}
async function inspect(lang) {
  const page = await browser.newPage({
    reducedMotion: 'reduce',
    colorScheme: lang === 'en' ? 'light' : 'dark',
  });
  page.setDefaultTimeout(20000);
  page.on('pageerror', (error) => flag(page.url(), 'page', error.message.slice(0, 200)));
  page.on('console', (message) => {
    if (message.type() === 'error') flag(page.url(), 'console', message.text().slice(0, 120));
  });
  for (const id of ids) {
    const url = '/' + lang + '/learn/' + id + '/';
    try {
      const response = await page.goto(base + url, { waitUntil: 'load', timeout: 60000 });
      if (!response.ok()) {
        flag(url, response.status());
        continue;
      }
      await page.locator('astro-island[client=load][ssr]').first().waitFor({ state: 'detached' });
      // Astro removes [ssr] when scheduling hydration. Wait for the annotation
      // tools, fonts and code-split islands before mutating native <details>.
      await page.waitForFunction(() =>
        [...document.querySelectorAll('.lesson .katex-display:not(astro-island *)')].every((node) =>
          node.closest('.equation-paper'),
        ),
      );
      await page.waitForLoadState('networkidle');
      const count = await page.evaluate(async () => {
        const qa = (s) => [...document.querySelectorAll('.lesson ' + s)];
        for (const el of qa('details')) el.open = true;
        for (const button of qa('.equation-toggle')) button.click();
        await document.fonts.ready;
        const d = qa('.equation-paper');
        return {
          error: document.querySelectorAll('.katex-error,astro-error-overlay,vite-error-overlay')
            .length,
          math: qa('.katex').length,
          normal: qa('.katex').filter((el) => !el.closest('astro-island')).length,
          displays: qa('.katex-display').filter((el) => !el.closest('astro-island')).length,
          sources: d.length,
          missing: d.some(
            (el) =>
              !el.querySelector('annotation')?.textContent ||
              el.querySelector('annotation').textContent !==
                el.querySelector('.equation-source code')?.textContent,
          ),
          bad: qa('.katex').filter(
            (el) =>
              !el.querySelector('.katex-mathml math annotation') ||
              !el.querySelector('.katex-html[aria-hidden=true]'),
          ).length,
          tex: d.map((el) => el.querySelector('annotation')?.textContent),
        };
      });
      pages++;
      if (count.error || count.bad || count.displays !== count.sources || count.missing)
        flag(url, 'math structure', JSON.stringify(count).slice(0, 150));
      if (groups.has(id) && groups.get(id) !== count.displays)
        flag(url, 'unequal display counts', count.displays, groups.get(id));
      groups.set(id, count.displays);
      inline += count.normal - count.displays;
      display += count.displays;
      live += count.math - count.normal;
      for (const width of [320, 390, 740, 1024, 1490]) {
        await page.setViewportSize({ width, height: 932 });
        const report = await page.evaluate(async () => {
          await new Promise((done) =>
            requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(done))),
          );
          const failures = [],
            scroll = [],
            qa = (s) => [...document.querySelectorAll(s)];
          if (document.documentElement.scrollWidth > innerWidth)
            failures.push(['page overflow', document.documentElement.scrollWidth]);
          for (const el of qa(
            '.lesson .katex .katex-html, .lesson .katex .base, .lesson .katex .mord',
          )) {
            if (!el.getClientRects().length) continue;
            const display = getComputedStyle(el).display;
            // KaTeX deliberately uses an inline-flex vbox to overlay the diagonal in ≠.
            if (display === 'inline-flex' && el.matches('.vbox,.hbox,.thinbox')) continue;
            if (display.includes('flex') || display.includes('grid'))
              failures.push([
                'math style collision',
                display,
                el.closest('.katex').querySelector('annotation')?.textContent.slice(0, 65),
              ]);
          }
          for (const range of qa('.lesson .knob input[type=range]')) {
            const bounds = range.getBoundingClientRect(),
              scope = range.closest('fieldset,label');
            if (!scope || !bounds.width) continue;
            const parent = scope.getBoundingClientRect();
            if (bounds.right > parent.right + 2 || bounds.left < parent.left - 2)
              failures.push(['slider escaped label', scope.innerText.slice(0, 40)]);
          }
          for (const svg of qa('.lesson .katex .sqrt svg')) {
            const bounds = svg.getBoundingClientRect();
            if (svg.getClientRects().length && (bounds.width < 4 || bounds.height < 4))
              failures.push([
                'collapsed radical',
                svg.closest('.katex')?.querySelector('annotation')?.textContent,
              ]);
          }
          for (const d of qa('.lesson .katex-display')) {
            const delta = d.scrollWidth - d.clientWidth;
            if (delta > 2) {
              const src = d.querySelector('annotation').textContent;
              if (d.tabIndex !== 0 || getComputedStyle(d).overflowX !== 'auto')
                failures.push(['cannot scroll', src.slice(0, 45)]);
              scroll.push([src.slice(0, 38), delta]);
            }
          }
          for (const el of qa(
            '.lesson :is(li,h2,h3,p:not(.knob-note),.equation-source,.equation-source code,.lesson-board,button,.live-tex,.knob)',
          )) {
            if (
              el.clientWidth > 1 &&
              el.scrollWidth > el.clientWidth + 3 &&
              !['auto', 'scroll'].includes(getComputedStyle(el).overflowX)
            )
              failures.push([
                el.className || el.tagName,
                el.scrollWidth - el.clientWidth,
                el.innerText.slice(0, 45),
              ]);
          }
          for (const el of qa('.lesson .katex-html')) {
            const math = el.closest('.katex');
            if (math.closest('.katex-display,.live-tex')) continue;
            if (el.getBoundingClientRect().width > innerWidth - 20)
              failures.push(['inline', math.querySelector('annotation').textContent]);
          }
          return { failures: failures.slice(0, 4), scroll };
        });
        views++;
        if (report.failures.length) flag(url, width, JSON.stringify(report.failures));
        scrolls += report.scroll.length;
        for (const [text] of report.scroll) scrolling.add(id + ' ' + text);
      }
    } catch (e) {
      flag(url, e.message.slice(0, 160));
    }
  }
  await page.close();
}
try {
  await Promise.all(['en', 'zh'].map(inspect));
} finally {
  await browser.close();
}
console.log('Scrollable displays', JSON.stringify([...scrolling].slice(0, 30)));
console.log({ pages, views, inline, display, live, scrolls, errors: errors.length });
if (errors.length || pages !== ids.length * 2) process.exitCode = 1;
