import { test, expect } from '@playwright/test';
for (const lang of ['en', 'zh'] as const) {
  test('article math index, LaTeX, and source links in ' + lang, async ({ page }) => {
    const other = lang === 'en' ? 'zh' : 'en';
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', {
        value: {
          writeText: async (v: string) => {
            document.documentElement.dataset.copiedText = v;
          },
        },
        configurable: true,
      });
    });
    const copied = () => page.locator('html').getAttribute('data-copied-text');
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.goto(`/${lang}/wiki/softmax/`);
    await expect(page.locator('.article-prose .equation-paper')).toHaveCount(4);
    const opener = page.locator('[data-formula-open]');
    await expect(opener).toContainText('4');
    await opener.press('Enter');
    const list = page.locator('#formula-index');
    await expect(list).toBeVisible();
    const source = await page.locator('.article-prose .katex-display annotation').allTextContents();
    const all = source.map((s) => '$$\n' + s + '\n$$').join('\n\n');
    expect(await list.locator('annotation').allTextContents()).toEqual(source);
    await list.locator('[data-formula-all]').click();
    expect(await copied()).toBe(all);
    await page.setViewportSize({ width: 320, height: 800 });
    const long = list.locator('[data-formula-preview]').nth(2);
    await expect(long).toHaveAttribute('tabindex', '0');
    await long.press('ArrowRight');
    await expect.poll(() => long.evaluate((e) => e.scrollLeft)).toBeGreaterThan(0);
    await long.press('ArrowLeft');
    await expect.poll(() => long.evaluate((e) => e.scrollLeft)).toBe(0);
    await page.keyboard.press('Escape');
    await expect(list).toBeHidden();
    await expect(opener).toBeFocused();
    await opener.click();
    const link = list.locator('[data-formula-target]').nth(2);
    await link.press('Enter');
    await expect(page).toHaveURL(/#equation-3$/);
    await expect(list).toBeHidden();
    const line = page.locator('#equation-3');
    await expect(line).toBeFocused();
    await expect(line).toBeInViewport();
    await line.press('ArrowRight');
    await expect.poll(() => line.evaluate((e) => e.scrollLeft)).toBeGreaterThan(0);
    await line.press('ArrowLeft');
    await expect.poll(() => line.evaluate((e) => e.scrollLeft)).toBe(0);
    const sheet = page.locator('.equation-paper').nth(2);
    await expect(sheet.locator('.formula-hint')).toBeVisible();
    await sheet.locator('.equation-toggle').click();
    await expect(sheet.locator('code')).toHaveText(source[2]!);
    await sheet.locator('[data-copy-tex]').click();
    expect(await copied()).toEqual(source[2]);
    await sheet.locator('.formula-share').click();
    expect(await copied()).toBe(page.url());
    await page.keyboard.press('Escape');
    await expect(sheet.locator('.equation-toggle')).toBeFocused();
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp('/' + other + '/wiki/softmax/#equation-3$'));
    await expect(line).toBeInViewport();
    await expect(line.locator('annotation')).toHaveText(source[2]!);
    await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', { value: undefined }));
    await sheet.locator('.equation-toggle').click();
    await sheet.locator('.formula-share').click();
    await expect(sheet.locator('textarea')).toHaveValue(page.url());
    await expect(sheet.locator('textarea')).toBeFocused();
    await page.keyboard.press('Escape');
    await opener.click();
    await list.locator('[data-formula-all]').click();
    await expect(list.locator('textarea')).toHaveValue(all);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
      true,
    );
    await page.keyboard.press('Escape');
    await page.goto(`/${lang}/wiki/ai-origins/`);
    await expect(opener).toHaveCount(0);
    await expect(page.locator('.equation-paper')).toHaveCount(0);
  });
}
test('numbered mathematical targets work without scripts or clipboard access', async ({
  browser,
  baseURL,
}) => {
  const context = await browser.newContext({
    baseURL,
    javaScriptEnabled: false,
    viewport: { width: 390, height: 864 },
  });
  try {
    const page = await context.newPage();
    await page.goto('/en/wiki/transformer/#equation-2');
    await expect(page.locator('#equation-2')).toBeInViewport();
    await expect(page.locator('#equation-2 annotation')).toContainText('FFN');
    await page.locator('[data-formula-open]').press('Enter');
    await expect(page).toHaveURL(/#equation-1$/);
    await expect(page.locator('#equation-1')).toBeInViewport();
  } finally {
    await context.close();
  }
});
