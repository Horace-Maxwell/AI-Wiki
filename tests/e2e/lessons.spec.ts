import { readdirSync } from 'node:fs';
import { expect, test } from '@playwright/test';

test('a beginner can train the one-knob model', async ({ page }) => {
  await page.goto('/zh/learn/');
  await page.getByRole('link', { name: /从第 1 课开始/ }).click();
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const run = page.getByRole('button', { name: '让电脑自己拧' });
  await run.click();
  await expect(page.locator('.knob-score')).not.toContainText('20.4');
  // Reading a neighboring window while this tab is still visible should
  // leave an explicitly started run alone.
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  await expect(page.locator('.knob-score')).toContainText('1.6', { timeout: 15000 });
  await expect(page.locator('.knob-note')).not.toBeEmpty();
  await page.getByRole('button', { name: '40 杯' }).click();
  const feedback = page.locator('#check-what-ai-does-1 .wc-explain');
  await expect(feedback).toHaveAttribute('data-outcome', 'solved');
  await expect(feedback.locator('strong')).toHaveText('答对了');
  await expect(feedback.locator('p')).toHaveText('2 × 20 = 40。');
  await expect(feedback).toBeVisible();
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

test('a reader can watch code line by line, also after changing it', async ({ page }) => {
  test.slow();
  await page.goto('/en/learn/variables/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const cell = page.locator('.pycell').first();
  const next = cell.getByRole('button', { name: 'Next line' });
  for (let i = 0; i < 3; i++) await next.click();
  await expect(cell.locator('.step-tell')).toContainText('Put 84 into cups.');
  await expect(cell.locator('.step-tell')).toContainText('cups = 3 * 28');
  await expect(cell.locator('.step-code .is-on')).toHaveText('cups = knob * temperature');
  await cell
    .locator('textarea')
    .fill('def double(x):\n    return x * 2\nprint(double(5))\nprint(y)');
  await expect(cell.locator('.step')).toHaveCount(0);
  await cell.getByRole('button', { name: 'Watch line by line' }).click();
  await expect(cell.locator('.step')).toBeVisible({ timeout: 60000 });
  await next.click();
  await next.click();
  await expect(cell.locator('.is-inner')).toContainText('Inside double');
  for (let i = 0; i < 3; i++) await next.click();
  await expect(cell.locator('.step-screen pre')).toHaveText('10');
  await expect(cell.locator('.step-tell')).toContainText("NameError: name 'y' is not defined");
});

test('lesson code keeps its four-space indents', async ({ page }) => {
  await page.goto('/zh/learn/functions/');
  await expect(page.locator('.pycell textarea').first()).toHaveValue(/\n {4}return knob/);
});

test('pictures in the code lessons answer the reader', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  const open = async (id: string) => {
    await page.goto(`/en/learn/${id}/`);
    await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
    return page.locator('.knob').first();
  };
  const press = (name: string) => page.getByRole('button', { name, exact: true }).first().click();
  const first = await open('first-code');
  await press('With quotation marks');
  await expect(first.locator('.is-screen b')).toHaveText('3 * 28');
  const lists = await open('lists');
  await press('sold[5]');
  await expect(lists).toContainText('Error: there is no position 5');
  await press('sold.append(84)');
  await expect(lists.locator('.shelf-mean annotation')).toHaveText(
    String.raw`\bar x=\dfrac{386}{6}\approx 64.33`,
  );
  const loops = await open('loops');
  await press('total = 0 inside the loop');
  for (let i = 0; i < 5; i++) await press('One more turn');
  await expect(loops).toContainText('only the last day is left');
  const words = await open('counting-words');
  await press('Count what follows “the”');
  await press('Count them all');
  await expect(words.locator('tbody tr')).toHaveCount(2);
  const numpy = await open('numpy');
  await expect(numpy.locator('.array-mean annotation')).toHaveText(
    String.raw`\dfrac{2+2+2+1+1}{5}=\dfrac{8}{5}=1.6`,
  );
  expect(errors).toEqual([]);
});
