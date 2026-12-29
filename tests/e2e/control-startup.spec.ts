import { expect, test, type Page } from '@playwright/test';

/** Hold one actual island module until the SSR controls have been checked.
 * A reader may open a disclosure in that interval. The eventual React
 * effect must preserve it, and the first parameter edit must survive. */
async function coldPage(
  page: Page,
  path: string,
  module: string,
  inspect: () => Promise<void>,
  reveal?: () => Promise<void>,
) {
  let release!: () => void;
  const waiting = new Promise<void>((done) => (release = done));
  const pattern = new RegExp('/' + module + '(?:\\.[^/?]+)?\\.(?:js|tsx)(?:\\?.*)?$');
  await page.route(pattern, async (route) => {
    await waiting;
    await route.continue();
  });
  const requested = page.waitForRequest(pattern);
  try {
    await page.goto(path, { waitUntil: 'commit' });
    await page.waitForLoadState('domcontentloaded');
    // A visible-only island needs to enter the viewport to request its module.
    await reveal?.();
    await requested;
    await inspect();
  } finally {
    release();
  }
  await page.waitForLoadState('load');
}

test('a slow gradient lab keeps the open table and the first selected bias', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 890 });
  const select = page.locator('#ex-part');
  const panel = page.locator('details.bp-sweep');
  const rows = panel.locator('.bp-h-list button');
  await coldPage(page, '/en/explainers/backpropagation/?step=dh', 'BackpropExplainer', async () => {
    await expect(select).toBeDisabled();
    await panel.locator('summary').press('Enter');
    await expect(panel).toHaveJSProperty('open', true);
  });
  await select.selectOption('b-2-0');
  await expect(rows).toHaveCount(8);
  await expect(rows.first()).toBeVisible();
  await rows.last().press('Enter');
  await expect(select).toHaveValue('b-2-0');
  await expect(page.locator('.bp-delta b annotation')).toContainText('10^{-10}');
  await panel.locator('summary').press('Enter');
  await expect(rows).toHaveCount(0);
});

test('a slow attention diagram keeps the calculation and code opened during load', async ({
  page,
}) => {
  const area = page.locator('#qkv');
  const panel = area.locator('.qv-extras > details').first();
  const field = area.locator('.qv-slider input');
  // Isolate the two keyboard activations from native fragment navigation.
  // The direct #qkv link is covered separately in visual-mechanisms.spec.ts.
  await coldPage(page, '/zh/papers/attention-all-you-need/', 'QkvLens', async () => {
    await expect(field).toBeDisabled();
    await panel.locator('summary').press('Enter');
    await expect(panel).toHaveJSProperty('open', true);
    await area.locator('.qv-python summary').press('Enter');
    await expect(area.locator('.qv-python')).toHaveJSProperty('open', true);
  });
  await expect(field).toBeEnabled();
  await expect(panel.locator('.qv-map button')).toHaveCount(16);
  const code = area.locator('.qv-python textarea');
  await expect(code).toBeEditable();
  await code.fill('print(71)');
  await area.locator('.qv-value').nth(1).click();
  await field.fill('3');
  await expect(area.locator('.qv-outcome')).toHaveText('[2.587, 1.678]');
  await expect(code).toHaveValue('print(71)');
});

// Astro can remove the ssr attribute before React enables the fieldset.
// Locator.press sends a key without waiting for that transition. Check the
// real disabled state, then send one key and verify what the reader sees.
test('the first keyboard action reaches the word predictor once it is ready', async ({ page }) => {
  const board = page.locator('.word-view');
  const pointer = board.getByRole('slider');
  await coldPage(page, '/en/learn/next-word/', 'NextWordCount', async () => {
    await expect(pointer).toBeDisabled();
    await expect(board.locator('.knob-written b')).toHaveText('the');
  });
  await expect(pointer).toBeEnabled();
  await pointer.press('End');
  await expect(pointer).toBeFocused();
  await board.getByRole('button', { name: 'Use the pointer' }).click();
  await expect(board.locator('.knob-written b')).toHaveText('mat');
  await expect(board.locator('.latest-pick')).toContainText('1 out of 3');
});

test('the lesson editor accepts its first edit only after initialization', async ({ page }) => {
  const cell = page.locator('.lesson .pycell textarea').first();
  await coldPage(page, '/en/learn/qkv/', 'PythonCell', async () => {
    await expect(cell).toBeDisabled();
    await expect(cell).not.toHaveValue('');
  });
  await cell.fill('print(71)');
  await expect(cell).toHaveValue('print(71)');
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
});

for (const [stage, selector] of [
  ['attention', '.pg'],
  ['backprop', '.ac'],
] as const) {
  test(`the ${stage} calculation remains visible after narrowing and widening the page`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1440, height: 945 });
    await page.goto('/en/explainers/train-gpt/?step=' + stage);
    const panel = page.locator(selector);
    const toggle = panel.locator('summary').first();
    await toggle.click();
    if (stage === 'attention') await panel.locator('.pg-tabs button').last().click();
    const math = panel.locator('details annotation');
    await expect(math.first()).toBeAttached();
    const before = await math.allTextContents();
    for (const width of [960, 680, 320, 1280]) {
      await page.setViewportSize({ width, height: 905 });
      await expect(panel).toBeVisible();
      await expect(toggle).toBeVisible();
      await expect(panel.locator('details').first()).toHaveJSProperty('open', true);
      expect(await panel.evaluate((e) => e.clientHeight)).toBeGreaterThan(100);
      await expect.poll(() => math.allTextContents()).toEqual(before);
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
        width + 1,
      );
    }
  });
}

test('paper charts, training checks and the project activate on first scroll', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 850 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  for (const path of [
    '/en/papers/attention-all-you-need/',
    '/zh/explainers/train-gpt/',
    '/en/explainers/kv-cache/',
    '/zh/projects/reproduction/',
  ]) {
    await page.goto(path);
    const lazy = page.locator('astro-island[client="visible"]');
    await expect(lazy).toHaveCount(path.includes('explainers') ? 2 : 1);
    for (const activity of await lazy.all()) {
      const surface = activity.locator(':scope > :first-child');
      await surface.scrollIntoViewIfNeeded();
      await expect(activity).not.toHaveAttribute('ssr', '');
      if (path.includes('papers')) {
        const choice = activity.locator('.proof-bars button[aria-pressed=false]').first();
        const name = await choice.innerText();
        await choice.click();
        await expect(activity.locator('.proof-bars button[aria-pressed=true]')).toHaveText(name, {
          useInnerText: true,
        });
      } else if (path.includes('projects')) {
        await activity.locator('.dq-step button').click();
        await expect(activity.locator('.dq-step span')).toContainText('1/5');
      } else {
        const response = activity.locator('.wc-answers button').first();
        await response.press('Enter');
        await expect(response).toHaveAttribute('aria-pressed', 'true');
      }
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
      376,
    );
  }
});

test('the score table keeps the expansion order of tied moves on first load', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  const moves = page.locator('.pf-trial ol li');
  let before: string[] = [];
  await coldPage(page, '/en/explainers/search/', 'SearchExplainer', async () => {
    await expect(moves).toHaveCount(7);
    before = await moves.allTextContents();
    // Trial 20 picks the center. Equal scores keep their expansion
    // order, including a two-way tie and a three-way tie.
    expect(before.map((s) => s.split(' · ')[0])).toEqual([
      'row 2, column 2',
      'row 1, column 3',
      'row 2, column 1',
      'row 2, column 3',
      'row 1, column 2',
      'row 3, column 2',
      'row 3, column 1',
    ]);
  });
  await expect(page.locator('.pf-trial input')).toBeEnabled();
  await page.locator('.pf-trial summary').click();
  await expect(moves.first()).toBeVisible();
  expect(await moves.allTextContents()).toEqual(before);
  expect(errors).toEqual([]);
});

test('the convolution connector and graph formula resize inside their own panels', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  for (const path of ['/en/explainers/convolution/', '/en/graph/?topic=transformer']) {
    const graph = path.includes('/graph/');
    await page.goto(path);
    await expect(page.locator(graph ? '#graph-topic' : '.cv-presets button').first()).toBeEnabled();
    const element = page.locator(graph ? '.map-equation .katex-html' : '.cv-patch > svg');
    await expect(element).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    for (const width of [1344, 768, 320, 1400]) {
      await page.setViewportSize({ width, height: 889 });
      const layout = await element.evaluate(async (item) => {
        await new Promise<void>((r) =>
          requestAnimationFrame(() => requestAnimationFrame(() => r())),
        );
        const box = item.getBoundingClientRect();
        const left = item.previousElementSibling?.getBoundingClientRect();
        const right = item.nextElementSibling?.getBoundingClientRect();
        return {
          spill: document.documentElement.scrollWidth - innerWidth,
          visible: box.width > 0 && box.height > 0,
          between:
            item.tagName !== 'svg' ||
            (!!left && !!right && left.right <= box.left + 1 && box.right <= right.left + 1),
        };
      });
      expect(layout.spill, path + width).toBeLessThanOrEqual(1);
      expect(layout.visible).toBe(true);
      expect(layout.between).toBe(true);
    }
  }
  expect(errors).toEqual([]);
});

test('a delayed chart keeps the answer readable before and after activation', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'dark' });
  await page.setViewportSize({ width: 320, height: 568 });
  const task = page.locator('#compare-task');
  const load = task.locator('.trial-load');
  const answer = task.locator('.trial-answer');
  await coldPage(
    page,
    '/en/papers/attention-all-you-need/',
    'PaperCompare',
    async () => {
      await answer.locator('summary').press('Enter');
      await expect(answer.locator('p')).toBeVisible();
      await expect(load).toBeDisabled();
      await expect(load).toHaveCSS('opacity', '1');
      await expect(load).toHaveCSS('border-top-style', 'dashed');
      await expect(page.locator('.proof-bars button').first()).toHaveCSS('opacity', '1');
    },
    () => task.locator(':scope > summary').press('Enter'),
  );
  await expect(load).toBeEnabled();
  await expect(load).toHaveCSS('border-top-style', 'solid');
  await expect(answer.locator('p')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await load.press('Enter');
  await expect(page.locator('.comparison-controls select').first()).toBeFocused();
  const rows = page.locator('.proof-bars [aria-pressed=true], .proof-bars [data-ref=true]');
  await expect(rows).toHaveCount(2);
  const bounds = await page.evaluate(() => {
    const nav = document.querySelector('.paper-nav')!.getBoundingClientRect();
    const selected = document.querySelectorAll(
      '.proof-bars [aria-pressed=true], .proof-bars [data-ref=true]',
    );
    const first = Math.min(...Array.from(selected, (el) => el.getBoundingClientRect().top));
    const end = document.querySelector('.proof-compare')!.getBoundingClientRect().bottom;
    return { first, nav: nav.bottom, end, height: innerHeight };
  });
  expect(bounds.first).toBeGreaterThanOrEqual(bounds.nav);
  expect(bounds.end).toBeLessThanOrEqual(bounds.height);
});
