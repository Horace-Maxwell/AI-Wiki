import { expect, test, type Locator } from '@playwright/test';

async function checkContrast(items: Locator) {
  const ratios = await items.evaluateAll((items) => {
    // Convert CSS color-mix() results to sRGB before measuring contrast.
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 1;
    const ctx = canvas.getContext('2d')!;
    function luminance(color: string) {
      ctx.fillStyle = color;
      ctx.fillRect(0, 0, 1, 1);
      const [r, g, b] = Array.from(ctx.getImageData(0, 0, 1, 1).data, (c) => c / 255).map((v) =>
        v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4,
      );
      return 0.2126 * r! + 0.7152 * g! + 0.0722 * b!;
    }
    return items.map((item) => {
      const style = getComputedStyle(item);
      const a = luminance(style.color);
      const b = luminance(style.backgroundColor);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    });
  });
  expect(Math.min(...ratios)).toBeGreaterThanOrEqual(4.5);
}

for (const lang of ['en', 'zh']) {
  test(`${lang} readers can distinguish links, Python results and attention weights`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 930 });
    await page.goto('/' + lang + '/');
    const links = page.locator('.home-about p a');
    expect(await links.count()).toBeGreaterThanOrEqual(3);
    for (const link of await links.all()) {
      await expect(link).toHaveCSS('text-decoration-line', 'underline');
    }
    await page.goto('/' + lang + '/learn/backprop/');
    const cells = page.locator('.pycell-out');
    await expect(cells.first()).toBeAttached();
    for (const cell of await cells.all()) {
      await expect(cell).toHaveAttribute('role', 'group');
      await expect(cell).toHaveAttribute('aria-live', 'polite');
      await expect(cell).toHaveAttribute('aria-label', lang === 'en' ? 'Output' : '输出');
    }

    for (const colorScheme of ['light', 'dark'] as const) {
      await page.emulateMedia({ colorScheme });
      await page.goto('/' + lang + '/wiki/transformer/');
      await expect(page.locator('html')).toHaveAttribute('data-theme', colorScheme);
      const cells = page.locator('.heatmap .cell');
      await expect(cells).toHaveCount(9);
      await checkContrast(cells);
    }
  });

  test(`${lang} hovering a training or cache control keeps its text legible`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: 'dark', reducedMotion: 'reduce' });
    for (const [route, selector] of [
      ['train-gpt/?step=train', '[data-train]'],
      ['kv-cache/', '.kv-options .studio-switch button[aria-pressed="true"]'],
    ] as const) {
      await page.goto('/' + lang + '/explainers/' + route);
      await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
      const control = page.locator(selector).first();
      await control.hover();
      await expect(control).toHaveCSS('background-image', 'none');
      await expect(control).toHaveCSS('filter', 'none');
      await checkContrast(control);
    }
  });

  test(`${lang} only overflowing calculations add keyboard stops after a resize`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: 320, height: 920 });
    await page.goto('/' + lang + '/explainers/kv-cache/');
    const calculation = page.locator('.kv-options details:has(.worked-math) > summary');
    await calculation.click();
    const lines = page.locator('.worked-lines .live-tex');
    await expect(lines.first()).toBeVisible();
    await page.evaluate(() => document.fonts.ready.then(() => undefined));
    const mismatches = () =>
      lines.evaluateAll(
        (items) =>
          items.filter((item) => {
            const wide = item.clientWidth > 0 && item.scrollWidth > item.clientWidth + 1;
            return (
              wide !== (item.getAttribute('tabindex') === '0') ||
              wide !== item.hasAttribute('aria-describedby')
            );
          }).length,
      );
    // Normal text fits even at 320 px. Use 200% text to test both overflow
    // and its removal on a wider viewport with exactly the same expression.
    await expect.poll(mismatches).toBe(0);
    await page.addStyleTag({ content: '.worked-lines .live-tex { font-size: 200% !important }' });
    const wide = page.locator('.worked-lines .live-tex[tabindex="0"]').first();
    await expect(wide).toBeVisible();
    await expect.poll(mismatches).toBe(0);
    await expect(wide).toHaveAccessibleDescription(lang === 'en' ? /Swipe/ : /左右滑动/);
    await wide.focus();
    await wide.press('ArrowRight');
    await expect.poll(() => wide.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
    await wide.press('ArrowLeft');
    await expect.poll(() => wide.evaluate((el) => el.scrollLeft)).toBe(0);
    await page.setViewportSize({ width: 1440, height: 950 });
    await expect.poll(mismatches).toBe(0);
    await expect(page.locator('.worked-lines .live-tex[tabindex="0"]')).toHaveCount(0);
    await expect(page.locator('.worked-pan:visible')).toHaveCount(0);
  });
}
