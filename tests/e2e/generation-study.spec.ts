import { test, expect } from '@playwright/test';
test('Generation study scrubs reverse time, recomputes exact noise and freezes on a dot', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text().slice(0, 120));
  });
  await page.goto('/en/explainers/generate/?sampler=ddpm&t=1');
  await expect(page.locator('.gn-config input[type=checkbox]')).toBeChecked();
  await page.locator('.gn-equation summary').click();
  await expect(page.locator('.gn-equation')).toContainText('zero weight');
  await page.getByRole('button', { name: 'Next frame' }).click();
  await expect(page.locator('.gn-transport input')).toHaveValue('0');
  await expect(page.locator('.gn-guess')).toHaveCount(0);
  await page.locator('.gn-strip button').first().click();
  await expect(page.locator('.gn-transport input')).toHaveValue('40');
  await page.locator('.gn-play').click();
  await expect
    .poll(async () => Number(await page.locator('.gn-transport input').inputValue()))
    .toBeLessThan(40);
  await page.locator('.gn-board .ex-plane').click();
  await expect(page.locator('.gn-play')).toHaveAccessibleName('Play');
  await page.locator('.gn-key button').click();
  await expect(page.locator('.gn-board')).toHaveAttribute('data-zoom', 'true');
  await page.getByRole('button', { name: 'Add noise' }).click();
  await expect(page.locator('.gn-strip button').first()).toHaveText('t = 0');
  expect(errors).toEqual([]);
});
test('Generation study carries a trained GAN and a decoded interpolation across languages', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 930 });
  await page.goto('/en/explainers/generate/?model=gan');
  const ten = page.getByRole('button', { name: '10 rounds' });
  await ten.click();
  const fake = await page.locator('.gn-route strong').nth(1).textContent();
  await page.locator('.gn-toolbar .ex-steps button').nth(2).click();
  await page.locator('.gn-panels button').nth(3).click();
  await page.locator('.ex-vae input[type=checkbox]').check();
  const diff = await page.locator('.gn-diff b').textContent();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.gn-diff b')).toHaveText(diff!);
  await expect(page.locator('.gn-journey input')).toHaveValue('75');
  await page.locator('.gn-toolbar .ex-steps button').nth(1).click();
  await expect(page.locator('.gn-route strong').nth(1)).toHaveText(fake!);
  await expect(page.locator('.gn-tally b').first()).toHaveText('10');
  await page.locator('.gn-same').click();
  await expect(page.locator('.gn-tally b').first()).toHaveText('0');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
