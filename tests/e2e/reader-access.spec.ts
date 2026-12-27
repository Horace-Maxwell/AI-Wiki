import { expect, test, type Locator } from '@playwright/test';

async function checkContrast(items: Locator, foreground?: string) {
  await expect(items.first()).toBeVisible();
  const ratios = await items.evaluateAll((items, nested) => {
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
      const a = luminance(
        nested ? getComputedStyle(item.querySelector(nested)!).color : style.color,
      );
      const b = luminance(style.backgroundColor);
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    });
  }, foreground);
  expect(ratios.length).toBeGreaterThan(0);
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
      ['train-gpt/?step=attention', '.pg-tabs button[aria-pressed="true"]'],
      ['train-gpt/?step=backprop', '.ac-path[aria-pressed="true"]'],
      ['train-gpt/?step=backprop', '.ac-controls button[aria-pressed="true"]'],
      ['kv-cache/?step=reuse', '.kt-line[data-phase="now"]'],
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

  test(`${lang} token numbers and inactive navigation stay legible in both themes`, async ({
    page,
  }) => {
    for (const colorScheme of ['light', 'dark'] as const) {
      await page.emulateMedia({ colorScheme, reducedMotion: 'reduce' });
      await page.goto('/' + lang + '/explainers/train-gpt/?step=backprop');
      await expect(page.locator('html')).toHaveAttribute('data-theme', colorScheme);
      await checkContrast(page.locator('.ac-path[aria-pressed="true"]'), 'small');
      const alternative = page.locator('.ac-path[aria-pressed="false"]').first();
      await alternative.hover();
      await checkContrast(alternative, 'small');
      await page.goto('/' + lang + '/papers/attention-all-you-need/#finding-1');
      const previous = page.locator('.pr-evidence button:disabled').first();
      await expect(previous).toBeVisible();
      await expect(previous).toHaveCSS('opacity', '1');
      await checkContrast(previous);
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

test('A pending article cannot silently drop the first mark as read', async ({ page }) => {
  let resume!: () => void;
  const release = new Promise<void>((resolve) => {
    resume = resolve;
  });
  await page.route(/\/ArticleActions[^/]*\.(?:js|tsx)(?:\?.*)?$/, async (route) => {
    await release;
    await route.continue();
  });
  try {
    await page.goto('/en/wiki/svd/', { waitUntil: 'commit' });
    const read = page.locator('.article-actions button').nth(2);
    await expect(read).toBeDisabled();
    resume();
    await read.click();
    await expect(read).toHaveAttribute('aria-pressed', 'true');
    await page.goto('/zh/wiki/svd/');
    await expect(read).toHaveAttribute('aria-pressed', 'true');
  } finally {
    resume();
  }
});

test('matrix grid lines, signed areas and rotations agree with the labels in both languages', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error' && m.text().includes('<path>')) errors.push(m.text());
  });
  for (const lang of ['en', 'zh']) {
    await page.setViewportSize({ width: lang === 'zh' ? 320 : 1280, height: 850 });
    await page.goto('/' + lang + '/wiki/determinants/');
    const matrix = page.locator('[data-matrix-geometry="determinant"]');
    await expect(matrix.locator('svg')).toHaveCount(3);
    const grids = await matrix.locator('svg path').evaluateAll((rows) =>
      rows.map((v) => {
        const path = v as SVGPathElement;
        const a = path.getPointAtLength(0),
          b = path.getPointAtLength(path.getTotalLength());
        return [a.x, a.y, b.x, b.y, path.getTotalLength()];
      }),
    );
    expect(grids).toEqual(
      Array.from({ length: 12 }, (_, i) => [35 + 48 * (i % 4), 22, 201, 190 - 48 * (i % 4), 350]),
    );
    const signed = await matrix.locator('polygon').evaluateAll((shapes) =>
      shapes.map((p) => {
        const [start, u, , v] = Array.from((p as SVGPolygonElement).points);
        // The y-axis on screen points down. Convert back to square grid units.
        return (
          ((v!.x - start!.x) * (u!.y - start!.y) - (u!.x - start!.x) * (v!.y - start!.y)) / 48 ** 2
        );
      }),
    );
    expect(signed).toEqual([1, 6, -6]);
    await page.goto('/' + lang + '/wiki/orthogonal-matrices/');
    const vectors = page.locator('[data-matrix-geometry="orthogonal"] svg line');
    expect(
      await vectors.evaluateAll((rows) =>
        rows.map((e) => [
          (Number(e.getAttribute('x2')) - 110) / 16,
          (110 - Number(e.getAttribute('y2'))) / 16,
        ]),
      ),
    ).toEqual([
      [3, 4],
      [-4, 3],
      [-3, 4],
    ]);
  }
  expect(errors).toEqual([]);
});
