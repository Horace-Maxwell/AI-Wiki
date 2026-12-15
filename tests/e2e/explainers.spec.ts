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
