/** Supplement axe's incomplete contrast results over gradients and SVG text.
 * Run against a local preview, or set PAPER_EXTRACTED to the unpacked reader.
 * Measure the actual background behind the middle of short runs of text.
 * These points are a sample, not a certificate for every pixel or state.
 */
import { chromium } from '@playwright/test';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import sharp from 'sharp';
import assert from 'node:assert/strict';

const local = new URL(process.env.LOCAL_SITE || 'http://127.0.0.1:4386/');
assert(
  local.origin + '/' === local.href && local.hostname === '127.0.0.1' && local.protocol === 'http:',
);
const root = process.env.PAPER_EXTRACTED;
const ratios = [],
  failures = [];
const luminance = (rgb) =>
  rgb
    .map((c) => c / 255)
    .reduce(
      (sum, c, i) =>
        sum +
        [0.2126, 0.7152, 0.0722][i] * (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4),
      0,
    );
const browser = await chromium.launch();

async function readGroup(page, anchor, selectors, scripted = true) {
  const visible = page.locator(anchor).filter({ visible: true }).first();
  await visible.evaluate((el) => el.scrollIntoView({ block: 'center', behavior: 'instant' }));
  await page.evaluate(() => document.fonts.ready);
  // requestAnimationFrame callbacks do not fire in a script-free document.
  // The static page only needs its fonts and a synchronous layout read.
  if (scripted) {
    await page.evaluate(
      () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))),
    );
  }
  const points = await page.evaluate((selectors) => {
    const out = [];
    const hidden = [];
    for (const sel of selectors) {
      const nodes = Array.from(document.querySelectorAll(sel));
      for (const el of nodes) {
        // Hidden details content can retain stale rectangles. The native
        // modal backdrop then looks like a hit on its containing dialog.
        if (el.closest('details:not([open])') && !el.closest('summary')) continue;
        const svg = el instanceof SVGTextElement;
        const style = getComputedStyle(el);
        if (style.visibility !== 'visible' || !el.getClientRects().length) continue;
        const tree = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        while (tree.nextNode()) {
          const node = tree.currentNode;
          if (!node.textContent.trim()) continue;
          const parent = node.parentElement;
          if (parent.closest('.sr-only,[aria-hidden="true"]:not(svg)') && !svg) continue;
          const rect = document.createRange();
          rect.selectNodeContents(node);
          const css = getComputedStyle(parent);
          const color = svg ? css.fill : css.color;
          const paint = document
            .createElement('canvas')
            .getContext('2d', { willReadFrequently: true });
          paint.fillStyle = color;
          paint.fillRect(0, 0, 1, 1);
          const rgb = Array.from(paint.getImageData(0, 0, 1, 1).data);
          let opacity = svg ? Number(css.fillOpacity) : 1;
          for (let anc = parent; anc; anc = anc.parentElement)
            opacity *= Number(getComputedStyle(anc).opacity);
          const alpha = (opacity * rgb.pop()) / 255;
          for (const b of rect.getClientRects())
            if (b.width > 2 && b.height > 3) {
              for (const t of b.width > 34 ? [0.12, 0.5, 0.88] : [0.5]) {
                const x = Math.floor(b.left + t * b.width),
                  y = Math.floor(b.top + b.height / 2);
                if (x < 0 || x >= innerWidth || y < 0 || y >= innerHeight) continue;
                const modal = el.closest('dialog[open]');
                if (modal) {
                  const box = modal.getBoundingClientRect();
                  if (x < box.left || y < box.top || x >= box.right || y >= box.bottom) continue;
                }
                const hit = document.elementFromPoint(x, y);
                if (
                  !hit ||
                  (!el.contains(hit) &&
                    !hit.contains(el) &&
                    !(svg && el.ownerSVGElement.contains(hit)))
                )
                  continue;
                out.push({ sel, x, y, rgb, alpha });
              }
            }
          if (!hidden.some((e) => e[0] === parent))
            hidden.push([parent, parent.getAttribute('style'), svg]);
        }
      }
    }
    // Suppress glyphs without changing currentColor, borders or layout.
    for (const [el, , svg] of hidden)
      el.style.setProperty(svg ? 'fill' : '-webkit-text-fill-color', 'transparent', 'important');
    window.restorePaperSample = () => {
      for (const [el, saved] of hidden)
        if (saved === null) el.removeAttribute('style');
        else el.setAttribute('style', saved);
      delete window.restorePaperSample;
    };
    return out;
  }, selectors);
  const image = await page.screenshot({ animations: 'disabled', scale: 'css' });
  await page.evaluate(() => window.restorePaperSample());
  const { data, info } = await sharp(image)
    .removeAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });
  for (const sel of selectors)
    if (!points.some((p) => p.sel === sel)) failures.push([page.url(), sel, 'no visible sample']);
  for (const { x, y, rgb, alpha, sel } of points) {
    const offset = (info.width * y + x) * 3;
    const bg = Array.from(data.subarray(offset, offset + 3));
    const a = luminance(rgb.map((c, i) => c * alpha + bg[i] * (1 - alpha))),
      b = luminance(bg);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    if (!(ratio >= 4.5)) failures.push([page.url(), sel, x, y, rgb, bg, ratio]);
    ratios.push({ sel, ratio });
  }
}

try {
  for (const lang of ['en', 'zh'])
    for (const colorScheme of ['light', 'dark']) {
      const page = await browser.newPage({
        colorScheme,
        offline: !!root,
        viewport: { width: 1280, height: 1010 },
        reducedMotion: 'reduce',
      });
      page.setDefaultTimeout(12000);
      await page.route('**/*', (r) =>
        !r.request().url().startsWith('http') || (!root && r.request().url().startsWith(local.href))
          ? r.continue()
          : r.abort(),
      );
      const open = async (id) => {
        const path = id ? lang + '/' + id + '.html' : lang === 'zh' ? 'zh.html' : 'index.html';
        const url = root
          ? pathToFileURL(resolve(root, path)).href
          : local.href + lang + '/papers/' + (id ? id + '/' : '');
        assert((await page.goto(url))?.ok(), url);
        await page.mouse.move(1, 1);
      };
      await open('');
      await readGroup(
        page,
        'h1',
        root ? ['h1'] : ['.paper-eyebrow', '.library-title h1', '.library-title p'],
      );
      await open('attention-all-you-need');
      await page.locator('[data-guess]:visible').first().waitFor();
      await readGroup(
        page,
        'h1',
        root
          ? ['h1', '.sub']
          : ['.paper-title h1', '.paper-by', '.breadcrumb a', '.seq-intro span', '.paper-nav a'],
      );
      await page.locator('[data-guess]:visible').first().click();
      await page.mouse.move(1, 1);
      const compare = page.locator('[data-open-compare]').first();
      await readGroup(page, '.rc-open', ['.rc-open']);
      await compare.press('Enter');
      await page.locator('#run-compare [data-compare-step]').nth(2).press('Space');
      await readGroup(page, '#rc-view', [
        '#rc-title',
        '#rc-intro',
        '[data-compare-close]',
        '.rc-tabs button span',
        '.rc-tabs button b',
        '.rc-setting b',
        '.rc-reading strong',
        '.rc-metric span',
        '.rc-note',
        '[data-compare-plot] text',
      ]);
      await page.locator('#run-compare [data-compare-close]').press('Enter');
      await readGroup(
        page,
        '[data-guess]',
        root
          ? ['#try h2', '[data-guess]', '#feedback']
          : ['#predict-title', '.predict-top span', '[data-guess]', '.predict-status span'],
      );
      for (const turn of [0, 1, 2]) {
        const deck = page.locator('#studio-steps');
        await deck.locator('button').nth(turn).click();
        await page.mouse.move(1, 1);
        await readGroup(page, '#studio-steps', [
          '.walk-title',
          '#studio-steps button',
          '#studio-steps text',
          '#studio-steps .trace-picture p',
        ]);
      }
      await page.locator('#compare-task > summary').click();
      await page.locator('.trial-answer > summary').click();
      await page.locator('.trial-load:enabled').waitFor();
      await page.mouse.move(1, 1);
      await readGroup(page, '.trial-pair', [
        '.trial-question',
        '.trial-guide > p',
        '.trial-row span',
        '.trial-row strong',
        '.trial-row b',
        '.trial-load span',
        '.trial-answer summary',
        '.trial-answer p',
      ]);
      if (root) {
        await readGroup(page, '#exchange', ['#exchange']);
        await open('mamba');
        await readGroup(page, '.trace-picture text', ['.trace-picture text']);
      } else {
        await readGroup(page, '.illustration-source', [
          '.illustration-source a',
          '.illustration-source',
        ]);
        assert.equal(
          await page
            .locator('.illustration-source a')
            .evaluate((el) => getComputedStyle(el).textDecorationLine),
          'underline',
        );
        await page.locator('.paper-math-open').click();
        await page.mouse.move(1, 1);
        await readGroup(page, '#math-focus-title', [
          '#math-focus-title',
          '[data-smaller]',
          '[data-fit]',
          '[data-larger]',
        ]);
      }
      await page.close();
      if (root) continue;
      // A delayed island and a script-free visit show the same disabled
      // fieldset. Inspect this state separately from the enabled button.
      const plain = await browser.newPage({
        colorScheme,
        javaScriptEnabled: false,
        viewport: { width: 1280, height: 1010 },
        reducedMotion: 'reduce',
      });
      try {
        await plain.route('**/*', (r) =>
          r.request().url().startsWith(local.href) ? r.continue() : r.abort(),
        );
        assert((await plain.goto(local.href + lang + '/papers/attention-all-you-need/'))?.ok());
        await plain.locator('#compare-task > summary').click();
        await plain.mouse.move(1, 1);
        await readGroup(plain, '.trial-pair', ['.trial-load:disabled span'], false);
        await readGroup(
          plain,
          '.proof-bars',
          [
            '.proof-bars button:disabled > span:first-child',
            '.proof-bars button:disabled > strong',
          ],
          false,
        );
      } finally {
        await plain.close();
      }
    }
} finally {
  await browser.close();
}
const selectors = new Set(ratios.map((x) => x.sel));
console.log(
  root ? 'file' : 'site',
  selectors.size,
  'selectors,',
  ratios.length,
  'samples, lowest contrast',
  Math.min(...ratios.map((x) => x.ratio)).toFixed(3),
);
if (failures.length) console.log(JSON.stringify(failures.slice(0, 10)));
assert.equal(failures.length, 0);
