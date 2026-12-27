import { test, expect } from '@playwright/test';
test('Chance study keeps selected dots, an exact calculation and the prior distinct', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/chance/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const circles = page.locator('.ex-crowd circle');
  await expect(circles).toHaveCount(1000);
  await expect(page.locator('.lab-phases button').first()).toBeEnabled();
  await page.locator('.lab-phases button').first().press('End');
  await expect(page.locator('.ex-crowd circle[opacity="1"]')).toHaveCount(108);
  await expect(page.locator('.pr-cohort>p')).toHaveText(/108.*9/);
  await page.locator('.pr-check .knob-choice button').last().click();
  await expect(page.locator('.ex-crowd circle[opacity="1"]')).toHaveCount(892);
  const sliders = page.locator('.pr-check input');
  await sliders.nth(1).fill('1');
  await sliders.nth(2).fill('1');
  await expect(page.locator('.pr-result [role=status]')).toContainText('denominator is zero');
  await expect(page.locator('.ex-big-number')).toHaveCount(0);
  await page.getByRole('button', { name: 'Back to the start' }).click();
  await expect(page.locator('.ex-big-number')).toHaveText('8.3%');
  expect(errors).toEqual([]);
});
test('Chance study keeps evidence and the filtered worlds through a language change', async ({
  page,
}) => {
  await page.goto('/en/explainers/chance/?model=network');
  await expect(page.locator('.ex-causes button')).toHaveCount(4);
  await page.getByRole('button', { name: 'The street is wet too' }).click();
  await expect(page.locator('.pr-evidence li')).toHaveCount(2);
  await expect(page.locator('.pr-evidence li').last()).toContainText('−');
  const rows = page.locator('.ex-worlds tbody tr');
  await expect(rows).toHaveCount(16);
  await page.locator('.ex-tick input').check();
  await expect(rows).toHaveCount(4);
  await page.getByRole('button', { name: '20,000', exact: true }).click();
  const sample = await page.locator('.pr-sample i').getAttribute('style');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/zh\/explainers\/chance/);
  await expect(rows).toHaveCount(4);
  await expect(page.locator('.pr-sample i')).toHaveAttribute('style', sample!);
  await expect(page.locator('.pr-evidence li')).toHaveCount(2);
});
test('Chance study compares a day to an entire week on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 900 });
  await page.goto('/en/explainers/chance/?week=split');
  const odds = page.locator('.pr-sequences strong');
  await expect(odds).toHaveText(['12.26%', '17.94%']);
  const days = page.locator('.ex-days button');
  await days.nth(1).click();
  await expect(days.nth(1)).toHaveAttribute('aria-label', /nobody came/);
  await page.getByRole('button', { name: 'Find a disagreement' }).click();
  await expect(odds).toHaveText(['12.26%', '17.94%']);
  await page.locator('.pr-sequences button').last().click();
  await expect(page.getByRole('heading', { name: 'Day 7 worked out' })).toBeVisible();
  await page.getByRole('button', { name: 'Play week' }).click();
  await expect(days.first()).toHaveAttribute('data-day', 'true');
  await page.getByRole('button', { name: 'Pause week' }).click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBe(0);
});
