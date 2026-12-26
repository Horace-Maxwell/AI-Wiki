import { test, expect } from '@playwright/test';
test('Boundary study shares dots between four models and holds a new sample apart', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(err.message));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text().slice(0, 220));
  });
  await page.goto('/en/explainers/classic/?layout=ring&method=tree');
  const score = page.locator('.ml-score').first(),
    buttons = page.locator('.ml-methods button');
  await expect(score).toContainText('Blue in this leaf');
  await expect(buttons.locator('strong')).toHaveText(['16 / 30', '29 / 30', '27 / 30', '18 / 30']);
  await page.getByRole('button', { name: 'Inspect next miss' }).click();
  const before = await page.locator('.ml-focus').textContent();
  await expect(page.locator('.ml-errors [role=status]')).toContainText('True colour');
  await page.getByRole('button', { name: 'Inspect next miss' }).click();
  expect(await page.locator('.ml-focus').textContent()).not.toEqual(before);
  await page.locator('.ml-fresh button').click();
  await expect(page.locator('.ml-result tbody tr')).toHaveCount(4);
  const sample = await page.locator('.ml-result').textContent();
  await buttons.nth(3).click();
  await expect(score).toContainText('Signed SVM score');
  await expect(score).not.toContainText('%');
  expect(await page.locator('.ml-result').textContent()).toBe(sample);
  await page.getByRole('button', { name: 'Curved' }).click();
  await expect(page.locator('.ml-result')).toHaveCount(0);
  await page.locator('.ml-fresh button').click();
  await expect(page.locator('.ml-result')).toContainText('Sample 2');
  expect(errors).toEqual([]);
});
test('Boundary study on a phone preserves a fresh test and a partial PCA projection', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 850 });
  await page.goto('/en/explainers/classic/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page.locator('.ml-fresh button').click();
  const first = await page.locator('.ml-result tr').nth(1).locator('td').last().textContent();
  const seek = page.getByRole('slider', { name: 'Clustering step' });
  await seek.press('End');
  await expect(page.locator('.ml-groups span')).toHaveCount(2);
  await seek.press('Home');
  await expect(page.locator('.ml-groups span')).toHaveCount(0);
  await page.getByRole('button', { name: /Find the main direction/ }).click();
  await page.getByRole('button', { name: 'Play projection' }).click();
  await expect
    .poll(() => page.locator('.ex-bare input[type=range]').inputValue().then(Number))
    .toBeGreaterThan(0);
  await page.getByRole('button', { name: 'Pause projection' }).click();
  const p = page.locator('.ex-bare input[type=range]');
  await p.press('End');
  await p.press('ArrowLeft');
  await expect(p).toHaveValue('99');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.ex-bare input[type=range]')).toHaveValue('99');
  await expect(page.locator('.ml-result tr').nth(1).locator('td').last()).toHaveText(first!);
  await page.locator('.ex-bare input[type=checkbox]').check();
  await expect(page.locator('.ex-bare input[type=range]')).toHaveValue('100');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
