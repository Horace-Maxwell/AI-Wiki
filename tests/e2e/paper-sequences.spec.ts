import { expect, test } from '@playwright/test';
import { paperSequences } from '../../src/data/paper-sequences';
import { emptyProgress, progressKey } from '../../src/lib/progress';

for (const locale of ['en', 'zh'] as const) {
  test(
    'All reading paths stay in bounds and lead to the intended guides · ' + locale,
    async ({ page }) => {
      test.setTimeout(100000);
      await page.setViewportSize({ width: 320, height: 780 });
      await page.emulateMedia({
        colorScheme: locale === 'zh' ? 'dark' : 'light',
        reducedMotion: 'reduce',
      });
      await page.goto('/' + locale + '/papers/');
      await page.locator('.library-actions a[href="#routes"]').press('Enter');
      const picker = page.locator('#seq-select');
      await expect(picker).toBeVisible();
      await expect(picker.locator('option')).toHaveCount(paperSequences.length);
      for (const seq of paperSequences) {
        await picker.selectOption(seq.id);
        await expect(page).toHaveURL(new RegExp('#route-' + seq.id + '$'));
        const selected = page.locator('.sequence:visible');
        await expect(selected.locator('h2')).toHaveText(seq.title[locale]);
        await expect(selected.locator('.seq-steps strong')).toHaveText(
          seq.reading.map((s) => s.alias[locale]),
        );
        await expect(selected.locator('.seq-copy > span')).toHaveText(
          seq.reading.map((s) => s.goal[locale]),
        );
        const links = await selected
          .locator('.seq-steps a')
          .evaluateAll((a) => a.map((s) => s.getAttribute('href')));
        expect(links).toEqual(seq.reading.map((s) => '/' + locale + '/papers/' + s.id + '/'));
        const answer = selected.locator('.seq-mission details p');
        await expect(answer).toBeHidden();
        await selected.locator('.seq-mission summary').press('Enter');
        await expect(answer).toHaveText(seq.answer[locale]);
        await expect(answer).toBeVisible();
        const bad = await selected.evaluate((block) =>
          [
            document.documentElement,
            ...block.querySelectorAll(
              '.seq-steps,.seq-copy,.seq-resume,.seq-mission,.seq-overview',
            ),
          ]
            .filter((e) => e.scrollWidth > e.clientWidth + 1)
            .map((e) => e.className),
        );
        expect(bad, seq.id).toEqual([]);
      }
      await page.locator('.seq-controls nav a[href="#route-serving"]').press('Enter');
      await expect(picker).toHaveValue('serving');
      await page.locator('[data-language-switch]').click();
      const other = locale === 'en' ? 'zh' : 'en';
      await expect(page).toHaveURL('/' + other + '/papers/#route-serving');
      await expect(picker).toHaveValue('serving');
      await expect(picker).toBeInViewport();
      await page.locator('.seq-warmup').press('Enter');
      await expect(page).toHaveURL('/' + other + '/papers/attention-all-you-need/#qkv');
      await expect(page.locator('#qkv')).toBeInViewport();
    },
  );
}
test('The first gap advances after an explicit mark and retries keep their own history', async ({
  page,
  context,
}) => {
  const steps = paperSequences.find((s) => s.id === 'serving')!.reading;
  const first = steps[0]!,
    second = steps[1]!,
    last = steps.at(-1)!;
  const route = '/en/papers/#route-serving';
  await page.goto(route);
  const target = page.locator('.sequence:visible .seq-resume');
  await expect(target).toHaveAttribute('href', /\/flashattention\/$/);
  await target.press('Enter');
  await page.locator('.seq-intro').press('Enter');
  await expect(page.locator('#sequence')).toBeInViewport();
  await expect(page.locator('.seq-nav [rel=next]')).toHaveAttribute(
    'href',
    '/en/papers/' + second.id + '/',
  );
  const end = page.locator('[data-sequence-mark]');
  const top = page.locator('[data-paper-field=paperRead]');
  await expect(end).toBeVisible();
  await end.press('Enter');
  await expect(top).toHaveAttribute('aria-pressed', 'true');
  await top.press('Enter');
  await expect(end).toHaveAttribute('aria-pressed', 'false');
  await top.press('Enter');
  await page.locator('.seq-route').press('Enter');
  await expect(page).toHaveURL(route);
  const counts = page.locator('.sequence:visible .seq-counts');
  await expect(counts).toContainText('1 of 4 marked read');
  await expect(counts).toContainText('0 predictions');
  await expect(target).toHaveAttribute('href', new RegExp('/' + second.id + '/$'));
  const edit = await context.newPage();
  await edit.goto('/en/papers/' + last.id + '/#sequence');
  await expect(edit.locator('.seq-mission')).toBeVisible();
  const state = {
    ...emptyProgress(),
    paperRead: steps.map((s) => s.id),
    paperChecks: { [first.id]: true, [second.id]: false },
  };
  await edit.evaluate(
    ([key, value]) => localStorage.setItem(key!, value!),
    [progressKey, JSON.stringify(state)],
  );
  await expect(counts).toContainText('4 of 4 marked read');
  await expect(counts).toContainText('2 predictions · 1 to retry');
  await expect(target).toHaveAttribute('href', new RegExp('/' + second.id + '/#predict$'));
  await target.press('Enter');
  await expect(page.locator('#predict')).toBeInViewport();
  await expect(page.locator('.seq-nav [rel=prev]')).toHaveAttribute(
    'href',
    '/en/papers/' + first.id + '/',
  );
});
test('A shelf search survives opening a reading path and closing it', async ({ page }) => {
  await page.goto('/en/papers/?q=KV%20cache#browse');
  await expect(page.locator('#paper-query')).toHaveValue('KV cache');
  const matches = page.locator('.paper-shelf li:visible');
  const n = await matches.count();
  expect(n).toBeGreaterThan(0);
  const summary = page.locator('#routes>summary');
  await summary.press('Enter');
  await page.locator('#seq-select').selectOption('motion');
  await page.reload();
  await expect(page.locator('#seq-select')).toHaveValue('motion');
  await expect(page.locator('#paper-query')).toHaveValue('KV cache');
  await summary.press('Enter');
  await expect(page.locator('#seq-select')).toBeHidden();
  await expect(matches).toHaveCount(n);
  await page.locator('#paper-query').fill('可学习的对齐');
  await expect(matches.locator('a[lang]').first()).toHaveAttribute(
    'href',
    /neural-machine-translation-jointly-learn/,
  );
});
test('Native nested disclosures work with JavaScript disabled', async ({ browser, baseURL }) => {
  const p = await browser.newPage({ baseURL, javaScriptEnabled: false });
  try {
    await p.goto('/zh/papers/');
    await p.locator('#routes>summary').press('Enter');
    await p.locator('#route-serving>summary').press('Enter');
    await expect(p.locator('#route-serving .seq-steps a')).toHaveCount(4);
    await p.locator('#route-serving .seq-mission summary').press('Enter');
    await expect(p.locator('#route-serving .seq-mission details p')).toBeVisible();
    await p.locator('#route-serving .seq-steps a').first().press('Enter');
    await expect(p.locator('.seq-mark')).toBeHidden();
    await expect(p.locator('.seq-nav a[rel=next]')).toBeVisible();
  } finally {
    await p.close();
  }
});

test('The answer equation explains its symbols and keeps the leading formula untouched', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 821 });
  await page.goto('/en/papers/attention-all-you-need/#sequence');
  const initial = await page.locator('#paper-display math').innerHTML();
  const box = page.locator('#path-answer');
  await expect(box.locator('p')).toBeHidden();
  await box.locator('summary').press('Enter');
  await expect(box.locator('p')).toContainText('The values carry');
  const eq = box.locator('.seq-math');
  await expect(eq).toHaveAttribute('tabindex', '0');
  await eq.press('ArrowRight');
  await expect.poll(() => eq.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0);
  const previous = await eq.locator('math').innerHTML();
  await box.locator('.mr-trigger').press('Enter');
  const panel = box.locator('.mr-panel');
  await expect(panel).toBeVisible();
  await expect(panel.locator('button').first()).toBeVisible();
  await expect(box.locator('a')).toHaveAttribute('href', '#qkv');
  await expect.poll(() => eq.locator('math').innerHTML()).toEqual(previous);
  expect(await page.locator('#paper-display math').innerHTML()).toBe(initial);
  await box.locator('a[href="#qkv"]').press('Enter');
  await expect(page.locator('#qkv')).toBeInViewport();
});
