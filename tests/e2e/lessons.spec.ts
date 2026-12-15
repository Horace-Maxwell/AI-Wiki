import { readdirSync } from 'node:fs';
import { expect, test } from '@playwright/test';

test('a beginner can train the one-knob model', async ({ page }) => {
  await page.goto('/zh/learn/');
  await page.getByRole('link', { name: /从第 1 课开始/ }).click();
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page.getByRole('button', { name: '让电脑自己拧' }).click();
  await expect(page.locator('.knob-score')).toContainText('1.6', { timeout: 15000 });
  await expect(page.locator('.knob-note')).not.toBeEmpty();
  await page.getByRole('button', { name: '40 杯' }).click();
  await expect(page.getByText('✓ 2 × 20 = 40。')).toBeVisible();
});

test('lesson code runs, explains errors and can be stopped', async ({ page }) => {
  test.slow();
  await page.goto('/en/learn/first-code/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const cells = page.locator('.pycell');
  await cells.nth(0).getByRole('button', { name: 'Run' }).click();
  await expect(cells.nth(0).locator('pre')).toHaveText('84\n', { timeout: 40000 });
  await cells.nth(3).getByRole('button', { name: 'Run' }).click();
  await expect(cells.nth(3).locator('.is-error')).toContainText('SyntaxError');
  await cells.nth(4).locator('textarea').fill('while True:\n    pass');
  await cells.nth(4).getByRole('button', { name: 'Run' }).click();
  await cells.nth(4).getByRole('button', { name: 'Stop' }).click();
  await expect(cells.nth(4).locator('pre')).toHaveText('Stopped.');
  await cells.nth(0).getByRole('button', { name: 'Run' }).click();
  await expect(cells.nth(0).locator('pre')).toHaveText('84\n', { timeout: 40000 });
});

for (const locale of ['zh', 'en'])
  test(`every ${locale} lesson loads cleanly on a phone`, async ({ page }) => {
    test.slow();
    const errors: string[] = [];
    page.on('console', (m) => m.type() === 'error' && errors.push(`${page.url()} ${m.text()}`));
    page.on('pageerror', (e) => errors.push(`${page.url()} ${e.message}`));
    await page.setViewportSize({ width: 375, height: 812 });
    for (const file of readdirSync(`src/content/lessons/${locale}`)) {
      await page.goto(`/${locale}/learn/${file.replace('.mdx', '')}/`);
      await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
      await expect(page.locator('.quiz').first()).toBeVisible();
      const extra = await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
      );
      expect(extra, page.url()).toBe(0);
    }
    expect(errors).toEqual([]);
  });

test('numpy lesson code runs from this site alone', async ({ page }) => {
  test.slow();
  const outside: string[] = [];
  page.on('request', (r) => {
    if (!/^(blob|data):/.test(r.url()) && !r.url().startsWith(new URL(page.url()).origin))
      outside.push(r.url());
  });
  await page.goto('/zh/learn/numpy/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const cell = page.locator('.pycell').first();
  outside.length = 0;
  await cell.getByRole('button', { name: '运行' }).click();
  await expect(cell.locator('pre')).toHaveText('[30 45 60 75 90]\n', { timeout: 60000 });
  expect(outside).toEqual([]);
});
