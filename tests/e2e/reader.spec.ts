import { expect, test, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';

async function open(page: Page, route: string) {
  const response = await page.goto(route);
  expect(response?.ok(), route).toBe(true);
  await expect(
    page.locator('astro-island[client="load"][ssr],astro-error-overlay,vite-error-overlay'),
  ).toHaveCount(0);
  await page.evaluate(() => document.fonts.ready);
}
const narrow = async (page: Page) =>
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
test.beforeEach(async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
});

test('one guided mask row, manual intervention, transcript, enlarged view and exact return', async ({
  page,
}) => {
  for (const [width, lang] of [
    [320, 'en'],
    [1390, 'zh'],
  ] as const) {
    await page.setViewportSize({ width, height: 960 });
    await open(page, `/${lang}/wiki/transformer/`);
    const fig = page.locator('#diagram');
    const at = (i: number) =>
      fig
        .locator('.anim-dot')
        .nth(i - 1)
        .click();
    const equation = fig.locator('.mask-equation strong');
    await expect(equation).toHaveText('[0.80, 0.60]');
    await at(3);
    await expect(equation).toHaveText('[7.92, −2.97]');
    await at(5);
    await expect(equation).toHaveText('[1.00, 0.00]');
    await fig.locator('.mask-try').click();
    await fig.locator('input[type=range]').fill('2');
    await expect(equation).toHaveText('[1.000, 0.000]');
    await fig.locator('input[type=checkbox]').uncheck();
    await expect(equation).toHaveText('[1.436, −1.588]');
    await narrow(page);
    await fig.locator('.anim-expand').click();
    const modal = page.locator('.anim-modal[open]');
    await expect(modal.locator('.mask-equation strong')).toHaveText('[1.436, −1.588]');
    await modal.locator('.anim-transcript button').nth(4).click();
    await expect(modal.locator('.mask-equation strong')).toHaveText('[1.00, 0.00]');
    await page.keyboard.press('Escape');
    await expect(fig.locator('.anim-expand')).toBeFocused();
    await fig.locator('.transcript-toggle').click();
    await expect(fig.locator('.anim-transcript li')).toHaveCount(6);
    await fig.locator('.anim-transcript button').first().click();
    await expect(fig.locator('.anim-count')).toHaveText('1 / 6');
    await fig.locator('.anim-box').press('End');
    await expect(fig.locator('.anim-count')).toHaveText('6 / 6');
    await narrow(page);
  }
});

test('reversing introduced attributes restores the complete saved scene', async ({ page }) => {
  for (const id of [
    'arc-consistency',
    'recursion-dynamic-programming',
    'nonmonotonic-reasoning',
    'music-information-retrieval',
  ]) {
    await open(page, `/en/wiki/${id}/`);
    const fig = page.locator('#diagram'),
      player = fig.locator('.anim-box');
    const svg = () => fig.locator('.anim-stage>svg').evaluate((el) => el.innerHTML);
    const initial = await svg();
    await player.press('End');
    expect(await svg()).not.toBe(initial);
    await player.press('Home');
    expect(await svg()).toBe(initial);
  }
  const track = page.locator('#diagram .anim-dots');
  await track.scrollIntoViewIfNeeded();
  const r = (await track.boundingBox())!;
  await page.mouse.move(r.x + 6, r.y + r.height / 2);
  await page.mouse.down();
  await page.mouse.move(r.x + r.width - 5, r.y + r.height / 2, { steps: 12 });
  await page.mouse.up();
  await expect(track.locator('button').last()).toHaveAttribute('aria-pressed', 'true');
});

test('the diagram survives a failed scene download and a retry', async ({ page }) => {
  const url = '**/anim/transformer/*.json';
  await page.route(url, (route) => route.abort());
  await open(page, '/en/wiki/transformer/');
  await expect(page.locator('#diagram img')).toBeVisible();
  await page.unroute(url);
  await page.getByRole('button', { name: 'Retry loading steps' }).click();
  await expect(page.locator('#diagram .mask-demo')).toBeVisible();
  await expect(page.locator('#diagram .anim-box')).toHaveCount(1);
});

test('the gradients, zoom focus trap, saved lesson and exported progress stay independent', async ({
  page,
}) => {
  await open(page, '/en/learn/backprop/');
  const zoom = page.locator('[data-board-zoom]').first();
  await zoom.click();
  const view = page.locator('.board-full');
  await expect(view).toHaveAttribute('aria-modal', 'true');
  for (let i = 0; i < 4; i++) await view.locator('.bp-next').click();
  await expect(view.locator('.bp-gradient')).toHaveText(['8', '48', '32', '64']);
  await view.getByLabel('Weight w1').fill('2.5');
  await expect(view.locator('.bp-gradient')).toHaveText(['0', '0', '0', '0']);
  await page.keyboard.press('Escape');
  await expect(zoom).toBeFocused();
  await expect(page.getByLabel('Weight w1')).toHaveValue('2.5');
  await page.locator('.save-lesson').click();
  await page.locator('.reader-nav a[href="#python"]').click();
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/zh\/learn\/backprop\/#python$/);
  await expect(page.locator('.save-lesson')).toHaveAttribute('aria-pressed', 'true');
  await open(page, '/en/learning/');
  const pending = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export progress' }).click();
  const file = await (await pending).path();
  const value = JSON.parse(await readFile(file, 'utf8'));
  expect(value.lessonBookmarks).toEqual(['backprop']);
  expect(value.lessons).toEqual([]);
  expect(value.bookmarks).toEqual([]);
  await page.locator('#saved-lessons button').click();
  await expect(page.locator('#saved-lessons')).toHaveCount(0);
  await page.locator('input[type=file]').setInputFiles(file);
  await expect(page.locator('#saved-lessons a')).toHaveAttribute('href', '/en/learn/backprop/');
});

test('sales sliders, generated Python, keyboard execution, exact overlay and reset', async ({
  page,
}) => {
  test.slow();
  await open(page, '/en/');
  const cell = page.locator('.stand-python .pycell');
  await page.locator('.stand-sliders input').first().fill('3');
  await page.locator('.stand-sliders input').last().fill('0');
  await page.locator('.stand-actions button').click();
  const area = cell.locator('textarea');
  await expect(area).toBeVisible();
  await area.press('Control+Enter');
  await expect(cell.locator('.pycell-out')).toContainText('28 °C → 84.0', { timeout: 60000 });
  const original = await area.inputValue();
  const sample = '# ' + ('a'.repeat(230) + '\n# ').repeat(48) + '\nprint(21 * 2)';
  await area.fill(sample);
  await area.evaluate((el) => {
    el.scrollTop = el.scrollHeight;
    el.scrollLeft = el.scrollWidth;
  });
  await expect
    .poll(() =>
      cell.evaluate((node) => {
        const area = node.querySelector('textarea')!;
        const shift = (selector: string) =>
          new DOMMatrixReadOnly(getComputedStyle(node.querySelector(selector)!).transform);
        const overlay = shift('.py-overlay>code'),
          gutter = shift('.py-gutter>div');
        return (
          area.scrollLeft > 0 &&
          area.scrollTop > 0 &&
          overlay.e === -area.scrollLeft &&
          overlay.f === -area.scrollTop &&
          gutter.f === -area.scrollTop &&
          node.querySelector('.py-overlay')?.textContent === area.value
        );
      }),
    )
    .toBe(true);
  await area.press('Meta+Enter');
  await expect(cell.locator('.pycell-out')).toHaveText('42');
  await expect(area).toHaveValue(sample);
  await cell.getByRole('button', { name: 'Put the code back' }).click();
  await expect(area).toHaveValue(original);
  await expect(cell.locator('.pycell-out')).toBeEmpty();
});

test('a slow recording never overwrites a new Python edit', async ({ page }) => {
  let unblock!: () => void;
  const wait = new Promise<void>((resolve) => {
    unblock = resolve;
  });
  let started = false;
  await page.route('**/steps/*.json', async (route) => {
    started = true;
    await wait;
    await route.continue().catch(() => {});
  });
  await open(page, '/en/learn/variables/');
  await expect.poll(() => started).toBe(true);
  const cell = page.locator('.pycell').first();
  await cell.locator('textarea').fill('print(23)');
  unblock();
  await cell.locator('textarea').press('Control+Enter');
  await expect(cell.locator('.pycell-out')).toHaveText('23', { timeout: 60000 });
  await expect(cell.locator('.step')).toHaveCount(0);
});

test('the highlighted patch follows all 16 convolution outputs', async ({ page }) => {
  test.slow();
  await open(page, '/en/learn/images/');
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 1000 });
    for (let i = 0; i < 16; i++) {
      await page.locator('.conv-demo figure:nth-child(3) button').nth(i).click();
      const error = await page.locator('.conv-demo').evaluate((root) => {
        const a = root.querySelector('.conv-window')!.getBoundingClientRect();
        const cells = Array.from(root.querySelectorAll('figure:first-child button.is-inside')).map(
          (el) => el.getBoundingClientRect(),
        );
        const b = cells[0],
          c = cells[8];
        return Math.max(
          Math.abs(a.left - b.left),
          Math.abs(a.top - b.top),
          Math.abs(a.right - c.right),
          Math.abs(a.bottom - c.bottom),
        );
      });
      expect(error, `${width}px position ${i}`).toBeLessThan(1);
    }
    await narrow(page);
  }
  await page.getByRole('button', { name: 'Clear the picture' }).click();
  await expect(page.locator('.conv-demo figure:nth-child(3) button')).toHaveText(
    Array(16).fill('0'),
  );
});

test('change a matrix entry, compare memory order, undo a merge, replay a recorded run', async ({
  page,
}) => {
  const messages: string[] = [];
  page.on('pageerror', (e) => messages.push(e.message));
  page.on('console', (m) => {
    if (['warning', 'error'].includes(m.type())) messages.push(m.text());
  });
  await open(page, '/en/learn/matrices/');
  await page.getByRole('button', { name: 'Customer B Lemonade 14' }).click();
  await expect(page.locator('.matrix-path strong')).toHaveText(['2', '12', '14']);
  await page.getByLabel('Customer B Sweet').fill('5');
  await expect(page.locator('.matrix-path strong')).toHaveText(['10', '12', '22']);
  await open(page, '/en/learn/sequences/');
  await page.getByRole('button', { name: '1 on step 1' }).click();
  await expect(page.locator('.fade-live strong').last()).toHaveText('0.125');
  await page.getByRole('button', { name: '1 on step 3' }).click();
  await expect(page.locator('.fade-live strong').last()).toHaveText('0.5');
  await open(page, '/en/learn/tokens/');
  const merge = page.getByRole('button', { name: 'Merge this pair' });
  await expect(page.locator('.token-demo>.knob-tokens code')).toHaveCount(12);
  await merge.click();
  await merge.click();
  await expect(page.locator('.merge-stage .knob-tokens .is-merged')).toHaveText([
    'low',
    'low',
    'low',
  ]);
  await page.getByRole('button', { name: 'Undo merge' }).click();
  await expect(page.locator('.merge-stage .knob-tokens .is-merged')).toHaveText(['lo', 'lo', 'lo']);
  await open(page, '/en/learn/train-tiny-gpt/');
  await page.locator('.recorded-loss input').fill('14');
  await expect(page.locator('.training-stats b')).toHaveText(['14000', '3.841', '−0.002']);
  expect(messages).toEqual([]);
});

test('train to 3000, switch evaluation data, pin and replay the decision boundary', async ({
  page,
}) => {
  test.slow();
  await open(page, '/en/learn/training-loop/');
  await page.getByRole('button', { name: 'One step', exact: true }).click();
  await page.getByRole('button', { name: 'Pin this step' }).click();
  await page.getByRole('button', { name: 'Start training' }).click();
  await expect(page.locator('.net-epoch b')).toHaveText('3000', { timeout: 60000 });
  await expect(page.locator('.net-choice strong')).toHaveText(['120 / 120', '115 / 120']);
  await page.locator('.net-choice .check').click();
  await expect(page.locator('.net-map svg')).toHaveAttribute(
    'aria-label',
    /Validation points, 115/,
  );
  await expect(page.locator('.net-demo [role=status]')).toContainText('Epoch 1');
  await page.locator('.net-demo input[type=range]').press('Home');
  await expect(page.locator('.net-epoch b')).toHaveText('0');
  await expect(page.locator('.net-choice strong')).toHaveText(['55 / 120', '50 / 120']);
  await page.getByRole('button', { name: 'One step', exact: true }).click();
  await expect(page.locator('.net-demo input[type=range]')).toHaveAttribute('max', '1');
});

test('each course module has a shareable address, questions and times without losing the preview', async ({
  page,
}) => {
  await open(page, '/en/learn/');
  await expect(page.locator('.module-picker a')).toHaveCount(6);
  await expect(page.locator('.map-caption')).toHaveCount(45);
  await expect(page.locator('.map-time')).toHaveCount(45);
  await expect(page.locator('.module-list:visible')).toHaveId('start');
  await page.locator('.drink-preview').scrollIntoViewIfNeeded();
  await expect(page.locator('astro-island[ssr]:has(.drink-preview)')).toHaveCount(0);
  await page.getByRole('button', { name: '3 cups' }).click();
  await expect(page.locator('.drink-error')).toContainText('1.6 cups');
  await expect(page.locator('.drink-error')).toContainText('84 cups');
  await expect(page.locator('.drink-days b:last-child')).toHaveText(['30', '45', '60', '75', '90']);
  await page.locator('.module-picker a[href="#code"]').press('Enter');
  await expect(page.locator('#code')).toBeFocused();
  await expect(page.locator('#code a[href="/en/learn/first-code/"]')).toBeVisible();
  await page.goBack();
  await expect(page.locator('.drink-error')).toBeVisible();
  await expect(page.locator('.drink-error')).toContainText('84 cups');
  await page.goForward();
  await expect(page.locator('.module-list:visible')).toHaveId('code');
  await page.setViewportSize({ width: 320, height: 720 });
  await page.locator('.module-picker a[href="#llm"]').click();
  await expect(page.locator('#llm')).toBeFocused();
  await expect(page.locator('.module-picker a[aria-current]')).toHaveAttribute('href', '#llm');
  await narrow(page);
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/zh\/learn\/#llm$/);
  // The no-script course shows all six modules until the picker reads the fragment.
  await expect(page.locator('.module-picker a[aria-current]')).toHaveAttribute('href', '#llm');
  await expect(page.locator('.module-list:visible')).toHaveCount(1);
  await expect(page.locator('.module-list:visible')).toHaveId('llm');
  await expect(page.locator('#llm h2')).toHaveText('语言模型');
  await narrow(page);
});
test.describe('reading the static course', () => {
  test.use({ javaScriptEnabled: false });
  test('course links remain usable when the browser has scripts disabled', async ({ page }) => {
    await page.goto('/zh/learn/#math');
    await expect(page.locator('.module-list:visible')).toHaveCount(6);
    await expect(page.locator('.module-list li a:visible')).toHaveCount(45);
    await page.locator('#math a[href="/zh/learn/matrices/"]').click();
    await expect(page).toHaveURL(/\/zh\/learn\/matrices\/$/);
  });
});
