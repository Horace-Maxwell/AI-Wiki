import { expect, test } from '@playwright/test';

test('Transformer explainer computes, reacts and fits a phone', async ({ page }) => {
  await page.goto('/en/explainers/transformer/');
  const top = page.locator('.tx-next li').first();
  await expect(top).toBeVisible();
  const first = await page.locator('.tx-next ol').innerText();
  await page.getByLabel('Switch this head off').check();
  await expect(page.locator('.tx-next ol')).not.toHaveText(first);
  await page.getByRole('button', { name: 'Switch all heads on' }).click();
  await page.getByLabel(/^Your text/).fill('a neural network');
  // "a neural network" is three tokens; both counts must settle on it after the page recomputes.
  await expect(page.locator('.tx-token')).toHaveCount(3);
  await expect(page.locator('.tx-math tbody tr')).toHaveCount(3);
  await page.getByLabel(/^Your text/).fill('');
  await expect(page.getByText('Type at least one word.')).toBeVisible();
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto('/zh/explainers/transformer/');
  await expect(page.locator('.tx-next li').first()).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
});

test('courses are listed and linked from articles', async ({ page }) => {
  await page.goto('/en/courses/');
  expect(await page.locator('.course').count()).toBeGreaterThan(50);
  await page.goto('/en/wiki/transformer/');
  await expect(page.getByRole('link', { name: /Inside a Transformer/ })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Courses that cover this' })).toBeVisible();
});

test('Backpropagation explainer walks back, checks a slope and learns', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/backpropagation/');
  const next = page.getByRole('button', { name: 'Next', exact: true });
  await expect(page.locator('.ex-slope')).toHaveCount(0);
  for (const slopes of [1, 4, 7]) {
    await next.click();
    await expect(page.locator('.ex-slope')).toHaveCount(slopes);
  }
  await expect(next).toBeDisabled();
  await page.getByLabel('Look inside').selectOption({ label: 'x₁ → h₂' });
  const sums = page.locator('.ex-sums .ex-math');
  const slope = (await sums.nth(1).locator('b').innerText()).replace('−', '-');
  const nudged = (await sums.nth(2).innerText()).match(/= (−?[\d.]+)\.$/)![1]!.replace('−', '-');
  expect(Math.abs(Number(slope) - Number(nudged))).toBeLessThan(0.003);
  await page.getByRole('button', { name: 'One step on this dot' }).click();
  await expect(page.locator('.ex-moved')).toContainText('→');
  await page.getByRole('button', { name: 'Train', exact: true }).click();
  await expect(page.locator('.ex-tally')).toContainText(/(5[7-9]|60) of 60/, { timeout: 30_000 });
  await page.getByRole('button', { name: 'Pause' }).click();
  expect(errors).toEqual([]);
});

test('Convolution explainer recognises a drawing made by mouse', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/convolution/');
  const answer = page.locator('.tx-next h2');
  await expect(answer).toContainText('triangle');
  await page.getByRole('button', { name: 'Clear', exact: true }).click();
  await expect(page.getByText('Draw something first.')).toBeVisible();
  const paper = page.locator('.ex-draw .ex-paper');
  const draw = async (points: [number, number][]) => {
    await paper.scrollIntoViewIfNeeded();
    const b = (await paper.boundingBox())!;
    const go = ([x, y]: [number, number]) =>
      page.mouse.move(b.x + x * b.width, b.y + y * b.height, { steps: 6 });
    await go(points[0]!);
    await page.mouse.down();
    for (const p of points.slice(1)) await go(p);
    await page.mouse.up();
  };
  await draw([
    [0.2, 0.24],
    [0.79, 0.2],
    [0.77, 0.8],
    [0.22, 0.77],
    [0.2, 0.24],
  ]);
  await expect(answer).toContainText('square');
  await page.getByRole('button', { name: 'Clear', exact: true }).click();
  await draw([
    [0.25, 0.22],
    [0.78, 0.8],
  ]);
  await draw([
    [0.8, 0.24],
    [0.2, 0.76],
  ]);
  await expect(answer).toContainText('cross');

  const label = page.locator('.ex-cell b').first();
  await page.locator('.ex-maps.is-maps2 button').nth(2).press('Enter');
  await expect(label).toHaveText('Filter 3, row 5, column 5');
  await page.keyboard.press('ArrowRight');
  await expect(label).toHaveText('Filter 3, row 5, column 6');
  await expect(page.locator('.ex-six > div')).toHaveCount(6);

  const size = page.locator('.ex-before > p');
  await expect(size).toContainText('= 20');
  await page
    .getByRole('group', { name: /^Stride/ })
    .getByRole('button', { name: '2' })
    .click();
  await page
    .getByRole('group', { name: /^Padding/ })
    .getByRole('button', { name: '1' })
    .click();
  await expect(size).toContainText('(22 + 2 × 1 − 3) ÷ 2 + 1 (rounded down) = 11');
  expect(errors).toEqual([]);
});

test('new explainers fit a phone and are linked from lessons', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  for (const id of ['backpropagation', 'convolution', 'memory'])
    for (const locale of ['zh', 'en']) {
      await page.goto(`/${locale}/explainers/${id}/`);
      await expect(page.locator('.tx')).toBeVisible();
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
        `${locale}/${id}`,
      ).toBeLessThanOrEqual(375);
    }
  await page.goto('/zh/learn/backprop/');
  await expect(page.getByRole('link', { name: '一步步看反向传播' })).toBeVisible();
  await page.goto('/zh/learn/images/');
  await expect(page.getByRole('link', { name: '用你的画看懂卷积' })).toBeVisible();
});

test('Memory explainer reacts to numbers, marks and the chosen network', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/memory/');
  const miss = (name: string) => page.getByRole('button', { name: new RegExp(`^${name} Average`) });
  const off = async (name: string) => Number((await miss(name).innerText()).match(/[\d.]+$/)![0]);
  expect(await off('RNN')).toBeGreaterThan(3 * (await off('LSTM')));
  await miss('LSTM').click();
  await expect(page.locator('.ex-table tbody tr')).toHaveCount(4);
  await miss('GRU').click();
  await expect(page.locator('.ex-table tbody tr')).toHaveCount(3);
  const inside = page.locator('.ex-cell-sums');
  await page.locator('.ex-column').nth(9).click();
  await expect(inside).toContainText('Right answer: 0.8');
  await page.getByLabel('Marked: remember this one').check();
  await page.getByLabel(/^Number at this step/).fill('-0.5');
  await expect(inside).toContainText('Right answer: −0.5');
  await page.locator('.ex-drag').nth(9).scrollIntoViewIfNeeded();
  const bar = (await page.locator('.ex-drag').nth(9).boundingBox())!;
  await page.mouse.move(bar.x + bar.width / 2, bar.y + bar.height / 2);
  await page.mouse.down();
  await page.mouse.move(bar.x + bar.width / 2, bar.y + 2, { steps: 4 });
  await page.mouse.up();
  await expect(inside).toContainText('Right answer: 1');
  await page.getByRole('group', { name: 'Steps', exact: true }).getByText('40').click();
  await expect(page.locator('.ex-column')).toHaveCount(40);
  await page.getByLabel(/^Weight w/).fill('1.2');
  await expect(page.locator('.ex-chain')).toContainText('38.338');
  await expect(page.locator('.ex-chain')).toContainText('exploding');
  expect(errors).toEqual([]);
});
