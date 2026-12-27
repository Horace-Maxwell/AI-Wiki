import { expect, test, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { paperExperiments } from '../../src/data/paper-experiments';
import { miniQuestions } from '../../src/data/experiments';
import { stages } from '../../src/data/study';

const go = async (page: Page, url: string) => {
  const result = await page.goto(url);
  expect(result?.ok(), url).toBe(true);
  await expect(
    page.locator('astro-island[client="load"][ssr], astro-error-overlay, vite-error-overlay'),
  ).toHaveCount(0);
};
const fits = async (page: Page) => {
  const gap = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(gap, page.url()).toBe(0);
};
function listen(page: Page) {
  const messages: string[] = [];
  page.on('pageerror', (err) => messages.push(err.message));
  page.on('console', (m) => {
    if (['warning', 'error'].includes(m.type())) messages.push(page.url() + ' ' + m.text());
  });
  return messages;
}
const progress = (page: Page) =>
  page.evaluate(() => JSON.parse(localStorage.getItem('aiwiki.learning.v1') ?? '{}'));
const step = (page: Page, id: string) => page.locator('[data-step=' + id + ']').click();

test('a prompt travels to the exact token IDs and chosen layer', async ({ page }) => {
  const messages = listen(page);
  await go(page, '/en/');
  await page.locator('.model-edit-trigger').click();
  await page.locator('.model-edit input').fill('a neural network');
  await page.locator('.model-edit .primary').click();
  await expect(page.locator('.home-model-text')).toHaveText('a neural network');
  const link = page.locator('.stage-links a').last();
  const params = new URL((await link.getAttribute('href'))!, 'http://localhost').searchParams;
  expect(params.get('ids')!.split('.')).toHaveLength(3);
  expect(params.get('layer')).toBe('3');
  await link.click();
  await expect(page.locator('.tx-token')).toHaveCount(3);
  await expect(page.getByLabel(/^Your text/)).toHaveValue('a neural network');
  await expect(page.locator('.tx-next li')).toHaveCount(5);
  expect(messages).toEqual([]);
});

test('seven GPT steps, training curve, reversible update, code snapshot and translation', async ({
  page,
}) => {
  test.slow();
  const errors = listen(page);
  await go(page, '/en/explainers/train-gpt/');
  await expect(page.locator('[data-step]')).toHaveCount(7);
  await step(page, 'data');
  const area = page.locator('.gpt-data textarea').last();
  await area.fill('red ball rolls away');
  await expect(page.locator('.gpt-workspace [role=alert]')).toContainText(/held-out|training/);
  await page.getByRole('button', { name: 'Discard edits' }).click();
  await step(page, 'tokens');
  await page.locator('.gpt-pairs button').nth(1).click();
  await expect(page.locator('.gpt-pairs button').nth(1)).toHaveAttribute('aria-pressed', 'true');
  await step(page, 'attention');
  await expect(page.locator('.gpt-masked')).toHaveCount(10);
  await page.getByRole('button', { name: 'Head 2' }).click();
  await step(page, 'loss');
  await page.locator('.gpt-cost button').first().click();
  await step(page, 'train');
  await page.locator('[data-train]').click();
  await expect(page.locator('[data-train-loss]')).toHaveText('0.381', { timeout: 17000 });
  await expect(page.locator('[data-test-loss]')).toHaveText('0.963');
  const cursor = page.locator('.gpt-curves input[type=range]');
  await cursor.fill('20');
  await expect(page.locator('[data-test-loss]')).toHaveText('0.748');
  await page.getByRole('button', { name: /Rewind and discard/ }).click();
  await expect(cursor).toHaveAttribute('max', '20');
  await page.getByRole('button', { name: 'Replace code with this run' }).click();
  await page.locator('.pycell-bar .is-main').click();
  await expect(page.locator('.pycell-out')).toContainText('0.748339', { timeout: 45000 });
  await step(page, 'backprop');
  const values = page.locator('.studio-values dd');
  const future = await values.last().textContent();
  await page.locator('[data-single]').click();
  await expect(values.first()).toHaveText(future!);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('[data-step=backprop]')).toHaveAttribute('aria-pressed', 'true');
  await expect(values.first()).toHaveText(future!);
  await step(page, 'generate');
  const input = page.locator('.gpt-workspace input:not([type=range])');
  await input.fill('unknownword');
  await expect(page.locator('.gpt-workspace [role=alert]')).toBeVisible();
  await input.fill('red ball rolls');
  await page.getByRole('button', { name: '写一个词' }).click();
  await expect(page.locator('.gpt-sentence strong')).not.toBeEmpty();
  expect(errors).toEqual([]);
});

test('decoder, GQA, copy-on-write, compression and alignment of layer counts', async ({ page }) => {
  const errors = listen(page);
  await go(page, '/en/explainers/kv-cache/');
  for (const [mode, number] of [
    ['MHA', 512],
    ['GQA', 128],
    ['MQA', 64],
  ] as const) {
    await page.getByRole('button', { name: mode, exact: true }).click();
    await expect(page.locator('[data-bytes]')).toHaveAttribute(
      'data-bytes',
      String(number * 2 ** 20),
    );
  }
  await step(page, 'reuse');
  await expect(page.locator('[data-gap]')).toHaveText('0');
  const before = await page.locator('.kv-sentence').innerText();
  await page.getByRole('button', { name: 'Append top token' }).click();
  await expect(page.locator('.kv-sentence')).not.toHaveText(before);
  await expect(page.locator('[data-gap]')).toHaveText('0');
  await step(page, 'pages');
  await page.getByRole('button', { name: 'Fork B' }).click();
  const shared = page.locator('.kv-page[data-shared=true]');
  await expect(shared).toHaveCount(2);
  await page.getByRole('button', { name: 'Append to B' }).click();
  await expect(shared).toHaveCount(1);
  await page.getByRole('button', { name: 'Finish B' }).click();
  await expect(shared).toHaveCount(0);
  await step(page, 'compress');
  await page.getByRole('group', { name: 'Compression method' }).getByRole('button').last().click();
  await expect(page.getByRole('group', { name: 'Bits per code' })).toBeVisible();
  const indices = page.locator('.worked-math msub');
  await expect(indices.first()).toBeAttached();
  expect(await indices.evaluateAll((nodes) => nodes.every((n) => n.childElementCount === 2))).toBe(true);
  await step(page, 'long');
  const total = page.locator('.kv-total');
  await expect(total).toHaveText('640 entries');
  await page.getByRole('button', { name: 'Pro', exact: true }).click();
  await expect(total).toHaveText('1,152 entries');
  await page.getByRole('button', { name: 'HCA', exact: true }).click();
  await expect(total).toHaveText('384 entries');
  await page.locator('.kv-options summary').click();
  await page.getByRole('button', { name: 'Entry 3' }).click();
  await expect(page.locator('.kv-window [data-on="1"]').first()).toHaveText('5');
  expect(errors).toEqual([]);
});

test('a plausible patch fails, the worked fix passes, and syntax errors never earn a pass', async ({
  page,
}) => {
  test.slow();
  await go(page, '/en/explainers/code-review/?task=mask');
  await expect(page.locator('.repair-tabs [aria-pressed=true]')).toHaveText(/attend/);
  const run = async (label: string) => {
    await page.locator('[data-run-tests]').click();
    await expect(page.locator('.repair-outcomes [role=status]').first()).toHaveText(label, {
      timeout: 45000,
    });
  };
  await run('1 / 4 passed');
  await page.getByRole('button', { name: 'Review suggestion' }).click();
  await page.getByRole('button', { name: 'Replace editor contents' }).click();
  await run('0 / 4 passed');
  await page.getByRole('button', { name: 'Show solution' }).click();
  await page.getByRole('button', { name: 'Replace editor contents' }).click();
  await run('4 / 4 passed');
  expect((await progress(page)).repairs.mask).toBe(true);
  await page.locator('.repair-source textarea').fill('def attend(');
  await page.locator('[data-run-tests]').click();
  await expect(page.locator('.repair-panel')).toContainText('SyntaxError');
  expect((await progress(page)).repairs.mask).toBe(false);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.repair-source textarea')).toHaveValue('def attend(');
});

test('one Python cell cannot cancel another or read its result', async ({ page }) => {
  test.slow();
  await go(page, '/en/learn/first-code/');
  const cells = page.locator('.pycell');
  await cells.first().locator('textarea').fill('while True:\n    pass');
  await cells.nth(1).locator('textarea').fill('print(1321)');
  await cells.first().locator('.is-main').click();
  await cells.nth(1).locator('.is-main').click();
  await cells.first().getByRole('button', { name: 'Stop', exact: true }).click();
  await expect(cells.first().locator('.pycell-out')).toHaveText('Stopped.');
  await expect(cells.nth(1).locator('.pycell-out')).toHaveText('1321', { timeout: 45000 });
});

test('saved notes survive translation, a second tab and a versioned export', async ({
  page,
  context,
}) => {
  const errors = listen(page);
  const note = '记下梯度 <b>0.5</b>\nCheck the sign.';
  await go(page, '/en/wiki/backpropagation/');
  await page.locator('.reading-tools a[href="#notebook"]').click();
  const input = page.locator('#note-text');
  await input.fill(note);
  await page.locator('[data-save-note]').click();
  await page.locator('[data-language-switch]').click();
  await expect(input).toBeVisible();
  await expect(input).toHaveValue(note);
  await input.fill('local draft');
  const other = await context.newPage();
  await go(other, '/en/wiki/backpropagation/#notebook');
  await other.locator('#note-text').fill(note + '!');
  await other.locator('[data-save-note]').click();
  await expect(page.locator('[data-note-feedback]')).toContainText('标签页');
  await page.locator('[data-save-note]').click();
  await page.locator('[data-load-note]').click();
  await expect(input).toHaveValue(note + '!');
  await other.close();
  await go(page, '/en/learning/');
  await expect(page.locator('.notebook-list div p')).toHaveText(note + '!');
  await expect(page.locator('.notebook-list div b')).toHaveCount(0);
  const pending = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export progress' }).click();
  const file = await pending;
  const backup = JSON.parse(await readFile(await file.path(), 'utf8'));
  expect(backup.notes['wiki/backpropagation']).toBe(note + '!');
  const picker = page.locator('input[type=file]');
  await picker.setInputFiles({
    name: 'bad.json',
    mimeType: 'application/json',
    buffer: Buffer.from(JSON.stringify({ ...backup, notes: { 'learn/fantasy': 'not real' } })),
  });
  await expect(page.locator('.status-line')).toContainText('Import failed');
  expect(await progress(page)).toEqual(backup);
  await page.evaluate(() => localStorage.clear());
  await picker.setInputFiles(await file.path());
  await expect(page.locator('.status-line')).toContainText('imported');
  expect(await progress(page)).toEqual(backup);
  expect(errors).toEqual([]);
});

test('the diagram wall, keyboard player and bilingual history work together', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await go(page, '/en/visuals/');
  await expect(page.locator('.visual-info p').first()).toContainText(
    '1,203 diagrams · 1,000 topics',
  );
  await page.getByLabel('Search diagrams').fill('反向传播');
  await page.locator('.visual-grid button').first().click();
  await page.locator('.anim-expand').first().click();
  const box = page.locator('.anim-modal[open]');
  await expect(box).toBeVisible();
  await page.keyboard.press('ArrowRight');
  await expect(box.locator('.anim-count')).toHaveText(/^2 \//);
  await box.locator('.anim-speed').selectOption('2');
  await page.keyboard.press('Escape');
  await expect(page.locator('.anim-expand')).toBeFocused();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.visual-focus .anim-title')).toBeVisible();
  await page.getByRole('button', { name: '清空筛选' }).click();
  await expect(page.locator('.visual-grid article')).toHaveCount(12);
});

test('search exposes paper, skill and video links with no external video on page load', async ({
  page,
}) => {
  const external: string[] = [];
  page.on('request', (r) => {
    if (r.url().includes('youtube.com')) external.push(r.url());
  });
  await go(page, '/en/');
  await page.locator('[data-open-search]').click();
  const query = page.getByLabel('Search query');
  await query.fill('KV cache');
  await expect(page.locator('.search-suggest a[href="/en/explainers/kv-cache/"]')).toBeVisible();
  await page.getByLabel('Content type').selectOption('video');
  await query.fill('micrograd');
  await page.locator('.search-results a[href*="watch-VMj"]').click();
  await expect(page.locator('#watch-VMj-3S1tku0')).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await page.locator('[data-open-search]').click();
  await page.getByLabel('内容类型').selectOption('paper');
  await page.getByLabel('搜索词').fill('Attention Is All You Need');
  await page.locator('.search-results a[href="/zh/papers/attention-all-you-need/"]').click();
  await expect(page.locator('h1')).toHaveText('Attention Is All You Need');
  expect(external).toEqual([]);
});

for (const locale of ['en', 'zh'] as const) {
  test(`${locale} all guides and all guided lessons have live controls at phone and larger widths`, async ({
    page,
  }) => {
    test.setTimeout(150000);
    const errors = listen(page);
    await page.emulateMedia({
      reducedMotion: 'reduce',
      colorScheme: locale === 'en' ? 'light' : 'dark',
    });
    await go(page, `/${locale}/papers/`);
    await page.locator('#demos-only').check();
    await expect(page.locator('.paper-shelf li:visible')).toHaveCount(paperExperiments.length);
    let i = 0;
    for (const x of paperExperiments) {
      await page.setViewportSize({ width: [320, 375, 768, 1024, 1440][i++ % 5]!, height: 900 });
      await go(page, `/${locale}/papers/${x.paper}/#try`);
      const slider = page.locator('.read-knob input');
      await expect(slider).toBeEnabled();
      await slider.press('End');
      await expect(slider).toHaveValue(String(x.max));
      await slider.press('Home');
      await expect(slider).toHaveValue(String(x.min));
      await page.locator('.read-heading button').click();
      await expect(slider).toHaveValue(String(x.initial));
      await fits(page);
    }
    for (const s of stages) {
      await page.setViewportSize({ width: [390, 710, 1080, 1430][i++ % 4]!, height: 900 });
      await go(page, `/${locale}/study/${s.id}/`);
      const question = page.locator('#example-knob');
      await expect(question).toBeEnabled();
      await question.press('End');
      await page.locator('.study-check .quiz button').nth(s.check.correct).click();
      await expect(page.locator('.skill-rail a.pass[aria-current]')).toHaveCount(1);
      await fits(page);
    }
    expect(Object.values((await progress(page)).checkpoints).filter(Boolean)).toHaveLength(
      stages.length,
    );
    expect(errors).toEqual([]);
  });
}

test('all quick experiments change, reset, zoom and preserve the subject in links', async ({
  page,
}) => {
  test.setTimeout(120000);
  const errors = listen(page);
  await page.setViewportSize({ width: 390, height: 850 });
  await go(page, '/en/#explore');
  const selector = page.locator('.question-filter button');
  for (const [i, q] of miniQuestions.entries()) {
    await selector.nth(q.area + 1).click();
    await page.locator('.question-picks button').filter({ hasText: q.title.en }).click();
    const slider = page.locator('#example-knob');
    await expect(slider).toHaveValue(String(q.initial));
    await slider.press('End');
    await expect(slider).toHaveValue(String(q.max));
    if (i === 0) {
      await page.getByRole('button', { name: 'Enlarge diagram' }).click();
      await page.locator('#expanded-knob').press('Home');
      await page.keyboard.press('Escape');
      await expect(slider).toHaveValue(String(q.min));
    }
    await page.getByRole('button', { name: 'Reset this example' }).click();
    await expect(slider).toHaveValue(String(q.initial));
    await fits(page);
  }
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.question-picks [aria-pressed=true]')).toContainText(
    miniQuestions.at(-1)!.title.zh,
  );
  expect(errors).toEqual([]);
});

test('storage failure leaves reading and interactivity intact', async ({ page }) => {
  await page.addInitScript(() => {
    for (const k of ['localStorage', 'sessionStorage'])
      Object.defineProperty(window, k, {
        get() {
          throw new Error('Unavailable');
        },
      });
  });
  await go(page, '/en/study/python/');
  await page.locator('.quiz button').nth(1).click();
  await expect(page.locator('.quiz [role=status]')).toContainText('could not save');
  await go(page, '/en/wiki/transformer/#notebook');
  await page.locator('#note-text').fill('still visible');
  await page.locator('[data-save-note]').click();
  await expect(page.locator('[data-note-feedback]')).toContainText('unavailable');
  await expect(page.locator('.article-prose h2').first()).toBeVisible();
});
