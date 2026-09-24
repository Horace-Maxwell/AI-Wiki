import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';

const audit = JSON.parse(readFileSync('editorial/pending-015/spacing-evidence-015b/ast-audit.json', 'utf8')) as {
  changes: { path: string; before: string; after: string }[];
};
const topics = [...new Set(audit.changes.map(row => row.path.split('/').at(-1)!.replace('.mdx', '')))];

for (const slug of topics) {
  test(`English whitespace preserves ${slug} reading, code and formula payloads`, async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (['error', 'warning'].includes(m.type())) errors.push(m.text()); });
    const response = await page.goto(`/en/wiki/${slug}/`);
    expect(response?.status()).toBe(200);
    await expect(page.locator('h1')).not.toHaveText('');
    expect(await page.title()).toContain(await page.locator('h1').innerText());
    await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
    const plainQuotes = (value: string) => value.replace(/[‘’]/g, "'").replace(/[“”]/g, '"');
    const prose = plainQuotes((await page.locator('.article-prose').textContent()) ?? '');
    for (const change of audit.changes.filter(row => row.path.endsWith(`/${slug}.mdx`))) {
      expect(prose).toContain(plainQuotes(change.after));
    }
    const source = readFileSync(`src/content/articles/en/${slug}.mdx`, 'utf8');
    const programs = [...source.matchAll(/```python\n([\s\S]*?)\n```/g)].map(m => m[1]);
    const renderedPrograms = await page.locator('.article-prose pre[data-language="python"] code').allTextContents();
    expect(renderedPrograms.map(p => p.trimEnd())).toEqual(programs.map(p => p.trimEnd()));
    const annotations = await page.locator('.article-prose annotation[encoding="application/x-tex"]').allTextContents();
    for (const tex of annotations) expect(source).toContain(tex.trim());
    for (const width of [390, 1536]) {
      await page.setViewportSize({ width, height: 1050 });
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      if (['policy-gradients', 'trpo'].includes(slug)) {
        await page.screenshot({ path: `/tmp/aiwiki-015b-spacing-${slug}-${width}.png` });
      }
    }
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
    await expect(page.locator('h1')).not.toHaveText('');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
    await page.locator('.article-tabs a[href="#theory"]').focus();
    await page.keyboard.press('Enter');
    await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/#theory$`));
    expect(errors).toEqual([]);
  });
}
