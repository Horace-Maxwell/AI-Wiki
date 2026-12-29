import { test, expect } from '@playwright/test';
import { chartRecipes } from '../../src/data/paper-chart-recipes';
import { readFileSync } from 'node:fs';

for (const lang of ['en', 'zh'] as const) {
  test(
    lang + ' rebuilds a table without losing edits when the comparison changes',
    async ({ page }) => {
      await page.setViewportSize({ width: lang === 'zh' ? 340 : 1220, height: 900 });
      const id = 'causal-diagrams-empirical-research';
      const url = `/${lang}/papers/${id}/?rows=3-4#research`;
      await page.goto(url);
      const panel = page.locator('#row-work');
      const chart = page.locator('.proof-plot');
      // No manual scroll. Following the URL must reveal and activate the requested chart.
      const title = chart.locator('figcaption h3').first();
      await expect(title).toBeInViewport();
      await expect(chart.locator('select').first()).toBeEnabled();
      await expect(chart.locator('select').first()).toHaveValue('2');
      await expect(chart.locator('select').nth(1)).toHaveValue('3');
      await expect(title).toBeInViewport();
      const summary = panel.locator(':scope > summary');
      await summary.focus();
      await page.keyboard.press('Enter');
      await expect(panel.locator('[data-row-index]:visible')).toHaveCount(2);
      await expect(panel.locator('[data-role="0"]')).toHaveAttribute('data-row-index', '2');
      await expect(panel.locator('[data-role="1"]')).toHaveAttribute('data-row-index', '3');
      const editor = panel.locator('.row-python');
      await editor.locator('summary').click();
      const area = editor.locator('textarea');
      const book = JSON.parse(readFileSync(`dist/${lang}/examples/papers/${id}.ipynb`, 'utf8'));
      const original: string = book.cells.find(
        (cell: { id: string }) => cell.id === 'evidence-pair',
      ).source;
      const code = original
        .replace(/reference_row = \d+/, 'reference_row = 3')
        .replace(/comparison_row = \d+/, 'comparison_row = 4');
      await expect(area).toHaveValue(code);
      const execute = editor.locator('.pycell-bar .is-main');
      const output = editor.locator('.pycell-out');
      await execute.click();
      await expect(output).toContainText('3 → 4 10 pp', { timeout: 60000 });
      await expect(output).toContainText("['58', '72', '60', '70']");
      const custom = code.replace('0.8, 0.2', '0.2, 0.2');
      expect(custom).not.toBe(code);
      await area.fill(custom);
      await chart.locator('select').nth(1).selectOption('2');
      await expect(panel.locator('[data-row-index]:visible')).toHaveCount(1);
      await expect(panel.locator('[data-role="2"]')).toHaveAttribute('data-row-index', '2');
      await summary.click();
      await summary.click();
      await expect(area).toHaveValue(custom);
      await execute.click();
      await expect(output).toContainText("['82', '72', '72', '82']", { timeout: 35000 });
      await expect(chart.locator('[data-gap-value]')).toHaveAttribute('data-gap-value', '0');
      await expect(panel.locator('.row-lines')).toContainText('58%');
      await editor.locator('summary').click();
      const toggle = panel.locator('.row-toggle');
      await toggle.click();
      await expect(panel.locator('[data-row-index]:visible')).toHaveCount(4);
      await chart.locator('.proof-reset').click();
      await expect(panel.locator('[data-role="0"]')).toHaveAttribute('data-row-index', '0');
      await toggle.click();
      await expect(panel.locator('[data-row-index]:visible')).toHaveCount(2);
      await editor.locator('summary').click();
      await expect(area).toHaveValue(custom);
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
      ).toBeTruthy();
    },
  );
}
test('a stale comparison opens the explanation and respects focus while a diagram loads', async ({
  page,
}) => {
  await page.setViewportSize({ width: 340, height: 900 });
  const route = '**/anim/backdoor-adjustment/backdoor-valid-and-invalid-sets.json';
  let release!: () => void;
  const gate = new Promise<void>((done) => {
    release = done;
  });
  await page.route(route, async (request) => {
    await gate;
    await request.continue();
  });
  const summary = page.locator('#row-work > summary');
  try {
    await page.goto('/zh/papers/causal-diagrams-empirical-research/?rows=3-999#research');
    await expect(page.locator('#research-question')).toBeInViewport();
    // Move focus as an assistive reader can, without sending a pointer or key event.
    await summary.focus();
    await expect(summary).toBeFocused();
    await expect(summary).toBeInViewport();
  } finally {
    release();
  }
  await expect(page.locator('#diagram')).toHaveClass(/anim-live/);
  await page.evaluate(
    () =>
      new Promise<void>((done) => {
        requestAnimationFrame(() => requestAnimationFrame(() => done()));
      }),
  );
  await expect(summary).toBeFocused();
  await expect(summary).toBeInViewport();
});

test.describe('calculation fallback', () => {
  test.use({ javaScriptEnabled: false, viewport: { width: 320, height: 780 } });
  test('the unhydrated chart carries every substitution and its original program', async ({
    page,
  }) => {
    const id = 'maximum-likelihood-incomplete-data-em';
    await page.goto('/zh/papers/' + id + '/#row-work');
    const work = page.locator('#row-work');
    if (!(await work.evaluate((el) => (el as HTMLDetailsElement).open)))
      await work.locator(':scope > summary').click();
    await expect(work.locator('[data-row-index]:visible')).toHaveCount(
      chartRecipes[id]!.math.length,
    );
    await expect(work.locator('.row-toggle')).toBeHidden();
    await work.locator('.row-python summary').click();
    await expect(work.locator('.row-python pre')).toContainText(chartRecipes[id]!.code);
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
    ).toBeTruthy();
  });
});
