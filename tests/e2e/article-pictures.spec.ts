import { expect, test } from '@playwright/test';

// Articles with a stepped picture: the saved image is there without scripts, and
// with scripts the player takes its place and can be stepped in both languages.
const topics = ['hyperparameter-search', 'mixed-precision', 'label-smoothing', 'resnet', 'lstm', 'beam-search'];

for (const lang of ['en', 'zh']) {
  test(`stepped article pictures load and step (${lang})`, async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const topic of topics) {
      await page.goto(`/${lang}/wiki/${topic}/`);
      const figure = page.locator('.article-prose figure[data-anim]').first();
      await figure.scrollIntoViewIfNeeded();
      await expect(figure).toHaveClass(/anim-live/);
      await expect(figure.locator('svg').first()).toBeVisible();
      await expect(figure.locator('.anim-title')).not.toBeEmpty();
      await expect(figure.locator('button').first()).toBeVisible();
    }
    expect(errors).toEqual([]);
  });

  test(`stepped article pictures fall back to a saved image (${lang})`, async ({ browser }) => {
    const context = await browser.newContext({ javaScriptEnabled: false });
    const page = await context.newPage();
    for (const topic of topics) {
      const response = await page.goto(`/${lang}/wiki/${topic}/`);
      expect(response?.ok()).toBe(true);
      const img = page.locator('.article-prose figure[data-anim] img').first();
      await expect(img).toHaveAttribute('alt', /\S/);
      const src = await img.getAttribute('src');
      expect((await page.request.get(src!)).ok()).toBe(true);
    }
    await context.close();
  });
}
