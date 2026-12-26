import { expect, test } from '@playwright/test';

for (const path of ['/zh/wiki/transformer/', '/en/wiki/rlhf/']) {
  test('equations settle after the reader resizes ' + path, async ({ page, browserName }) => {
    await page.goto(path);
    await expect(page.locator('.equation-line').first()).toBeVisible();
    for (const width of [390, 768, 320, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      const report = await page.evaluate(async () => {
        await document.fonts.ready;
        const rows = [...document.querySelectorAll<HTMLElement>('.equation-line')];
        const frame = () => new Promise<void>((resolve) => requestAnimationFrame(() => resolve()));
        for (let i = 0; i < 5; i++) await frame();
        const samples = new Set<string>();
        const errors: string[] = [];
        const listen = (event: ErrorEvent) => errors.push(event.message);
        window.addEventListener('error', listen);
        for (let i = 0; i < 10; i++) {
          await frame();
          samples.add(
            rows
              .map((row) => {
                const { height, top } = row.getBoundingClientRect();
                return [height, top + window.scrollY, row.style.getPropertyValue('--tex-fit')].join(
                  '/',
                );
              })
              .join(','),
          );
        }
        window.removeEventListener('error', listen);
        const unusable = rows.filter((row) => {
          const display = row.querySelector<HTMLElement>('.katex-display')!;
          const text = display.querySelector<HTMLElement>('.katex-html')!;
          return (
            parseFloat(getComputedStyle(text).fontSize) < 15.99 ||
            (display.scrollWidth > display.clientWidth + 1 &&
              (display.tabIndex !== 0 || getComputedStyle(display).overflowX !== 'auto'))
          );
        });
        return {
          changes: samples.size - 1,
          errors,
          unusable: unusable.length,
          fits: document.documentElement.scrollWidth <= innerWidth,
        };
      });
      expect(report, String(width)).toEqual({ changes: 0, errors: [], unusable: 0, fits: true });
    }
    const open = page.locator('astro-island:not([ssr]) .article-actions button').first();
    await open.press('Enter');
    await expect(page.locator('#prerequisites')).toBeFocused();
    await expect(page.locator('#prerequisites')).toBeInViewport();
    // WebKit on macOS uses Option+Tab to include links in keyboard navigation.
    const linkKey = browserName === 'webkit' && process.platform === 'darwin' ? 'Alt+Tab' : 'Tab';
    await page.keyboard.press(linkKey);
    await expect(page.locator('#prerequisites a').first()).toBeFocused();
  });
}
