import { expect, test, type Page } from '@playwright/test';

async function ready(page: Page) {
  // Trigger intentionally lazy figures on a phone, then require every
  // island to hydrate, including those below the first viewport.
  const visible = page.locator('astro-island[client="visible"]');
  for (const island of await visible.all()) {
    await island.locator(':scope > :first-child').scrollIntoViewIfNeeded();
    await expect(island).not.toHaveAttribute('ssr', '');
  }
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
}

test('the model on the home page writes with the reader', async ({ page }) => {
  await page.goto('/en/');
  await ready(page);
  const text = page.locator('.home-model-text');
  const guesses = page.locator('.home-model li button');
  await expect(text).toHaveText('the model predicts the next');
  await expect(guesses).toHaveCount(5);
  const word = (await guesses.first().locator('span').first().innerText()).trim();
  await guesses.first().click();
  await expect(text).toHaveText(`the model predicts the next ${word}`, { timeout: 20000 });
  const before = (await text.innerText()).length;
  await page.getByRole('button', { name: 'Let it write' }).click();
  await expect.poll(async () => (await text.innerText()).length).toBeGreaterThan(before + 8);
  await page.getByRole('button', { name: 'Stop', exact: true }).click();
  await page.getByRole('button', { name: 'Start over' }).click();
  await expect(text).toHaveText('the model predicts the next');
});

for (const locale of ['zh', 'en'])
  test(`${locale} main pages fit a phone, in both themes, without errors`, async ({ page }) => {
    const errors: string[] = [];
    page.on('console', (m) => m.type() === 'error' && errors.push(`${page.url()} ${m.text()}`));
    page.on('pageerror', (e) => errors.push(`${page.url()} ${e.message}`));
    await page.setViewportSize({ width: 375, height: 812 });
    for (const colorScheme of ['light', 'dark'] as const) {
      await page.emulateMedia({ colorScheme });
      for (const path of [
        '',
        'learn/',
        'learn/practice/',
        'learn/qkv/',
        'explainers/',
        'wiki/softmax/',
        'learning/',
        'words/',
        'papers/',
        'papers/attention-all-you-need/',
        'projects/',
        'projects/text-classification/',
        'graph/?topic=softmax',
        'sources/',
        'catalogue/',
        'history/',
      ]) {
        await page.goto(`/${locale}/${path}`);
        await ready(page);
        await expect(page.locator('html')).toHaveAttribute('data-theme', colorScheme);
        const extra = await page.evaluate(
          () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
        );
        expect(extra, page.url()).toBe(0);
      }
    }
    expect(errors).toEqual([]);
  });

test('the phone menu reaches every section', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Open navigation' }).click();
  const menu = page.getByRole('navigation', { name: 'Site sections' });
  await expect(menu.getByRole('link')).toHaveText([
    'Learn',
    'Explainers',
    'Encyclopedia',
    'Paths',
    'History',
    'Courses',
  ]);
  await menu.getByRole('link', { name: 'Explainers' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Interactive explainers');
});

test('the theme button is remembered', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'light' });
  await page.goto('/en/');
  await page.getByRole('button', { name: 'Switch between dark and light' }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await page.goto('/en/learn/');
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
});

test('finishing a lesson is counted, and its questions come back in practice', async ({ page }) => {
  await page.goto('/en/learn/practice/');
  await expect(page.getByText('Finish a lesson first')).toBeVisible();
  await page.goto('/en/learn/what-ai-does/');
  await ready(page);
  await page.getByRole('link', { name: /^Done\. Next:/ }).click();
  await expect(page).toHaveURL(/\/en\/learn\/first-code\//);
  await expect(page.locator('.course-rail-total')).toContainText('1 / 45');
  await page.goto('/en/');
  await expect(
    page.getByRole('link', { name: /^Continue: Your first line of code/ }),
  ).toBeVisible();
  await page.goto('/en/learn/practice/');
  await page.getByRole('button', { name: /Lessons I have finished/ }).click();
  for (let round = 0; round < 8 && (await page.locator('.practice .quiz').count()); round++) {
    while (!(await page.locator('.quiz .is-right').count()))
      await page.locator('.quiz button[aria-pressed="false"]').first().click();
    await page.locator('.practice .button.primary').click();
  }
  await expect(page.getByRole('heading', { name: /right the first time/ })).toBeVisible();
  await page.goto('/en/learning/');
  await expect(page.locator('.lab-stat').first()).toContainText('1 / 45');
});

test('an article opens in plain words and its program runs', async ({ page }) => {
  test.slow();
  await page.goto('/en/wiki/softmax/');
  const plain = page.getByRole('region', { name: 'In plain words' });
  await expect(plain).toContainText('For example');
  await expect(plain.getByRole('link', { name: /Take this lesson first/ })).toBeVisible();
  await page.getByRole('button', { name: 'Run', exact: true }).click();
  const output = page.getByRole('region', { name: 'Output' });
  await expect(output).toContainText('all 6 of its checks (assert) passed', { timeout: 60000 });
  await expect(output).toContainText('[0.244728, 0.665241, 0.0900306]');
  await page.getByRole('button', { name: 'Change the code' }).click();
  await page.getByLabel('Python code, editable').fill('print(6 * 7)');
  await page.getByRole('button', { name: 'Run', exact: true }).click();
  await expect(output).toHaveText('42\n');
  await page.getByLabel('Python code, editable').fill('print(missing)');
  await page.getByRole('button', { name: 'Run', exact: true }).click();
  await expect(output).toContainText("NameError: name 'missing' is not defined");
});

test('pointing at a topic link explains it', async ({ page }) => {
  await page.goto('/en/wiki/softmax/');
  const link = page.locator('#prerequisites a[href*="/wiki/"]').first();
  // Scrolling hides the card, so point again if the page was still moving.
  await expect(async () => {
    await page.mouse.move(0, 0);
    await link.hover();
    await expect(page.locator('.link-preview strong')).toHaveText('Scalars and vectors', {
      timeout: 2000,
    });
  }).toPass({ timeout: 20000 });
  await expect(page.locator('.link-preview p')).not.toBeEmpty();
});

test('the word list explains a word and names its topic', async ({ page }) => {
  await page.goto('/en/words/');
  await page.getByLabel('Find a word').fill('logit');
  const row = page
    .locator('.words dl > div:visible')
    .filter({ hasText: /^logit/ })
    .first();
  await expect(row.locator('dd').first()).toContainText('score');
  await expect(row.getByRole('link').first()).toHaveAttribute('href', /^\/en\/wiki\/.+\/$/);
  await page.getByLabel('Find a word').fill('zzzz');
  await expect(page.getByRole('status').filter({ hasText: 'No such word' })).toBeVisible();
});

test('a paper guide says what was found, where it stands and where to go next', async ({
  page,
}) => {
  await page.goto('/en/papers/');
  await page.getByLabel('Find a paper').fill('attention is all');
  await page
    .locator('.paper-shelf li:visible')
    .getByRole('link', { name: 'Attention Is All You Need' })
    .click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Attention Is All You Need');
  await expect(page.locator('.paper-found li').first()).toContainText('See Table 2, PDF page 8');
  await expect(page.locator('.paper-moving').getByRole('button').first()).toBeVisible();
  await expect(page.getByRole('link', { name: 'Open the paper' })).toHaveAttribute(
    'href',
    /arxiv\.org/,
  );
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL('/zh/papers/attention-all-you-need/');
  await expect(page.locator('.paper-found li').first()).toContainText('见原文表 2，PDF 第 8 页');
});

test('a project runs step by step and a change in one step reaches the next ones', async ({
  page,
}) => {
  await page.goto('/en/projects/');
  await page.getByRole('link', { name: /Build a spam filter/ }).click();
  await ready(page);
  const cell = (step: number) => page.locator(`#step-${step} .pycell`);
  const run = (step: number) => cell(step).getByRole('button', { name: 'Run' }).click();
  await run(5);
  await expect(cell(5).locator('.pycell-out')).toContainText('5 of 6 right', { timeout: 60_000 });
  const second = cell(2).getByRole('textbox');
  await second.fill((await second.inputValue()).replace('return count', 'return cuont'));
  await run(4);
  await expect(cell(4).locator('.pycell-out')).toContainText('Step 2 has a mistake now');
  await cell(2).getByRole('button', { name: 'Put the code back' }).click();
  await run(4);
  await expect(cell(4).locator('.pycell-out')).toContainText('free phone -> 10.0');
  await page.getByRole('checkbox').check();
  await page.goto('/en/projects/');
  await expect(page.locator('#text-classification').getByText('Done')).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('动手做项目');
});

test('search engines and shared links get complete information', async ({ page, request }) => {
  await page.goto('/zh/wiki/softmax/');
  const href = (selector: string) => page.locator(selector).getAttribute('href');
  const site = new URL((await href('link[rel=canonical]'))!).origin;
  expect(await href('link[rel=canonical]')).toBe(`${site}/zh/wiki/softmax/`);
  expect(await href('link[hreflang=en]')).toBe(`${site}/en/wiki/softmax/`);
  expect(await href('link[hreflang=x-default]')).toBe(`${site}/en/wiki/softmax/`);
  const image = await page.locator('meta[property="og:image"]').getAttribute('content');
  expect((await request.get(new URL(image!).pathname)).ok()).toBe(true);
  expect(await (await request.get('/robots.txt')).text()).toContain(`${site}/sitemap.xml`);
  const map = await (await request.get('/sitemap.xml')).text();
  expect(map.match(/<loc>/g)!.length).toBeGreaterThan(2100);
  expect(map).toContain(`<loc>${site}/en/learn/qkv/</loc>`);
});

test('the old labs address leads to the experiments', async ({ page }) => {
  await page.goto('/en/labs/');
  await expect(page).toHaveURL(/\/en\/explainers\/#experiments$/);
  await expect(page.getByRole('heading', { name: '24 small experiments' })).toBeVisible();
});
