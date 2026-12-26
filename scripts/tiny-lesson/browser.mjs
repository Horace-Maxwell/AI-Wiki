import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const folder = '.cache/static-deliveries/tiny-gpt';
const browser = await chromium.launch({ channel: 'chrome', headless: true });
try {
  for (const w of [1440, 390, 320, 768, 1024, 1280]) {
    const page = await browser.newPage({
      viewport: { width: w, height: w < 500 ? 930 : 1024 },
      reducedMotion: w === 1440 ? 'no-preference' : 'reduce',
      acceptDownloads: true,
    });
    page.setDefaultTimeout(5400);
    const err = [];
    page.on('pageerror', (e) => {
      console.error(e);
      err.push(e.message);
    });
    page.on('console', (m) => {
      if (m.type() === 'error') err.push(m.text().slice(0, 120));
    });
    page.on('request', (r) => {
      if (r.url().startsWith('http')) err.push('Network request');
    });
    await page.goto(pathToFileURL(resolve(folder, 'Tiny-GPT.html')).href);
    await page.waitForFunction(() => document.querySelector('#en .step').textContent === '0');
    const s = (t) => page.locator('.locale:visible ' + t);
    const press = (t) => s(t).first().click();
    const snap = async (label) => {
      await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: folder + '/offline-' + w + '-' + label + '.png' });
    };
    for (const lang of ['en', 'zh']) {
      if (lang === 'zh') await press('.language');
      assert.equal(await s('input').inputValue(), '0');
      assert.equal(await s('.chapter .katex').count(), 54);
      assert.equal(await s('.chapter .katex-display').count(), 9);
      assert.equal(await s('.chapter .python').count(), 9);
      await page.evaluate(() => window.scrollTo(0, 0));
      if (w === 1440 || w === 390 || w === 320 || w === 1024) await snap(lang);
      assert.equal(await s('.train').textContent(), '2.401');
      await press('.one');
      assert.equal(await s('.train').textContent(), '1.922');
      await press('.best');
      assert.equal(await s('input').inputValue(), '20');
      assert.equal(await s('.val').textContent(), '0.748');
      await s('input').press('End');
      assert.equal(await s('.val').textContent(), '0.963');
      assert.equal(await s('.choice0').textContent(), 'away');
      assert.equal(await s('.choice1').textContent(), 'back');
      if (w === 1440) await page.waitForTimeout(340);
      if (w === 1440 || w === 390) await snap(lang + '-trained');
      await press('[data-mode="1"]');
      assert((await s('.numbers').textContent()).includes('95.24%'));
      await press('[data-option="2"]');
      assert((await s('.numbers').textContent()).includes('35.77%'));
      await press('[data-option="1"]');
      await press('[data-mode="2"]');
      assert((await s('.numbers').textContent()).includes('0.00062215'));
      if (w === 1440 || w === 390) {
        await s('.look').evaluate((el) => el.scrollIntoView());
        await snap(lang + '-gradient');
      }
      await press('[data-mode="3"]');
      assert((await s('.numbers').textContent()).includes('0.381434'));
      await press('[data-case="1"]');
      assert((await s('.detail').textContent()).includes('1.73%'));
      await press('[data-case="6"]');
      assert((await s('.detail').textContent()).includes('1.80%'));
      if (w === 1440 || w === 390) {
        await s('.mistakes').evaluate((el) => el.scrollIntoView());
        await snap(lang + '-cases');
      }
      await press('.answer summary');
      await press('.dec');
      assert.equal(await s('input').inputValue(), '39');
      await press('.reset');
      await press('.play');
      await page.waitForFunction(
        () => Number(document.querySelector('.locale:not([hidden]) input').value) > 0,
      );
      await press('.play');
      await press('.reset');
      await press('.python summary');
      await press('.output summary');
      const r = await page.evaluate(() => {
        const x = document.querySelector('.locale:not([hidden])');
        return {
          overflow: document.documentElement.scrollWidth - window.innerWidth,
          errs: x.querySelectorAll('.katex-error').length,
          dupes: [...document.querySelectorAll('[id]')]
            .filter((el) => document.getElementById(el.id) !== el)
            .map((el) => el.id),
          anchors: [...x.querySelectorAll('a[href^="#"]')]
            .filter((a) => !document.getElementById(a.hash.slice(1)))
            .map((el) => el.hash),
        };
      });
      console.log(w, lang, r);
      assert.equal(r.overflow, 0);
      assert.equal(r.errs, 0);
      assert.equal(r.dupes.length, 0);
      assert.equal(r.anchors.length, 0);
      if (w === 1440 || w === 390) {
        const event = page.waitForEvent('download');
        await press('header .download');
        const download = await event;
        assert.equal(download.suggestedFilename(), 'tiny-gpt-' + lang + '.ipynb');
        assert(
          readFileSync(await download.path()).equals(
            readFileSync(folder + '/tiny-gpt-' + lang + '.ipynb'),
          ),
        );
        await page
          .locator('#' + (lang === 'zh' ? 'zh-' : '') + 'backward')
          .evaluate((el) => el.scrollIntoView());
        await snap(lang + '-math');
      }
    }
    console.log('errors', err.slice(0, 3));
    assert.equal(err.length, 0);
    await page.close();
  }
} finally {
  await browser.close();
}
