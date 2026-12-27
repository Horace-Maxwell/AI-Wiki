import { expect, test, type Locator } from '@playwright/test';

async function openSymbol(root: Locator) {
  const t = root.locator('.mr-trigger').first();
  await t.press('Enter');
  await expect(t).toHaveAttribute('aria-expanded', 'true');
  const panel = root.page().locator('#' + (await t.getAttribute('aria-controls')));
  await expect(panel.locator('.mr-formula .katex-mathml')).toHaveCount(1);
  await expect(panel.locator('.mr-cases button').first()).toHaveAttribute('aria-pressed', 'true');
  await expect(panel.locator('.mr-sketch svg')).toHaveCount(1);
  await expect(panel.locator('.mr-takeaway')).not.toBeEmpty();
  return { t, panel };
}
async function fit(box: Locator) {
  expect(
    await box.evaluate((e) =>
      [
        e,
        ...e.querySelectorAll(
          '.mr-bar,.mr-panel,.mr-live,.mr-stage,.mr-meaning,.mr-terms,.mr-cases',
        ),
      ]
        .filter((el) => el.scrollWidth > el.clientWidth + 2)
        .map((el) => el.className),
    ),
  ).toEqual([]);
}
for (const locale of ['en', 'zh'] as const) {
  const zh = locale === 'zh';
  test(
    locale + ' two small cases, reversible marks, original MathML and TeX stay in sync',
    async ({ page }) => {
      await page.setViewportSize({ width: zh ? 320 : 1160, height: 850 });
      await page.goto('/' + locale + '/wiki/transformer/');
      const sheet = page.locator('.article-prose .equation-paper').first();
      const original = sheet.locator('.equation-line');
      const source = await original.locator('annotation').textContent();
      const before = await original.locator('.katex-mathml').innerHTML();
      const { t, panel } = await openSymbol(sheet);
      await expect(t).toHaveAccessibleName(zh ? /读懂符号/ : /Read the symbols/);
      await expect(original.locator('.mr-mark').first()).toHaveText('softmax');
      await expect(panel.locator('.mr-name')).toHaveText(
        zh ? '把分数换成占比' : 'Turn scores into shares',
      );
      const answer = panel.locator('.mr-formula annotation');
      await expect(answer).toContainText('0,0');
      const bars = panel.locator('.mr-evidence svg rect:not([fill="none"])');
      await expect(bars).toHaveCount(2);
      await expect(bars.first()).toHaveAttribute('width', '63');
      await panel.locator('.mr-cases button').last().press('Space');
      await expect(answer).toContainText(String.raw`\ln 3`);
      // exp(log(3)) can be a few ulps off 3. Check the computed geometry to
      // sub-pixel precision and the exact labels that a reader sees.
      const widths = await bars.evaluateAll((nodes) =>
        nodes.map((node) => Number(node.getAttribute('width'))),
      );
      expect(widths).toHaveLength(2);
      expect(widths[0]).toBeCloseTo(31.5, 12);
      expect(widths[1]).toBeCloseTo(94.5, 12);
      expect(widths[0]! + widths[1]!).toBeCloseTo(126, 12);
      await expect(panel.locator('.mr-sketch')).toContainText('25%');
      await expect(panel.locator('.mr-sketch')).toContainText('75%');
      await expect(panel.locator('.mr-cases button').last()).toHaveAttribute(
        'aria-pressed',
        'true',
      );
      const toggle = panel.locator('.mr-terms button');
      for (const b of await toggle.all()) {
        await b.click();
        await expect(b).toHaveAttribute('aria-pressed', 'true');
        expect(await original.locator('.mr-mark').count()).toBeGreaterThan(0);
        await fit(panel);
      }
      const transpose = toggle.filter({ hasText: 'Aᵀ' });
      await transpose.press('Enter');
      await expect(original.locator('.mr-mark').first()).toHaveText('⊤');
      await expect(answer).toContainText('bmatrix');
      await sheet.locator('.equation-toggle').click();
      await expect(sheet.locator('.equation-source code')).toHaveText(source!);
      await page.locator('[data-formula-open]').click();
      await expect(page.locator('.formula-index .mr-mark')).toHaveCount(0);
      await expect(page.locator('.formula-index annotation').first()).toHaveText(source!);
      await page.keyboard.press('Escape');
      await transpose.press('Escape');
      await expect(panel).toBeHidden();
      await expect(t).toBeFocused();
      await expect(original.locator('.mr-mark')).toHaveCount(0);
      expect(await original.locator('.katex-mathml').innerHTML()).toEqual(before);
      await t.click();
      await expect(original.locator('.mr-mark').first()).toHaveText('⊤');
      await expect(sheet.locator('.equation-source code')).toBeVisible();
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
    },
  );
  test(locale + ' symbol help works in a guide, the paper and the topic map', async ({ page }) => {
    await page.setViewportSize({ width: zh ? 840 : 320, height: 860 });
    await page.goto('/' + locale + '/learn/backprop/?walk=example&walkStep=2');
    const guide = page.locator('.rg');
    const { t, panel } = await openSymbol(guide);
    await panel.getByRole('button', { name: /∂/ }).press('Enter');
    await expect(guide.locator('.worked-lines .mr-mark')).toHaveCount(2);
    await panel.locator('.mr-cases button').last().click();
    await expect(panel.locator('.mr-formula annotation')).toContainText(String.raw`\partial y`);
    await fit(panel);
    const first = await guide.locator('.worked-lines annotation').first().textContent();
    const slider = guide.locator('#rg-slider');
    await slider.press('End');
    await expect(guide.locator('.worked-lines annotation').first()).toHaveText(first!);
    await expect(panel.locator('.mr-formula annotation')).toContainText(String.raw`\partial y`);
    await t.press('Escape');
    await expect(guide).toBeVisible();
    await expect(panel).toBeHidden();
    await page.keyboard.press('Escape');
    await expect(guide).toHaveCount(0);
    for (const [path, sel] of [
      ['papers/attention-all-you-need/#research', '.proof-motivation'],
      ['graph/?topic=transformer', '.map-center'],
    ] as const) {
      await page.goto('/' + locale + '/' + path);
      const wrap = page.locator(sel);
      const q = await openSymbol(wrap);
      await fit(q.panel);
      await q.panel.locator('.mr-cases button').last().click();
      await fit(q.panel);
      await q.t.press('Escape');
      await expect(q.panel).toBeHidden();
      await expect(wrap.locator('.mr-mark')).toHaveCount(0);
    }
  });
}
