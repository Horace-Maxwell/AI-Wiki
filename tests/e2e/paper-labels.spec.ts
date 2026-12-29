import { test, expect, type Locator } from '@playwright/test';

async function spokenAsShown(links: Locator) {
  const count = await links.count();
  expect(count).toBeGreaterThan(0);
  for (let i = 0; i < count; i++) {
    const link = links.nth(i);
    await expect(link).toBeVisible();
    await expect(link).toHaveAccessibleName((await link.innerText()).trim());
  }
}

for (const lang of ['en', 'zh'] as const) {
  const zh = lang === 'zh';
  test(
    lang + ' paper controls can be identified by the words and numbers on screen',
    async ({ page }) => {
      await page.emulateMedia({ reducedMotion: 'reduce' });
      await page.setViewportSize({ width: 1280, height: 900 });
      await page.goto(`/${lang}/papers/attention-all-you-need/#try`);
      await page.locator('.read-knob input:enabled').waitFor();
      const search = page.locator('.search-trigger');
      await expect(search).toHaveAccessibleName(zh ? '搜索百科' : 'Search encyclopedia');
      await expect(search).toHaveAttribute('aria-keyshortcuts', 'Meta+k Control+k');
      await expect(search.locator('span')).toHaveText(zh ? '搜索百科' : 'Search');
      await expect(search.locator('kbd')).toHaveAttribute('data-shortcut', /^(⌘|Ctrl) K$/);
      const source = page.locator('.illustration-source a');
      await expect(source).toHaveCSS('text-decoration-line', 'underline');
      const nav = page.locator('.paper-nav a');
      await spokenAsShown(nav);
      const keys = page.locator('.qv-key');
      await expect(keys).toHaveCount(4);
      for (const key of await keys.all()) {
        const token = await key.locator('span').innerText();
        const coordinates = await key.locator('code').innerText();
        await expect(key).toHaveAccessibleName(
          `${token} ${coordinates} · ${zh ? '修改键' : 'Edit Key'}`,
        );
      }
      await expect(page.locator('.cc-choices button').first()).toHaveAccessibleName(/^A /);
      await expect(page.locator('.cc-choices button').last()).toHaveAccessibleName(/^B /);
      const tex = page.locator('.proof-source summary');
      await expect(tex).toHaveText('LaTeX');
      await expect(tex).toHaveAccessibleName(/LaTeX/);
      const link = page.locator('.proof-copy');
      await link.scrollIntoViewIfNeeded();
      await expect(link).toBeEnabled();
      await expect(link).toHaveAccessibleName(zh ? '复制链接' : 'Copy link');
      await expect(link).toHaveAccessibleDescription(zh ? /缩放/ : /chart scale/);
      await page.setViewportSize({ width: 320, height: 840 });
      await spokenAsShown(nav);
      await page.goto(`/${lang}/papers/flashattention/#try`);
      const tile = page.locator('.read-tiles button').first();
      await expect(tile).toHaveAccessibleName(zh ? '1 4 · 位置 1' : '1 4 · Position 1');
      await expect(tile).toHaveAccessibleDescription(zh ? /分数 1，值 4/ : /Score 1, value 4/);
      await tile.press('Enter');
      await expect(tile).toHaveAttribute('aria-pressed', 'true');
    },
  );
}
