import { test, expect, type Page, type Locator } from '@playwright/test';
import { paperExperiments } from '../../src/data/paper-experiments';
import { paperStart } from '../../src/lib/paper-equations';
import { makePlot } from '../../src/lib/change-plot';

const path = '/papers/attention-all-you-need/';
async function open(page: Page, href: string) {
  const response = await page.goto(href);
  expect(response?.ok(), href).toBe(true);
  await expect(
    page.locator('astro-island[client="load"][ssr],astro-error-overlay,vite-error-overlay'),
  ).toHaveCount(0);
}
async function fits(page: Page, sel: string) {
  const result = await page
    .locator(sel)
    .first()
    .evaluate((root) => {
      const failures: string[] = [];
      if (document.documentElement.scrollWidth > innerWidth) failures.push('page');
      for (const e of root.querySelectorAll(
        'input,button,textarea,code:not(.py-overlay code),.py-overlay,.pycell-out pre,.cc-current,.qv-track,.pg-meter,.qv-explain,.pg-vector',
      )) {
        const r = e.getBoundingClientRect();
        if (r.width <= 0 || e.closest('.worked-math')) continue;
        if (
          r.right > innerWidth + 1 ||
          r.left < -1 ||
          r.bottom > root.getBoundingClientRect().bottom + 5
        )
          failures.push(e.className);
      }
      return failures;
    });
  expect(result, page.url()).toEqual([]);
}
async function weights(board: Locator) {
  return board
    .locator('[data-weight]')
    .evaluateAll((nodes) => nodes.map((el) => Number(el.getAttribute('data-weight'))));
}
test('A late illustration keeps the shared question visible and respects a reader who moved on', async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 845 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  for (const readOn of [false, true]) {
    // A second navigation to the same hash only scrolls the existing document.
    if (readOn) await page.goto('about:blank');
    let resume!: () => void;
    const release = new Promise<void>((resolve) => {
      resume = resolve;
    });
    const url = '**/anim/**/*.json';
    await page.route(url, async (route) => {
      await release;
      await route.continue();
    });
    try {
      await open(page, '/en' + path + '#qkv');
      await page.evaluate(() => document.fonts.ready.then(() => undefined));
      const title = page.locator('#qv-title');
      await expect(title).toBeInViewport();
      if (readOn) {
        await page.keyboard.press('End');
        await expect(title).not.toBeInViewport();
      }
      resume();
      await expect(page.locator('#diagram.anim-live')).toBeAttached();
      await page.evaluate(
        () =>
          new Promise<void>((resolve) =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
      );
      if (readOn) await expect(title).not.toBeInViewport();
      else
        await expect
          .poll(() =>
            title.evaluate((el) => {
              const box = el.getBoundingClientRect();
              return (
                box.top >= document.querySelector('.paper-nav')!.getBoundingClientRect().bottom &&
                box.bottom < innerHeight
              );
            }),
          )
          .toBe(true);
    } finally {
      resume();
      await page.unroute(url);
    }
  }
});

test('Trace Q, K and V with all four queries, every mask, both axes and a bilingual handoff', async ({
  page,
}) => {
  const failures: string[] = [];
  page.on('pageerror', (err) => failures.push(err.message));
  await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'dark' });
  await page.setViewportSize({ width: 390, height: 845 });
  await open(page, '/en' + path + '#qkv');
  const board = page.locator('#qkv');
  await expect(board.locator('h2')).toBeInViewport();
  await expect(board.locator('.qv-outcome')).toHaveText('[0.277, 1.678]');
  const before = await weights(board);
  expect(before.reduce((a, b) => a + b)).toBeCloseTo(1, 13);
  const slider = board.getByRole('slider');
  await expect(board.locator('.qv-value').nth(1)).toBeEnabled();
  await board.locator('.qv-value').nth(1).press('Enter');
  await slider.press('End');
  expect(await weights(board)).toEqual(before);
  const result = board.locator('.qv-outcome');
  const expected = await result.textContent();
  expect(expected).not.toContain('0.277');
  await board.locator('.qv-tokens button').nth(1).click();
  expect((await weights(board)).slice(2)).toEqual([0, 0]);
  const atTwo = await result.textContent();
  await board.locator('.qv-key').last().click();
  await board.locator('.qv-select').last().getByRole('button').nth(1).press('Space');
  await slider.press('End');
  await expect(result).toHaveText(atTwo!);
  await board.getByRole('button', { name: 'Full', exact: true }).click();
  await expect(result).not.toHaveText(atTwo!);
  await board.locator('summary').first().click();
  const map = board.locator('.qv-map button');
  await expect(map).toHaveCount(16);
  await map.nth(11).click();
  await board.getByRole('checkbox').uncheck();
  await expect(board.locator('.qv-math .katex-error')).toHaveCount(0);
  const source = await board.locator('.qv-math annotation').allTextContents();
  expect(source).toHaveLength(10);
  await page.locator('[data-language-switch]').click();
  await expect(board.locator('.qv-tokens button').nth(2)).toHaveAttribute('aria-pressed', 'true');
  await expect(map.nth(11)).toHaveAttribute('aria-pressed', 'true');
  await expect(board.getByRole('slider')).toHaveValue('3');
  await expect(board.getByRole('checkbox')).not.toBeChecked();
  expect(await board.locator('.qv-math annotation').allTextContents()).toEqual(source);
  await board.locator('.qv-reset').click();
  await expect(result).toHaveText('[0.277, 1.678]');
  await expect(map).toHaveCount(0);
  await board.locator('.qv-play').click();
  await expect(board.locator('.qv-step').first()).toHaveAttribute('aria-pressed', 'true');
  await board.locator('.qv-next').click();
  await expect(board.locator('.qv-step').nth(1)).toHaveAttribute('aria-pressed', 'true');
  await expect(board.locator('.qv-pulse')).toHaveCount(0);
  await expect(board.locator('.qv-dot')).toHaveCount(4);
  await expect(board.locator('.qv-weight > span:last-child')).toHaveText(['1', '4', '1', '0']);
  await board.locator('.qv-next').click();
  await expect(board.locator('.qv-weight > span:last-child')).toHaveText([
    '9.2%',
    '77.0%',
    '9.2%',
    '4.6%',
  ]);
  for (const role of ['.qv-q .qv-node', '.qv-key', '.qv-value']) {
    await board.locator(role).first().click();
    for (const a of [0, 1]) {
      await board.locator('.qv-select').last().getByRole('button').nth(a).click();
      await slider.fill('-2.75');
    }
  }
  for (const width of [320, 390, 768, 930, 1320]) {
    await page.setViewportSize({ width, height: 940 });
    await fits(page, '#qkv');
    const heading = (await board.locator('.qv-hk').boundingBox())!,
      first = (await board.locator('.qv-key').first().boundingBox())!;
    expect(heading.y + heading.height).toBeLessThanOrEqual(first.y + 1);
  }
  expect(failures).toEqual([]);
});
test('Predictions compute real counterexamples and reset independently from the paper', async ({
  page,
}) => {
  await open(page, '/en' + path + '#qkv');
  const q = page.locator('.qv');
  await q.locator('.qv-quiz summary').click();
  for (const n of [0, 1, 2]) {
    await q.locator('.qv-tests button').nth(n).click();
    const initial = await weights(q);
    await q
      .locator('.qv-answer button')
      .nth(n === 2 ? 0 : 1)
      .press('Enter');
    await expect(q.locator('.qv-answer [role=status]')).toContainText('Correct');
    if (n < 2) expect(await weights(q)).toEqual(initial);
    else expect(await weights(q)).toEqual([0.25, 0.25, 0.25, 0.25]);
  }
  await q.locator('.qv-reset').click();
  await expect(q.locator('.qv-quiz')).not.toHaveAttribute('open', '');
  await expect(page.locator('.read-knob input')).toHaveValue('2');
});
test('One Tiny GPT head shares its positions and coordinates with the computation below', async ({
  page,
}) => {
  await open(page, '/en/explainers/train-gpt/?step=attention');
  const panel = page.locator('.pg');
  await panel.locator('.pg-tabs button').last().click();
  await panel.locator('.pg-select button').last().click();
  await page.getByRole('button', { name: 'Head 2', exact: true }).click();
  await panel.locator('button.pg-row').first().click();
  await expect(panel.locator('.pg-vector b')).toHaveText('V');
  await expect(panel.locator('.pg-vector span').last()).toHaveAttribute('data-axis', 'true');
  await panel.locator('summary').click();
  await expect(panel.locator('.pg-sums > div')).toHaveCount(8);
  const source = await panel.locator('annotation').allTextContents();
  expect(source[0]).toContain('V_{0,8}');
  await page.locator('[data-language-switch]').click();
  await expect(panel.locator('.pg-tabs button').last()).toHaveAttribute('aria-pressed', 'true');
  await expect(panel.locator('.pg-select button').last()).toHaveAttribute('aria-pressed', 'true');
  await expect(panel.locator('.pg-sums > div')).toHaveCount(8);
  expect(await panel.locator('annotation').allTextContents()).toEqual(source);
  await page.setViewportSize({ width: 320, height: 800 });
  await fits(page, '.pg');
});
test('The backward view isolates the first position and keeps the same head on the return trip', async ({
  page,
}) => {
  await open(page, '/en/explainers/train-gpt/?step=attention');
  await page.setViewportSize({ width: 390, height: 850 });
  await page.locator('.gpt-heatrow button').first().click();
  await page.locator('.pg-return').click();
  await expect(page.locator('#ac-title')).toBeFocused();
  await expect(page.locator('#ac-title')).toBeInViewport();
  const chart = page.locator('.ac');
  await expect(chart.locator('.ac-path')).toHaveCount(1);
  await expect(chart.locator('.ac-path b').nth(0)).toHaveText('0');
  await expect(chart.locator('.ac-path b').nth(1)).toHaveText('0');
  await chart.locator('.ac-controls button').nth(1).click();
  await expect(chart.locator('.ac-controls button').nth(1)).toHaveAttribute('aria-pressed', 'true');
  await chart.locator('.ac-controls button').last().click();
  await expect(chart.locator('.ac-controls button').last()).toHaveAttribute('aria-pressed', 'true');
  await chart.locator('summary').press('Enter');
  await expect(chart.locator('annotation')).toHaveCount(10);
  await fits(page, '.ac');
  await page.locator('[data-language-switch]').click();
  await expect(chart.locator('annotation')).toHaveCount(10);
  await expect(chart.locator('.ac-controls button').nth(1)).toHaveAttribute('aria-pressed', 'true');
  await expect(chart.locator('.ac-controls button').last()).toHaveAttribute('aria-pressed', 'true');
  await chart.locator('.ac-forward').click();
  await expect(page.locator('#pg-title')).toBeFocused();
  await expect(page.locator('#pg-title')).toBeInViewport();
  await expect(page.locator('.pg-select button').last()).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.gpt-heatrow button').first()).toHaveAttribute('aria-pressed', 'true');
});
test('A prefix replay uses only available keys and preserves the actual cache and the selected step', async ({
  page,
}) => {
  await open(page, '/en/explainers/kv-cache/?step=reuse');
  const panel = page.locator('.kt');
  await expect(panel.locator('.kt-line')).toHaveCount(5);
  const live = await page.locator('.kv-proof td').allTextContents();
  await expect(panel.getByRole('slider')).toBeEnabled();
  await panel.getByRole('slider').press('Home');
  await expect(panel.locator('[data-phase=now]')).toContainText('100.0%');
  await expect(panel.locator('[data-phase=future]')).toHaveCount(4);
  await panel.locator('.kt-line').nth(2).click();
  await expect(panel.locator('[data-phase=past]')).toHaveCount(2);
  expect(await page.locator('.kv-proof td').allTextContents()).toEqual(live);
  await page.locator('[data-language-switch]').click();
  await expect(panel.getByRole('slider')).toHaveValue('3');
  await page.setViewportSize({ width: 320, height: 800 });
  await fits(page, '.kt');
  await page.locator('.kv-lab .studio-tools button.main').click();
  await expect(panel.getByRole('slider')).toHaveValue('6');
  await expect(page.locator('[data-gap]')).toHaveText('0');
});
for (const lang of ['en', 'zh'] as const) {
  test(`${lang} evidence links, terminology and limits work with fragment navigation`, async ({
    page,
  }) => {
    await open(page, '/' + lang + path + '#paper-results');
    await page.setViewportSize({ width: 390, height: 860 });
    const proof = page.locator('[data-evidence]');
    await expect(proof.locator('li:visible')).toHaveCount(4);
    await proof.locator('nav a').first().press('Enter');
    await expect(page).toHaveURL(/#finding-1$/);
    await expect(proof.locator('li:visible')).toHaveCount(1);
    await expect(proof.locator('li:visible span a')).toHaveAttribute(
      'href',
      'https://arxiv.org/pdf/1706.03762v5#page=8',
    );
    const term = proof.locator('li:visible .paper-term-jump').first();
    await term.press('Enter');
    await expect(page.locator('.pr-meaning')).toBeVisible();
    await expect(page.locator('#pr-definition')).not.toBeEmpty();
    await page.keyboard.press('Escape');
    await expect(term).toBeFocused();
    await proof.locator('[data-next]').click();
    await expect(page).toHaveURL(/#finding-2$/);
    await proof.locator('nav a').last().click();
    await expect(page).toHaveURL(/#limits$/);
    await expect(proof.locator('li:visible h3')).toHaveCount(1);
    await page.locator('[data-language-switch]').click();
    await expect(proof.locator('li:visible h3')).toHaveCount(1);
    await expect(proof.locator('[data-next]')).toBeDisabled();
    await proof.locator('[data-all]').click();
    await expect(proof.locator('li:visible')).toHaveCount(4);
    await fits(page, '.pr-evidence');
  });
  test(`${lang} both comparison points match every paper slider and plotted ordinate`, async ({
    page,
  }) => {
    test.slow();
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));
    let i = 0;
    for (const demo of paperExperiments) {
      const start = paperStart(demo);
      const plot = makePlot(demo, start.mode, start.focus);
      await page.setViewportSize({ width: [320, 390, 768, 1330][i++ % 4]!, height: 905 });
      await open(page, `/${lang}/papers/${demo.paper}/#try`);
      const chart = page.locator('.change-chart');
      await expect(chart).toHaveAttribute('data-plot', demo.kind);
      await chart.locator('summary').press('Enter');
      await expect(chart.locator('details p').first()).toHaveText(
        plot.metric.why[lang === 'en' ? 0 : 1]!,
      );
      for (const [which, n] of plot.metric.compare.entries()) {
        await chart.locator('button').nth(which).click();
        await expect(page.locator('.read-knob input')).toHaveValue(String(n));
        const y = await chart.locator('.cc-current').evaluate((el) => parseFloat(el.style.top));
        expect(y).toBeCloseTo((100 * (plot.hi - plot.valueAt(n).y)) / (plot.hi - plot.lo), 3);
      }
      await fits(page, '.change-chart');
    }
    expect(errors).toEqual([]);
  });
}
test('Static paper links and definitions remain readable without JavaScript', async ({
  browser,
  baseURL,
}) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    baseURL,
    viewport: { width: 320, height: 860 },
  });
  try {
    const p = await context.newPage();
    await p.goto('/en' + path + '#paper-results');
    await expect(p.locator('.paper-found li:visible')).toHaveCount(4);
    await p.locator('.paper-found .paper-term-jump').first().press('Enter');
    await expect(p).toHaveURL(/#term-[1-9]\d*$/);
    await expect(p.locator('.paper-words :target dt')).toBeInViewport();
  } finally {
    await context.close();
  }
});

for (const locale of ['en', 'zh'] as const) {
  test(`${locale} Python reproduces the animated row and protects edits until replacement`, async ({
    page,
  }) => {
    test.slow();
    await page.setViewportSize({ width: locale === 'en' ? 320 : 1120, height: 860 });
    await open(page, '/' + locale + path + '#qkv');
    const area = page.locator('.qv-python');
    await area.locator('summary').press('Enter');
    const source = area.locator('textarea');
    await expect(source).toHaveValue(/i = 3/);
    await area.locator('.pycell-bar .is-main').click();
    await expect(area.locator('.pycell-out')).toContainText('0.276875, 1.677619', {
      timeout: 50000,
    });
    await source.fill('print(42)');
    await page.locator('.qv-tokens button').first().click();
    await expect(source).toHaveValue('print(42)');
    await area.locator('.qp-refresh button').first().click();
    await area.locator('.qp-refresh button').last().click();
    await expect(source).toHaveValue('print(42)');
    await area.locator('.qp-refresh button').first().click();
    await area.locator('.qp-refresh button').first().click();
    await expect(source).toHaveValue(/i = 0/);
    await area.locator('.pycell-bar .is-main').click();
    await expect(area.locator('.pycell-out')).toContainText('2.0, 0.0', { timeout: 30000 });
    await fits(page, '.qv-python');
    await expect
      .poll(() => area.locator('.pycell-out pre').evaluate((el) => el.scrollWidth - el.clientWidth))
      .toBeLessThanOrEqual(1);
    const editor = area.locator('textarea');
    await editor.press('Home');
    await expect(editor).toBeEditable();
  });
}
