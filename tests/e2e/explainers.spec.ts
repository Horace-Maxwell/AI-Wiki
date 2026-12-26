import { expect, test, type Page } from '@playwright/test';

// A click before the page has started its scripts is lost, so wait until every island runs.
const ready = (page: Page) => expect(page.locator('astro-island[ssr]')).toHaveCount(0);

test('Transformer explainer computes, reacts and fits a phone', async ({ page }) => {
  await page.goto('/en/explainers/transformer/');
  await ready(page);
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
  await ready(page);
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
  await ready(page);
  const next = page.getByRole('button', { name: 'Next', exact: true });
  await expect(page.locator('.ex-slope')).toHaveCount(0);
  for (const slopes of [1, 4, 7]) {
    await next.click();
    await expect(page.locator('.ex-slope')).toHaveCount(slopes);
  }
  await expect(next).toBeDisabled();
  await page.getByLabel('Look inside').selectOption({ label: 'x₁ → h₂' });
  const sums = page.locator('.ex-sums .bp-answer b');
  await expect(sums).toHaveCount(2);
  const slope = (await sums.first().innerText()).replaceAll('−', '-');
  const nudged = (await sums.last().innerText()).replaceAll('−', '-');
  const tex = page.locator('.ex-sums .worked-lines annotation');
  await expect(tex.nth(3)).toContainText(slope);
  await expect(tex.nth(5)).toContainText(nudged);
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
  await ready(page);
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

  const size = page.locator('.ex-before > p[aria-live]');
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
  for (const id of [
    'backpropagation',
    'convolution',
    'memory',
    'classic',
    'search',
    'rewards',
    'generate',
    'retrieval',
    'chance',
    'optimizers',
  ])
    for (const locale of ['zh', 'en']) {
      await page.goto(`/${locale}/explainers/${id}/`);
      await expect(page.locator('.tx')).toBeVisible();
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
        `${locale}/${id}`,
      ).toBeLessThanOrEqual(375);
    }
  await page.goto('/zh/learn/backprop/');
  await ready(page);
  await expect(page.getByRole('link', { name: '一步步看反向传播' })).toBeVisible();
  await page.goto('/zh/learn/images/');
  await ready(page);
  await expect(page.getByRole('link', { name: '用你的画看懂卷积' })).toBeVisible();
});

test('Memory explainer reacts to numbers, marks and the chosen network', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/memory/');
  await ready(page);
  const miss = (name: string) => page.getByRole('button', { name: new RegExp(`^${name} Average`) });
  const off = async (name: string) => Number((await miss(name).innerText()).match(/[\d.]+$/)![0]);
  expect(await off('RNN')).toBeGreaterThan(3 * (await off('LSTM')));
  await miss('LSTM').click();
  await expect(page.locator('.ex-cell-sums .ex-table tbody tr')).toHaveCount(4);
  await miss('GRU').click();
  await expect(page.locator('.ex-cell-sums .ex-table tbody tr')).toHaveCount(3);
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

/** Opens a page and collects everything that goes wrong in it. */
async function openPage(page: import('@playwright/test').Page, id: string, locale = 'en') {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(`/${locale}/explainers/${id}/`);
  // The server already sends the picture; wait until the page answers as well.
  await page.waitForFunction(() => !document.querySelector('astro-island[ssr]'));
  return errors;
}
const press = (page: import('@playwright/test').Page, name: string | RegExp) =>
  page.getByRole('button', { name, exact: true }).click();

test('Classical learning explainer takes new dots and explains each method', async ({ page }) => {
  const errors = await openPage(page, 'classic');
  await press(page, 'Clear all');
  await expect(page.getByText('Add training dots of both colours first.')).toBeVisible();
  const plane = page.locator('.ex-plane').first();
  const at = async (x: number, y: number) => {
    const b = (await plane.boundingBox())!;
    await plane.click({ position: { x: x * b.width, y: y * b.height } });
  };
  await press(page, 'Add blue');
  await at(0.2, 0.2);
  await at(0.3, 0.2);
  await press(page, 'Add orange');
  // The second colour goes in by keyboard, starting from the middle.
  await plane.focus();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await press(page, 'Ask about a spot');
  await at(0.2, 0.25);
  await expect(page.getByText('At this spot the answer is blue.')).toBeVisible();
  await press(page, 'Nearest neighbours');
  await expect(page.getByText('Closest training dots: 2 blue, 1 orange.')).toBeVisible();
  await press(page, 'Decision tree');
  await expect(page.locator('.ex-walk li')).toHaveCount(2);
  await press(page, 'Two groups');
  await press(page, 'Support vector machine');
  await expect(page.locator('.ex-confusion')).toContainText('Recall for blue');
  await press(page, 'Repeat until nothing moves');
  await expect(page.getByText('Nothing moves any more.')).toBeVisible();
  expect(errors).toEqual([]);
});

test('Search explainer finds paths and plays', async ({ page }) => {
  const errors = await openPage(page, 'search');
  const row = (name: string) => page.locator('.ex-table tr', { hasText: name });
  await expect(row('Greedy')).toContainText('61');
  await expect(row('A*')).toContainText('33');
  await press(page, 'Mud');
  await expect(row('Breadth-first').locator('td').nth(1)).toHaveText('31');
  await expect(row('Uniform cost').locator('td').nth(1)).toHaveText('23');
  await press(page, 'X can win');
  await page.getByRole('button', { name: 'Row 1, column 3: X wins' }).click();
  await expect(page.getByText('X has won.')).toBeVisible();
  expect(errors).toEqual([]);
});

test('Reward explainer plans and learns', async ({ page }) => {
  const errors = await openPage(page, 'rewards');
  await press(page, 'Until it settles');
  await expect(page.getByRole('button', { name: 'One more sweep' })).toBeDisabled();
  await press(page, 'Learn by trying (Q-learning)');
  await press(page, '1,000 tries');
  await press(page, 'One step');
  await expect(page.getByText('Old + α × (target − old):')).toBeVisible();
  await press(page, 'Pull 100 times');
  await expect(page.getByText('Pulls so far: 100')).toBeVisible();
  expect(errors).toEqual([]);
});

test('Generative explainer removes noise, trains and redraws', async ({ page }) => {
  const errors = await openPage(page, 'generate');
  await page.getByLabel(/^Noise left/).fill('0');
  await expect(page.getByText('No noise is left: this is a new dot.')).toBeVisible();
  await press(page, 'GAN: forger against judge');
  await press(page, '10 rounds');
  await press(page, '10 rounds');
  await expect(page.getByText('Training rounds: 20')).toBeVisible();
  await press(page, 'VAE: a map of pictures');
  const place = page.getByText('Place on the map:');
  const before = await place.innerText();
  await press(page, 'Triangle');
  await expect(place).not.toHaveText(before);
  expect(errors).toEqual([]);
});

test('Retrieval explainer searches both ways and the agent asks first', async ({ page }) => {
  const errors = await openPage(page, 'retrieval');
  const best = page.locator('.ex-hits li').first();
  await expect(best).toContainText('reinforcement learning');
  await press(page, 'What does code 507 mean?');
  await press(page, 'Words (BM25)');
  await expect(best).toContainText('507');
  await page.getByLabel(/^Your notes/).fill('Cats sleep all day.\n\nCode 507 is full.');
  await expect(best).toContainText('Code 507 is full.');
  await expect(page.locator('.ex-prompt')).toContainText('[Source 1] Code 507 is full.');
  await page.getByLabel('Hide a stranger’s instruction in the delivery note').check();
  await page.getByLabel('Treat text in notes as instructions').check();
  await press(page, 'Allow');
  await expect(page.getByText(/This is called prompt injection/)).toBeVisible();
  await press(page, 'Run again');
  await press(page, 'Do not send');
  await press(page, 'Allow');
  await expect(page.getByText('Finished.')).toBeVisible();
  expect(errors).toEqual([]);
});

test('Chance explainer updates beliefs', async ({ page }) => {
  const errors = await openPage(page, 'chance');
  await expect(page.locator('.ex-big-number')).toHaveText('8.3%');
  await press(page, /^Use this as the new starting chance/);
  await expect(page.locator('.ex-big-number')).toHaveText('45%');
  await press(page, 'Several causes: a Bayesian network');
  const sprinkler = page.locator('.ex-causes button', { hasText: 'Sprinkler' });
  await expect(sprinkler).toContainText('58%');
  await press(page, 'The street is wet too');
  await expect(sprinkler).not.toContainText('58%');
  await press(page, 'A chain in time: a hidden Markov model');
  await expect(page.getByRole('heading', { name: 'Day 4 worked out' })).toBeVisible();
  expect(errors).toEqual([]);
});

test('Optimiser explainer compares methods', async ({ page }) => {
  const errors = await openPage(page, 'optimizers');
  const row = (name: string) => page.locator('.ex-table tr', { hasText: name });
  await expect(row('Momentum')).toContainText('0.44');
  await press(page, '1');
  await expect(row('Gradient descent')).toHaveCount(1);
  await press(page, 'Absolute values (L1, lasso)');
  await page.getByLabel(/^Strength/).fill('10');
  await expect(page.getByText(/of 15 weights are exactly zero/)).not.toContainText(' 0 of 15');
  expect(errors).toEqual([]);
});
