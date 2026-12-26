import { readFileSync } from 'node:fs';
import { lessonOrder } from '../src/data/lessons.ts';
import { chromium } from '@playwright/test';
const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535)
  throw Error('AI_WIKI_READER_PORT must be 1024–65535');
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const page = await browser.newPage();
page.setDefaultTimeout(18000);
try {
  const failures = [];
  page.on('pageerror', (e) => {
    failures.push([page.url(), e.message]);
    console.log('Error', page.url(), e.message.slice(0, 170));
  });
  page.on('console', (m) => {
    if (['warning', 'error'].includes(m.type())) {
      failures.push([page.url(), m.text()]);
      console.log(m.type(), page.url(), m.text().slice(0, 200));
    }
  });
  let count = 0;
  for (const [
    index,
    {
      lesson: { id },
    },
  ] of lessonOrder.entries()) {
    for (const lang of ['en', 'zh']) {
      const url = '/' + lang + '/learn/' + id + '/';
      try {
        const w = lang === 'en' ? 320 : 390;
        await page.setViewportSize({ width: w, height: 876 });
        await page.emulateMedia({
          colorScheme: lang === 'en' ? 'light' : 'dark',
          reducedMotion: 'reduce',
        });
        const res = await page.goto('http://127.0.0.1:' + port + url, {
          waitUntil: 'domcontentloaded',
          timeout: 35000,
        });
        await page.locator('astro-island[ssr]').first().waitFor({ state: 'detached' });
        const body = readFileSync('src/content/lessons/' + lang + '/' + id + '.mdx', 'utf8');
        const numWidgets = (body.match(/^<(?!PythonCell|Quiz)[A-Z]\w* client:/gm) ?? []).length;
        const numCode = (body.match(/^<PythonCell /gm) ?? []).length;
        const result = await page.evaluate(
          async ({ numWidgets, numCode }) => {
            await document.fonts.ready;
            const qa = (s) => [...document.querySelectorAll(s)],
              err = [];
            const rect = (el) => el.getBoundingClientRect();
            const one = (s, expected) => {
              if (qa(s).length !== expected) err.push([s, qa(s).length, 'want', expected]);
            };
            one('.lesson-frame', numWidgets);
            one('.lesson .pycell', numCode);
            one('.quiz', location.pathname.includes('/limits/') ? 7 : 2);
            one('.lesson .try-explained', 1);
            one('.lesson .activity-setup', 1);
            one('.lesson .reader-nav a', numCode ? 5 : 4);
            one('.course-rail [aria-current]', 1);
            if (document.documentElement.scrollWidth > innerWidth)
              err.push(['overflow', document.documentElement.scrollWidth]);
            for (const el of qa('.reader-nav a'))
              if (!document.querySelector(el.hash)) err.push(['anchor', el.hash]);
            for (const el of qa(
              '.lesson :is(h1,h2,.reader-nav,button,li,summary,.knob,.lesson-board,.py-source,.pycell-bar,.quiz)',
            )) {
              if (rect(el).width > 2 && el.scrollWidth - el.clientWidth > 2)
                err.push([el.className || el.tagName, 'wide', el.scrollWidth - el.clientWidth]);
            }
            for (const t of qa('.py-pane textarea')) {
              const s = t.previousElementSibling.firstElementChild.textContent;
              if (t.value !== s) err.push(['code', s.slice(0, 16), t.value.slice(0, 16)]);
            }
            if (
              qa('.lesson-frame .knob svg[role=img]').some((el) => !el.getAttribute('aria-label'))
            )
              err.push(['svg-label']);
            const nav = document.querySelector('.reader-nav');
            const cover = nav.getBoundingClientRect().right;
            if (cover > innerWidth) err.push('nav');
            return [...new Set(err.map((e) => JSON.stringify(e)))].slice(0, 6);
          },
          { numWidgets, numCode },
        );
        if (!res.ok() || result.length) {
          failures.push([url, result]);
          console.log('ISSUE', url, ...result);
        }
        count++;
      } catch (e) {
        console.log('ERR', url, e.message.slice(0, 150));
        failures.push(url);
      }
    }
    if (index % 9 === 8) console.log('checked', count, failures.length);
  }
  console.log('SUMMARY', count, failures.length);
  if (failures.length) process.exitCode = 1;
} finally {
  await browser.close();
}
