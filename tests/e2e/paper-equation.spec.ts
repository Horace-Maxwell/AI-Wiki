import { test, expect } from '@playwright/test';
import { reviewFor } from '../../src/data/research';
import { paperFormula } from '../../src/lib/paper-formula';

for (const [locale, id, width] of [
  ['en', 'efficient-memory-management-large-language', 1370],
  ['zh', 'outrageously-large-neural-networks', 390],
  ['en', 'attention-all-you-need', 320],
  ['zh', 'switch-transformers', 880],
] as const) {
  test(`${locale} · ${id} · keep the same equation, reading position and worked example`, async ({
    page,
  }) => {
    const r = reviewFor.get(id)!;
    const tex = paperFormula(r.formula, locale);
    await page.setViewportSize({ width, height: 864 });
    await page.goto(`/${locale}/papers/${id}/#paper-formula`);
    const open = page.locator('.paper-math-open');
    const dialog = page.locator('#paper-math-dialog');
    const formula = page.locator('#paper-display');
    const buttons = page.locator('.proof-line-choices button');
    await expect(open).toBeVisible();
    const selected = await buttons.count();
    if (selected > 1) await buttons.nth(1).press('Enter');
    const handle = await formula.elementHandle();
    await open.press('Enter');
    await expect(dialog).toBeVisible();
    await expect(dialog.locator('[data-dismiss]')).toBeFocused();
    await expect(dialog.locator('annotation').first()).toHaveText(tex);
    await expect(formula).toHaveCount(1);
    await expect(dialog.locator('.paper-math-walk p')).toHaveText(r.walk[locale]);
    await expect(dialog.locator('[data-fit]')).toHaveAttribute('aria-pressed', 'true');
    const layout = () =>
      dialog.evaluate((d) => {
        const root = d.querySelector<HTMLElement>('#paper-display')!;
        return [
          d.scrollWidth - d.clientWidth,
          root.scrollWidth - root.clientWidth,
          parseFloat(getComputedStyle(root).fontSize),
        ];
      });
    await page.evaluate(() => document.fonts.ready);
    const [outside, over, size] = await layout();
    expect(outside).toBeLessThanOrEqual(1);
    expect(over! <= 1 || size === 14).toBeTruthy();
    await dialog.locator('[data-larger]').press('Space');
    expect((await layout())[2]).toBeGreaterThan(size!);
    await dialog.locator('[data-smaller]').press('Enter');
    await dialog.locator('[data-fit]').press('Enter');
    await page.setViewportSize({ width: width > 920 ? 390 : 1280, height: 802 });
    await expect
      .poll(async () => {
        const [dx, scroll, sz] = await layout();
        return dx! <= 1 && (scroll! <= 1 || sz === 14);
      })
      .toBeTruthy();
    if (selected > 1) {
      await expect(buttons.nth(1)).toHaveAttribute('aria-pressed', 'true');
      await buttons.first().press('Enter');
    }
    await page.keyboard.press('Escape');
    await expect(dialog).toBeHidden();
    await expect(open).toBeFocused();
    expect(
      await handle!.evaluate((el) => !!el.closest('.proof-motivation') && !el.closest('dialog')),
    ).toBeTruthy();
    await expect(formula.locator('annotation')).toHaveText(tex);
    await expect(formula).toBeInViewport();
    await expect
      .poll(() =>
        formula.evaluate(
          (el) =>
            el.getBoundingClientRect().top + 1 >=
            document.querySelector('.paper-nav')!.getBoundingClientRect().bottom,
        ),
      )
      .toBeTruthy();
    if (selected > 1) await expect(buttons.first()).toHaveAttribute('aria-pressed', 'true');
    await open.click();
    await dialog.locator('[data-dismiss]').click();
    await expect(open).toBeFocused();
    await expect(page.locator('#paper-display')).toHaveCount(1);
    await expect(page.locator('.paper-math-space')).toHaveCount(0);
    await expect(formula).toBeInViewport();
  });
}

test('automatic fit follows the available width inside a fixed-width dialog', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 864 });
  await page.goto('/zh/papers/outrageously-large-neural-networks/#paper-formula');
  await page.locator('.paper-math-open').press('Enter');
  const modal = page.locator('#paper-math-dialog');
  const header = modal.locator('header');
  const body = modal.locator('.paper-math-body');
  const display = modal.locator('#paper-display');
  const measure = () =>
    display.evaluate((element) => ({
      over: element.scrollWidth - element.clientWidth,
      size: parseFloat(getComputedStyle(element).fontSize),
    }));
  await page.evaluate(() => document.fonts.ready);
  const before = await measure();
  const width = await header.evaluate((node) => node.clientWidth);
  // Reproduce the loss of space with either classic or overlay scrollbars.
  await body.evaluate((node) => {
    node.style.paddingInlineEnd = '35px';
  });
  await expect.poll(async () => (await measure()).over).toBeLessThanOrEqual(1);
  const narrow = await measure();
  expect(narrow.size).toBeLessThan(before.size);
  expect(narrow.size).toBeGreaterThan(14);
  expect(await header.evaluate((node) => node.clientWidth)).toBe(width);
  await modal.locator('[data-larger]').press('Enter');
  const manual = await measure();
  expect(manual.size).toBeGreaterThan(narrow.size);
  await body.evaluate(async (node) => {
    node.style.removeProperty('padding-inline-end');
    await new Promise<void>((done) =>
      requestAnimationFrame(() => requestAnimationFrame(() => done())),
    );
  });
  expect((await measure()).size).toBe(manual.size);
  await modal.locator('[data-fit]').press('Enter');
  await expect.poll(async () => (await measure()).over).toBeLessThanOrEqual(1);
  await expect(modal.locator('[data-fit]')).toHaveAttribute('aria-pressed', 'true');
});

test('a letter, formula line and explanation stay together, including keyboard and Escape', async ({
  page,
}) => {
  await page.goto('/zh/papers/switch-transformers/#paper-formula');
  const open = page.locator('.paper-math-open');
  await open.press('Enter');
  const panel = page.locator('#paper-math-dialog');
  const key = panel.locator('#paper-key');
  const source = panel.locator('#paper-display');
  const mathML = await source.locator('math').innerHTML();
  await key.locator('summary').press('Enter');
  await key.locator('[data-glyph="α"]').press('Enter');
  await expect(key.locator('dd:visible')).toHaveText('负载均衡损失的系数');
  await expect(panel.locator('.proof-line-choices button').nth(2)).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  await expect(source.locator('.key-lit')).toHaveText('α');
  await key.locator('[data-glyph="α"]').press('ArrowRight');
  await expect(key.locator('[data-glyph="L"]')).toBeFocused();
  await key.locator('[data-glyph="L"]').press('End');
  await expect(key.locator('dd:visible')).toHaveCount(10);
  await source.locator('.key-glyph').filter({ hasText: /^p$/ }).nth(1).click();
  await expect(key.locator('[data-glyph="p"]')).toHaveAttribute('aria-pressed', 'true');
  await expect(panel.locator('.proof-line-choices button').nth(1)).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  expect(await source.locator('math').innerHTML()).toBe(mathML);
  await key.locator('[data-glyph="p"]').press('Escape');
  await expect(source.locator('.key-lit')).toHaveCount(0);
  await expect(key.locator('summary')).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(open).toBeFocused();
});

test('every definition, line and example remains available without scripts', async ({
  browser,
  baseURL,
}) => {
  const p = await browser.newPage({ javaScriptEnabled: false, baseURL });
  try {
    await p.goto('/en/papers/attention-all-you-need/#paper-formula');
    await expect(p.locator('.paper-math-open')).toBeHidden();
    await p.locator('#paper-key summary').press('Enter');
    await expect(p.locator('#paper-key dd:visible')).toHaveCount(6);
    await expect(p.locator('#paper-key dd').first()).toContainText('query');
    await expect(p.locator('#paper-key dd').last()).toContainText('value');
    await expect(p.locator('#paper-key button:visible')).toHaveCount(0);
    await expect(p.locator('[data-walk]')).toBeVisible();
  } finally {
    await p.close();
  }
});

test('resizing the expanded formula keeps the close button under the pointer', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce', colorScheme: 'dark' });
  await page.setViewportSize({ width: 1360, height: 890 });
  await page.goto('/zh/papers/communication-efficient-learning-deep-networks/#paper-formula');
  const open = page.locator('.paper-math-open');
  const dialog = page.locator('#paper-math-dialog');
  const close = dialog.locator('[data-dismiss]');
  const anchoring = () =>
    page.evaluate(() =>
      getComputedStyle(document.documentElement).getPropertyValue('overflow-anchor'),
    );
  await expect(open).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  const initial = await anchoring();
  await open.press('Enter');
  await expect(dialog).toBeVisible();
  await expect(close).toBeFocused();
  await page.setViewportSize({ width: 390, height: 820 });
  await expect(close).toBeInViewport({ ratio: 1 });
  if (initial) expect(await anchoring()).toBe('none');
  // Keep the pointer fixed across a reflow. The inert article must not shift
  // between press and release when a late illustration changes its height.
  const before = await page.evaluate(() => window.scrollY);
  const box = await close.boundingBox();
  expect(box).not.toBeNull();
  await page.mouse.move(box!.x + box!.width / 2, box!.y + box!.height / 2);
  await page.mouse.down();
  await page.evaluate(async () => {
    const space = document.createElement('div');
    space.id = 'late-illustration-height';
    space.style.height = '42px';
    document.querySelector('article.paper')!.prepend(space);
    await new Promise<void>((resolve) =>
      requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
    );
  });
  const during = await page.evaluate(() => window.scrollY);
  await page.mouse.up();
  await expect(dialog).toBeHidden();
  expect(during).toBe(before);
  await expect(open).toBeFocused();
  await expect(page.locator('#paper-display')).toBeInViewport();
  expect(await anchoring()).toBe(initial);
});
