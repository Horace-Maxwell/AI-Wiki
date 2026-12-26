import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { desktopExamples } from '../../src/lib/desktop-examples';

for (const locale of ['en', 'zh'] as const) {
  const zh = locale === 'zh';
  test(`${locale} runs a complete pandas script with locally served dependencies`, async ({
    page,
  }) => {
    test.setTimeout(90000);
    const requests = new Map<string, number>();
    const errorResponses: string[] = [];
    page.on('response', (r) => {
      if (r.status() >= 400) errorResponses.push(r.url());
      if (r.url().includes('.whl')) requests.set(r.url(), r.status());
    });
    await page.setViewportSize({ width: zh ? 390 : 1280, height: 900 });
    await page.goto(`/${locale}/wiki/dataframes/`);
    const run = page.getByRole('button', { name: zh ? '运行' : 'Run', exact: true });
    await run.click();
    const result = page.locator('.run-out');
    await expect(result).toContainText("accepted IDs: ['s1', 's2', 's3', 's4', 's5']", {
      timeout: 60000,
    });
    await expect(result).toContainText("label-aligned sum: {'a': 12, 'b': 21}");
    await expect(result).toContainText('duplicate lookup: rejected');
    const lock = JSON.parse(readFileSync('node_modules/pyodide/pyodide-lock.json', 'utf8'));
    for (const name of ['pandas', 'numpy', 'python-dateutil', 'six', 'pytz']) {
      const url = new URL('/pyodide/' + lock.packages[name].file_name, page.url());
      expect(requests.get(url.href), name).toBe(200);
    }
    expect(
      [...requests.keys()].every((s) => new URL(s).origin === new URL(page.url()).origin),
    ).toBe(true);
    expect(errorResponses).toEqual([]);
    await page.locator('.run-bar button').last().click();
    await page
      .locator('.run-edit')
      .fill('if __name__ == "__main__":\n    print("clean", "pd" not in globals())');
    await run.click();
    await expect(result).toHaveText('clean True');
  });

  test(`${locale} offers original files and setup for every desktop-only example`, async ({
    page,
  }) => {
    await page.setViewportSize({ width: zh ? 320 : 1280, height: 900 });
    for (const id of Object.keys(desktopExamples)) {
      await page.goto(`/${locale}/wiki/${id}/#local-script`);
      const card = page.locator('#local-script');
      await expect(card).toBeVisible();
      await expect(page.locator('.article-prose[data-run],.article-prose .run-bar')).toHaveCount(0);
      const file = card.locator('a[download]');
      // Wait for deep-link navigation and font layout before targeting the link.
      await page.evaluate(() => document.fonts.ready.then(() => undefined));
      await file.evaluate((node) => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
      await expect(file).toBeInViewport({ ratio: 0.9 });
      const [asset] = await Promise.all([page.waitForEvent('download'), file.click()]);
      expect(asset.suggestedFilename()).toBe(id + '.py');
      const expected = readFileSync(`src/content/articles/${locale}/${id}.mdx`, 'utf8').match(
        /^```python[^\n]*\n([\s\S]*?)^```/m,
      )![1]!;
      expect(readFileSync(await asset.path(), 'utf8')).toBe(expected);
      await card.locator('summary').press('Enter');
      await expect(card.locator('code')).toContainText('python ' + id + '.py');
      const commands = await card.locator('pre').textContent();
      expect(commands).toMatch(/^python /);
      expect(commands).toBe(commands?.trim());
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(
        true,
      );
    }
  });
}
