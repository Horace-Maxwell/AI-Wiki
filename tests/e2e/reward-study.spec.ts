import { test, expect } from '@playwright/test';
test('Reward study exposes the same Bellman sum as the selected action and supports pausing', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text().slice(0, 180));
  });
  await page.goto('/en/explainers/rewards/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const sum = page.locator('.rl-pick .rl-total strong');
  await expect(sum).toHaveText('3.568');
  await expect(page.locator('.rl-outcomes>div')).toHaveCount(3);
  await expect(page.locator('.rl-options input').first()).toBeEnabled();
  await page.locator('.rl-options input').first().press('Home');
  await expect(page.locator('.rl-outcomes>div')).toHaveCount(1);
  const left = page.locator('.rl-actions button').last();
  await left.click();
  await expect(page.locator('.rl-outcomes')).toContainText('Stay');
  await expect(sum).toHaveText((await left.locator('strong').textContent())!);
  const slider = page.locator('.rl-play input');
  await slider.press('Home');
  await expect(page.locator('.rl-actions')).toHaveCount(0);
  await page.getByRole('button', { name: 'Play', exact: true }).click();
  await expect.poll(async () => Number(await slider.inputValue())).toBeGreaterThan(0);
  await page.getByRole('button', { name: 'Pause', exact: true }).click();
  await slider.press('End');
  await expect(page.getByRole('button', { name: 'Next sweep' })).toBeDisabled();
  expect(errors).toEqual([]);
});
test('Reward study separates the sampled action, paired experiment and historical arm probabilities', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 960 });
  await page.goto('/en/explainers/rewards/?mode=sarsa&map=bridge');
  await page.getByRole('button', { name: '100 tries', exact: true }).click();
  await page.getByRole('button', { name: 'One step', exact: true }).click();
  await page.locator('.rl-play input').check();
  const values = page.locator('.rl-actions strong');
  const learned = await values.allTextContents();
  await page.locator('.rl-duel button').click();
  await expect(page.locator('.rl-duel tbody tr')).toHaveCount(6);
  expect(await values.allTextContents()).toEqual(learned);
  await page.getByRole('button', { name: 'Pull 100 times', exact: true }).click();
  await page.locator('.rl-hold input').press('Home');
  await expect(page.locator('.rl-hold .rl-total strong')).toHaveText('0.5');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.rl-play input[type=checkbox]')).toBeChecked();
  await expect(page.locator('.rl-hold input')).toHaveValue('0');
  expect(await values.allTextContents()).toEqual(learned);
  await expect(page.locator('.rl-same')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
