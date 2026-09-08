import { test, expect, type Page } from '@playwright/test';

const entries = Array.from({ length: 125 }, (_, i) => ({
  id: `fixture-${i}`, title: `Topic ${i}`, otherTitle: `主题 ${i}`, aliases: [],
  volume: i < 120 ? 'early' : 'late', volumeTitle: i < 120 ? 'Early field' : 'Late field',
  level: 'advanced', href: `/en/wiki/fixture-${i}/`, available: true, description: '',
}));

async function fixture(page: Page) {
  const requests = new Map<string, number>();
  await page.route('**/en/search-index.json', route => route.fulfill({ json: entries }));
  await page.route('**/pagefind/pagefind.js', route => route.fulfill({ contentType: 'application/javascript', body: `
    export async function search(query) {
      const ids = query === 'slow' ? [0] : query === 'fast' ? [124] : Array.from({length:125}, (_,i)=>i);
      return {results: ids.map(i => ({id: query + '-' + i, data: async () => {
        const response = await fetch('/mock-search/' + query + '-' + i + '.json');
        if (!response.ok) throw Error('Unavailable search fragment');
        return response.json();
      }}))};
    }
  ` }));
  await page.route('**/mock-search/*.json', async route => {
    const name = new URL(route.request().url()).pathname.split('/').pop()!;
    const count = (requests.get(name) ?? 0) + 1; requests.set(name, count);
    const id = Number(name.match(/-(\d+)\.json$/)![1]);
    if (name.startsWith('slow-')) await new Promise(resolve => setTimeout(resolve, 700));
    if (name === 'retry-3.json' && count === 1) { await route.fulfill({ status: 503, body: 'temporary' }); return; }
    await route.fulfill({ json: { url: entries[id].href, meta: {}, excerpt: '' } });
  });
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Search encyclopedia', exact: true }).click();
  await expect(page.locator('.search-results a')).toHaveCount(40);
  return requests;
}

async function settled(page: Page) {
  await expect(page.locator('.search-results')).toHaveAttribute('aria-busy', 'false');
}

test('search reaches every catalogue and body result, including late filtered matches', async ({ page }) => {
  const requests = await fixture(page);
  const more = page.getByRole('button', { name: 'Load more results', exact: true });
  // Empty-query catalogue browsing must not stop at its original forty entries.
  for (let i = 0; i < 3; i++) await more.click();
  await expect(page.locator('.search-results a')).toHaveCount(125);
  await expect(more).toHaveCount(0);
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('needle');
  await settled(page);
  await expect(page.locator('.search-results a')).toHaveCount(40);
  for (let i = 0; i < 3; i++) { await more.click(); await settled(page); }
  await expect(page.locator('.search-results a')).toHaveCount(125);
  expect(requests.size).toBe(125);
  expect([...requests.values()].every(count => count === 1)).toBe(true);
  await page.getByRole('combobox', { name: 'Filter by field' }).selectOption('late');
  await settled(page);
  await expect(page.locator('.search-results a')).toHaveCount(0);
  await expect(page.locator('.search-results')).toContainText('Load more to continue');
  for (let i = 0; i < 3; i++) { await more.click(); await settled(page); }
  await expect(page.locator('.search-results a')).toHaveCount(5);
  await expect(page.locator('.search-results a').last()).toHaveAttribute('href', '/en/wiki/fixture-124/');
  expect([...requests.values()].every(count => count === 1)).toBe(true);
  await expect(more).toHaveCount(0);
});

test('slow old search does not replace a newer result', async ({ page }) => {
  await fixture(page);
  const query = page.getByRole('textbox', { name: 'Search query', exact: true });
  const started = page.waitForRequest('**/mock-search/slow-0.json');
  const finished = page.waitForResponse('**/mock-search/slow-0.json');
  await query.fill('slow'); await started;
  await query.fill('fast'); await settled(page);
  await expect(page.locator('.search-results a')).toHaveCount(1);
  await expect(page.locator('.search-results a')).toHaveAttribute('href', '/en/wiki/fixture-124/');
  await finished;
  await settled(page);
  await expect(page.locator('.search-results a')).toHaveCount(1);
  await expect(page.locator('.search-results a')).toHaveAttribute('href', '/en/wiki/fixture-124/');
});

test('failed search fragments can be retried while completed fragments stay cached', async ({ page }) => {
  const requests = await fixture(page);
  await page.getByRole('textbox', { name: 'Search query', exact: true }).fill('retry');
  await page.getByRole('button', { name: 'Retry full-text search', exact: true }).click();
  await settled(page);
  await expect(page.locator('.search-results a')).toHaveCount(80);
  await expect(page.locator('.search-results')).not.toContainText('Full-text search failed');
  expect(requests.get('retry-3.json')).toBe(2);
  expect(requests.get('retry-0.json')).toBe(1);
});

test('real bilingual mobile search loads the whole vision field by keyboard and resets on query change', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (['error', 'warning'].includes(message.type())) errors.push(message.text()); });
  for (const locale of ['zh', 'en']) {
    const zh = locale === 'zh';
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(`/${locale}/`);
    await page.getByRole('button', { name: zh ? '搜索百科' : 'Search encyclopedia', exact: true }).click();
    await expect(page.locator('.search-results a')).toHaveCount(40);
    await page.getByRole('combobox', { name: zh ? '领域筛选' : 'Filter by field' }).selectOption('vision');
    await expect(page.locator('.search-results a')).toHaveCount(40);
    const more = page.getByRole('button', { name: zh ? '加载更多结果' : 'Load more results', exact: true });
    await more.focus(); await more.scrollIntoViewIfNeeded();
    await page.locator('.search-dialog').screenshot({ path: `/tmp/aiwiki-010x-search-${locale}-mobile.png` });
    await page.keyboard.press('Enter');
    await expect(page.locator('.search-results a')).toHaveCount(45);
    await expect(more).toHaveCount(0);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.getByRole('textbox', { name: zh ? '搜索词' : 'Search query', exact: true }).fill('PGD');
    await expect(page.locator(`.search-results a[href="/${locale}/wiki/vision-robustness/"]`)).toHaveCount(1);
    await page.keyboard.press('Escape');
    await expect(page.locator('.search-dialog')).not.toBeVisible();
    await page.keyboard.press('Control+k');
    await expect(page.locator('.search-dialog')).toBeVisible();
    await expect(page.getByRole('textbox', { name: zh ? '搜索词' : 'Search query', exact: true })).toHaveValue('PGD');
  }
  expect(errors).toEqual([]);
});
