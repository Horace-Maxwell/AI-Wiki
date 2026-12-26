import { test, expect } from '@playwright/test';
import { research } from '../../src/data/research';
import { contrast } from '../../src/lib/research-comparison';

test('the paper index filters deep reads and preserves a query on reload', async ({ page }) => {
  await page.goto('/en/papers/');
  await page.locator('#reviews-only').check();
  await expect(page.locator('.paper-shelf li:visible')).toHaveCount(research.length);
  await page.getByLabel('Find a paper').fill('Attention Is All You Need');
  await expect(page.locator('.paper-shelf li:visible')).toHaveCount(1);
  await page.reload();
  await expect(page.locator('#reviews-only')).toBeChecked();
  await expect(page.locator('#paper-query')).toHaveValue('Attention Is All You Need');
  await page.locator('.paper-shelf li:visible .jump-review').click();
  await expect(page).toHaveURL(/attention-all-you-need\/#research$/);
  await expect(page.locator('#research-question')).toBeInViewport();
});

test('a comparison survives language change, manual copy and reset', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.addInitScript(() =>
    Object.defineProperty(navigator, 'clipboard', { value: undefined }),
  );
  await page.goto('/en/papers/attention-all-you-need/#research');
  const pending = page.locator('astro-island[ssr]:has(.proof-plot)');
  await expect(pending).toHaveCount(0);
  await page.getByRole('button', { name: 'Magnify differences' }).click();
  await page.getByLabel('Reference row').selectOption('4');
  await page.getByLabel('Comparison row').selectOption('0');
  await expect(page.locator('[data-gap-value]')).toHaveText('−0.5');
  await page.locator('.proof-copy').click();
  await expect(page.locator('.proof-manual input')).toHaveValue(/rows=5-1&scale=dots#research$/);
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(
    /\/zh\/papers\/attention-all-you-need\/\?rows=5-1&scale=dots#research/,
  );
  await expect(page.getByLabel('基准项')).toHaveValue('4');
  await expect(page.locator('.proof-plot')).toHaveAttribute('data-zoom', 'true');
  await page.getByRole('button', { name: '交换两行' }).press('Enter');
  await expect(page.locator('[data-gap-value]')).toHaveText('+0.5');
  await page.locator('.proof-bars button').nth(0).click();
  await expect(page.locator('[data-gap-value]')).toHaveText('0.0');
  await page.getByRole('button', { name: '重置图表' }).click();
  await expect(page.locator('.proof-plot')).toHaveAttribute('data-zoom', 'false');
  await expect(page.locator('[data-gap-value]')).toHaveText('+0.9');
  await expect(page).toHaveURL(/attention-all-you-need\/#research$/);
  await page.locator('.paper-nav a[href="#paper-questions"]').press('Enter');
  await page.locator('.proof-questions summary').first().press('Space');
  await expect(page.locator('.proof-questions p').first()).toBeVisible();
  await page.locator('a[href="#notebook"]').click();
  await expect(page.locator('#note-text')).toBeVisible();
});

for (const locale of ['en', 'zh'] as const)
  test(
    locale +
      ' all evidence charts measure the two selected values and leave their headings visible',
    async ({ page }) => {
      test.setTimeout(105000);
      await page.emulateMedia({
        reducedMotion: 'reduce',
        colorScheme: locale === 'zh' ? 'dark' : 'light',
      });
      const errors: string[] = [];
      page.on('pageerror', (e) => errors.push(e.message));
      for (const [i, r] of research.entries()) {
        await page.setViewportSize({
          width: [320, 390, 545, 768, 1090, 1536][i % 6]!,
          height: 900,
        });
        await page.goto(`/${locale}/papers/${r.id}/#research`);
        await expect(page.locator('#research-question')).toBeInViewport();
        await expect(page.locator('#research-question')).toHaveText(r.question[locale]);
        const figure = page.locator('.proof-plot');
        await figure.evaluate((el) => el.scrollIntoView({ behavior: 'instant', block: 'center' }));
        await expect(page.locator('astro-island[ssr]:has(.proof-plot)')).toHaveCount(0);
        await expect(figure).toHaveAttribute('data-kind', r.comparison.kind);
        await expect(figure.locator('.proof-bars button')).toHaveCount(r.comparison.rows.length);
        const delta = contrast(r.comparison, ...r.comparison.pair);
        await expect(figure.locator('[data-gap-value]')).toHaveAttribute(
          'data-gap-value',
          String(delta),
        );
        await figure.locator('.comparison-controls button').click();
        await expect(figure.locator('[data-gap-value]')).toHaveAttribute(
          'data-gap-value',
          String(-delta),
        );
        await expect(page.locator('#paper-questions details')).toHaveCount(r.checks.length);
        await expect(page.locator('#research .katex math')).toHaveCount(1);
        const spill = await page.evaluate(() =>
          [
            document.documentElement,
            ...document.querySelectorAll(
              '.proof-plot,.proof-bars,.paper-nav,.paper-nav a,.proof-questions summary',
            ),
          ]
            .filter((e) => e.scrollWidth > e.clientWidth + 1)
            .map((e) => e.className),
        );
        expect(spill, r.id).toEqual([]);
      }
      expect(errors).toEqual([]);
    },
  );
