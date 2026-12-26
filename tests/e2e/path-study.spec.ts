import { test, expect } from '@playwright/test';
test('Path study lets a learner predict the next removal, paint and undo a wall', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(err.message));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text().slice(0, 160));
  });
  await page.goto('/en/explainers/search/?map=maze&step=30');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const cursor = page.locator('.pf-transport input');
  await expect(cursor).toHaveValue('30');
  const front = page.locator('.pf-queue button');
  const next = await front.first().locator('b').textContent();
  await page.getByRole('button', { name: 'Predict next' }).click();
  await front.first().click();
  await expect(page.locator('.pf-next [role=status]')).toContainText('priority');
  await front.filter({ hasText: next! }).click();
  await page.getByRole('button', { name: 'Visit it' }).click();
  await expect(cursor).toHaveValue('31');
  await expect(page.locator('.pf-selected h3')).toContainText('Row 11, column 5');
  await page.getByRole('button', { name: 'Build wall' }).click();
  await page.locator('.pf-manual summary').click();
  const walls = page.locator('.ex-map-grid use[href="#pf-brick"]');
  const initial = await walls.count();
  await page.locator('.pf-manual button').click();
  await expect(walls).toHaveCount(initial + 1);
  await page.getByRole('button', { name: 'Undo map edit' }).click();
  await expect(walls).toHaveCount(initial);
  await page.getByRole('button', { name: 'Redo map edit' }).click();
  await expect(walls).toHaveCount(initial + 1);
  await page.getByRole('button', { name: 'Back to start', exact: true }).click();
  await expect(cursor).toHaveValue('0');
  await page.locator('.pf-play').click();
  await expect.poll(async () => Number(await cursor.inputValue())).toBeGreaterThan(0);
  await page.locator('.pf-play').click();
  expect(errors).toEqual([]);
});
test('Path study preserves the maze, line of play and actual rollout on a phone', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 950 });
  await page.goto('/en/explainers/search/?map=mud&plan=ucs&step=3');
  await expect(page.locator('.pf-transport input')).toHaveValue('3');
  await page.locator('.pf-hide input').check();
  await expect(page.locator('.pf-steps')).toHaveCount(0);
  await expect(page.locator('.ex-board')).not.toContainText('wins');
  await page.locator('.pf-hide input').uncheck();
  await page.locator('.pf-steps input').press('End');
  await page.locator('.pf-trial input').press('Home');
  await expect(page.locator('.pf-trial')).toContainText('untried');
  const n = await page.locator('.pf-steps input').inputValue();
  const line = await page.locator('.pf-simulation .pf-nine').allTextContents();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.pf-transport input')).toHaveValue('3');
  await expect(page.locator('.pf-steps input')).toHaveValue(n);
  await expect(page.locator('.pf-trial input')).toHaveValue('1');
  expect(await page.locator('.pf-simulation .pf-nine').allTextContents()).toEqual(line);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
