import { expect, test } from '@playwright/test';

test('a daily miss, its contribution to MSE, and an exact match follow the chosen day', async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 884 });
  await page.goto('/en/#explore');
  await expect(page.locator('astro-island[ssr]:has(.stand)')).toHaveCount(0);
  await page.locator('.stand-help summary').click();
  const lines = page.locator('.stand-help .worked-math');
  await expect(lines).toHaveCount(3);
  await expect(lines.nth(0).locator('annotation').last()).toHaveText('(62-55)^2=49');
  await expect(lines.nth(1).locator('annotation').last()).toHaveText(String.raw`\dfrac{195}5=39`);
  const day = page.locator('.stand-days input').nth(2);
  await day.press('ArrowLeft');
  await expect(lines.first().locator('annotation').last()).toHaveText('(43-42)^2=1');
  await page.locator('.stand-sliders input').last().press('ArrowRight');
  await expect(lines.first().locator('annotation').last()).toHaveText('(43-43)^2=0');
  await expect(page.locator('.stand-help p[aria-live]')).toContainText('exact hit');
  await page.locator('.stand-sliders button').click();
  await expect(lines.nth(1).locator('annotation').last()).toHaveText(String.raw`\dfrac{195}5=39`);
});

test('source follows an enlarged equation and Escape closes only the active level', async ({
  page,
}) => {
  await page.goto('/zh/study/backprop/?frame=4&value=-0.1');
  await expect(page.locator('.trace-board')).toHaveAttribute('data-phase', '3');
  await page.getByRole('button', { name: '放大图解' }).click();
  const sheet = page.locator('dialog.trace-full');
  const source = sheet.locator('.worked-head button');
  await source.click();
  await expect(sheet.locator('.worked-source code')).toContainText('g_w=0');
  await sheet.locator('#expanded-knob').press('End');
  await expect(sheet.locator('.worked-source code')).toContainText(String.raw`\partial_w L`);
  await source.press('Escape');
  await expect(sheet).toBeVisible();
  await expect(source).toBeFocused();
  await expect(source).toHaveAttribute('aria-expanded', 'false');
  await source.press('Escape');
  await expect(sheet).toBeHidden();
  await expect(page.locator('#example-knob')).toHaveValue('2');
});
