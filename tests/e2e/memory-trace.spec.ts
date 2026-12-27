import { expect, test } from '@playwright/test';
test('LSTM output gate intervention changes h but leaves that cell untouched', async ({ page }) => {
  const errors: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text().slice(0, 120));
  });
  page.on('pageerror', (m) => errors.push(m.message));
  await page.goto('/en/explainers/memory/?net=lstm&step=10&length=20');
  await expect(page.locator('.rec-step h2')).toContainText('Step 10 · LSTM');
  await page.locator('.rec-edit .knob-choice').getByText('Output', { exact: true }).click();
  await page.getByRole('button', { name: 'Force 0', exact: true }).click();
  const grid = page.locator('.rec-comparison tbody tr');
  await expect(grid.nth(0).locator('[data-changed]')).toHaveAttribute('data-changed', 'false');
  await expect(grid.nth(1).locator('td').last()).toHaveText('0');
  await expect(grid.nth(3).locator('[data-changed]')).toHaveAttribute('data-changed', 'true');
  await page.getByRole('button', { name: /^Restore / }).click();
  await expect(page.locator('.rec-edit td[data-changed=true]')).toHaveCount(0);
  await page.locator('.rec-trace header button').click();
  await expect(page.locator('.rec-sens-grid output')).toHaveCount(20);
  await expect(page.locator('.rec-sens-grid output').nth(8)).toHaveText('0');
  await page.getByRole('button', { name: 'Show gates' }).click();
  await expect(page.locator('.rec-rowname')).toHaveCount(8);
  await page.locator('.rec-player input').press('Home');
  await expect(page.locator('.rec-gradient b').first()).toHaveText('1');
  await page.getByRole('button', { name: 'Play sequence' }).click();
  await expect(page.locator('.rec-step h2')).toContainText('Step 2');
  await page.getByRole('button', { name: 'Pause sequence' }).click();
  await expect(page.locator('.rec-player input')).toHaveValue('2');
  expect(errors).toEqual([]);
});
test('All 40 steps remain selectable on a phone and retain a custom mark in Chinese', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 910 });
  await page.goto('/en/explainers/memory/?net=gru&step=1&length=40&unit=2');
  const seek = page.getByRole('slider', { name: 'Position in sequence' });
  await expect(page.locator('.ex-column')).toHaveCount(40);
  await expect(seek).toBeEnabled();
  await seek.press('End');
  await expect(page.locator('.rec-step h2')).toHaveText('Step 40 · GRU');
  await expect(page.locator('.ex-column').last()).toBeVisible();
  await page.locator('.rec-here button').click();
  await page.getByLabel(/^Number at this step/).fill('-0.65');
  await expect(page.locator('.rec-answer b').first()).toHaveText('−0.65');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.rec-step h2')).toContainText('40 步');
  await expect(page.locator('.rec-step b')).toContainText('2');
  await expect(page.locator('.rec-answer b').first()).toHaveText('−0.65');
  await expect(page.locator('.rec-here button')).toHaveAttribute('aria-pressed', 'true');
  await page.locator('.rec-edit .tx-examples button').nth(1).click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
