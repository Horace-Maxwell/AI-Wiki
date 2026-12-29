import { expect, test } from '@playwright/test';
import tasks from '../../src/data/paper-chart-questions.json' with { type: 'json' };

for (const lang of ['en', 'zh'] as const) {
  test(
    lang + ' keeps a worked exercise fixed while the reader changes chart rows',
    async ({ page }) => {
      await page.setViewportSize({ width: lang === 'zh' ? 320 : 1360, height: 884 });
      await page.emulateMedia({
        reducedMotion: 'reduce',
        colorScheme: lang === 'en' ? 'dark' : 'light',
      });
      const task = tasks.mamba;
      await page.goto('/' + lang + '/papers/mamba/#compare-task');
      const box = page.locator('#compare-task');
      const load = box.locator('.trial-load');
      const selectors = page.locator('.comparison-controls select');
      const measure = page.locator('[data-gap-value]');
      await expect(load).toBeEnabled();
      await expect(box).toHaveJSProperty('open', true);
      await expect(box.locator('.trial-question')).toHaveText(task.ask[lang]);
      await expect(measure).toHaveAttribute('data-gap-value', '4.5');
      await expect(load).toHaveAttribute('data-current', 'false');
      await box.locator('.trial-answer summary').press('Enter');
      await expect(box.locator('.trial-equation annotation')).toHaveText('63.3-59.1=4.2');
      await expect(box.locator('.trial-answer p')).toHaveText(task.why[lang]);
      await load.press('Enter');
      await expect(selectors.first()).toBeFocused();
      await expect(load).toHaveAttribute('data-current', 'true');
      await expect(measure).toHaveAttribute('data-gap-value', '4.2');
      await expect(page).toHaveURL(/rows=3-4#research$/);
      await page.locator('.comparison-controls button').press('Space');
      await expect(measure).toHaveAttribute('data-gap-value', '-4.2');
      await expect(load).toHaveAttribute('data-current', 'false');
      await expect(box.locator('.trial-equation annotation')).toHaveText('63.3-59.1=4.2');
      await page.locator('.proof-reset').click();
      await expect(measure).toHaveAttribute('data-gap-value', '4.5');
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth - innerWidth),
      ).toBeLessThanOrEqual(1);
    },
  );
  test(
    lang + ' exposes the chart question and math without JavaScript',
    async ({ browser, baseURL }) => {
      const plain = await browser.newPage({
        javaScriptEnabled: false,
        baseURL,
        viewport: { width: 350, height: 820 },
      });
      try {
        await plain.goto('/' + lang + '/papers/attention-all-you-need/#compare-task');
        const task = plain.locator('#compare-task');
        await task.locator(':scope > summary').press('Enter');
        await task.locator('.trial-answer summary').press('Enter');
        await expect(task.locator('.trial-equation annotation')).toHaveText('25.8-25.8=0.0');
        await expect(task.locator('.trial-answer p')).toBeVisible();
        await expect(task.locator('.trial-answer p')).toContainText('512');
        await expect(task.locator('.trial-load')).toBeDisabled();
      } finally {
        await plain.close();
      }
    },
  );
}
