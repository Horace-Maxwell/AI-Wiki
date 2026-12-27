import { test, expect, type Page, type Locator } from '@playwright/test';

const langLink = '.rg-actions a';
async function visit(page: Page, path: string) {
  const response = await page.goto(path);
  expect(response?.ok(), path).toBeTruthy();
  await expect(page.locator('.guide-open:enabled')).toBeVisible();
}
async function dimensions(area: Locator) {
  await expect(area).toBeVisible();
  const over = await area.evaluate((e) =>
    [
      e,
      ...e.querySelectorAll(
        '.rg-body,.rg-top,.rg-bottom,.rg-actions,.rg-pair,.rg-trace,.rg-graph,.rg-table,.rg-check,.demo-frames',
      ),
    ]
      .filter((el) => el.scrollWidth > el.clientWidth + 2)
      .map((el) => el.className),
  );
  expect(over).toEqual([]);
}
async function exercise(page: Page) {
  const box = page.locator('.page-guide');
  await box.locator('[data-walk="check"]').click();
  const choices = box.locator('.rg-options button');
  if (await choices.count()) {
    await choices.first().click();
    await expect(box.locator('[data-correct="true"]')).toHaveCount(1);
  } else await box.locator('.rg-check>.rg-secondary').click();
  await expect(box.locator('.rg-explain')).toBeVisible();
  await dimensions(box);
}
test.describe('Page guide', () => {
  test.use({ reducedMotion: 'reduce' });
  test('two independent diagrams, a branch rewind, and frame links in both languages', async ({
    page,
  }) => {
    await visit(page, '/en/wiki/backpropagation/');
    const trigger = page.locator('[data-reader-open="compare"]');
    await trigger.click();
    const area = page.locator('.page-guide'),
      pictures = area.locator('.rg-svg svg'),
      inputs = area.locator('.rg-strip input');
    await expect(pictures).toHaveCount(2);
    const first = pictures.first(),
      last = pictures.last();
    const frozen = await first.innerHTML(),
      end = await last.innerHTML();
    await inputs.last().press('ArrowLeft');
    expect(await first.innerHTML()).toBe(frozen);
    expect(await last.innerHTML()).not.toEqual(end);
    await inputs.last().press('End');
    await expect.poll(() => last.innerHTML()).toBe(end);
    const markers = await pictures.locator('defs [id]').evaluateAll((els) => els.map((x) => x.id));
    expect(new Set(markers).size).toBe(markers.length);
    expect(markers.length).toBeGreaterThan(10);
    const titles = area.locator('.rg-scene-title h3'),
      old = await titles.innerText();
    await area.locator('.rg-scenes button').last().click();
    await expect(titles).not.toHaveText(old);
    await expect(inputs.first()).toHaveValue('1');
    await inputs.last().press('Home');
    await inputs.first().press('ArrowRight');
    await area.locator('.rg-controls:not(.rg-scenes) button').first().click();
    await expect(inputs.first()).toHaveValue('1');
    await expect(inputs.last()).toHaveValue('2');
    await expect(area.locator(langLink)).toHaveAttribute('href', /diagram=2&frames=1\.2/);
    await area.locator(langLink).click();
    await expect(page).toHaveURL(/\/zh\/wiki\/backpropagation\/$/);
    await expect(area.locator('.rg-scenes [aria-pressed=true]')).toHaveText(/2/);
    await expect(inputs.last()).toHaveValue('2');
    const zoom = area.locator('.rg-strip [aria-pressed]').first();
    await zoom.click();
    await expect(area.locator('.rg-image[tabindex="0"]')).toHaveCount(1);
    await zoom.click();
    await exercise(page);
    await page.keyboard.press('Escape');
    await expect(area).toHaveCount(0);
  });
  test('keyboard and terms preserve the original article, and guide practice never records a grade', async ({
    page,
  }) => {
    await visit(page, '/en/wiki/transformer/');
    await page.locator('.guide-open').focus();
    const before = await page.evaluate(() => JSON.stringify(localStorage));
    await page.keyboard.press('?');
    const box = page.locator('dialog.page-guide');
    await expect(box).toBeVisible();
    const word = box.locator('.rg-words button').first();
    await word.click();
    await expect(box.locator('.rg-pop p')).toContainText(await word.innerText());
    await page.keyboard.press('Escape');
    await expect(box.locator('.rg-pop')).toHaveCount(0);
    await expect(word).toBeFocused();
    await exercise(page);
    await expect(box.locator('.rg-explain')).toBeVisible();
    await box.locator('.rg-check>.rg-secondary').click();
    await expect(box.locator('.rg-explain')).toHaveCount(0);
    await page.keyboard.press('Escape');
    await expect(box).toHaveCount(0);
    await expect(page.locator('.guide-open')).toBeFocused();
    expect(await page.evaluate(() => JSON.stringify(localStorage))).toBe(before);
  });
  test('on a phone the exact QKV step and setting travel between languages', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 718 });
    await visit(page, '/en/learn/qkv/');
    await page.locator('.guide-cue button').click();
    const area = page.locator('.page-guide');
    const slider = area.locator('#rg-slider');
    await expect(slider).toHaveValue('4');
    await expect(area.locator('.rg-readout')).toContainText('1.196, 2.413');
    await area.locator('.rg-ladder button').nth(1).click();
    await expect(area.locator('.worked-lines annotation').first()).toContainText('0.80443');
    const show = area.locator('.rg-calculation');
    await show.press('Enter');
    const active = area.locator('.rg-substitution .worked-lines annotation');
    await expect(active.nth(1)).toContainText('1.196,2.413');
    await slider.press('ArrowLeft');
    await slider.press('ArrowLeft');
    await expect(area.locator('.rg-example .worked-head')).toContainText('Worked example');
    await expect(area.locator('.rg-example annotation').first()).toContainText('0.80443');
    await expect(active.first()).toContainText('=0.5');
    await expect(active.nth(1)).toContainText('=(1.5,1.5)');
    await expect(show).toHaveAttribute('aria-expanded', 'true');
    await expect(slider).toHaveValue('2');
    await expect(area.locator('.rg-graph .review-plot')).toContainText('50%');
    await dimensions(area);
    await expect(area.locator(langLink)).toHaveAttribute('href', /walk=example&walkStep=2&dial=2/);
    await area.locator(langLink).click();
    await expect(slider).toHaveValue('2');
    await expect(area.locator('.rg-readout')).toContainText('分数 [3, 3]');
    await expect(show).toContainText('代入当前数值');
    await show.click();
    await expect(active.nth(1)).toContainText('=(1.5,1.5)');
    await expect(area.locator('.rg-ladder button[aria-pressed=true]')).toContainText('2');
    await area.locator('.rg-trial button').first().click();
    await expect(slider).toHaveValue('4');
    await expect(active.nth(1)).toContainText('1.196,2.413');
    await area.locator('.rg-primary').click();
    await expect(area.locator('.worked-lines annotation').first()).toContainText('2.413');
    await exercise(page);
    await area.locator('.rg-primary').click();
    await expect(area).toHaveCount(0);
  });
  test('the paper separates a related diagram, findings and limits, then jumps to the actual note', async ({
    page,
  }) => {
    await visit(page, '/en/papers/attention-all-you-need/?walk=compare&frames=2.4');
    const guide = page.locator('.page-guide');
    await expect(guide.locator('.rg-strip input').last()).toHaveValue('4');
    await expect(guide.locator('.rg-scene-title small')).toContainText('Related concept');
    await guide.locator('.rg-primary').click();
    await expect(guide.locator('.rg-example')).toContainText('28.4');
    await guide.locator('.rg-term').first().click();
    await expect(guide.locator('.rg-pop')).toContainText('BLEU');
    await guide.locator('.rg-pop>button').click();
    await guide.locator('.rg-ladder button').last().click();
    await expect(guide.locator('.rg-link')).toHaveAttribute('href', '#limits');
    await guide.locator('.rg-link').click();
    await expect(guide).toHaveCount(0);
    await expect(page).toHaveURL(/#limits$/);
    await expect(page.locator('#limits')).toBeInViewport();
  });
  test('lab data, study phases and a project use the page’s own evidence', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 846 });
    await visit(page, '/zh/labs/causal/?walk=example');
    const area = page.locator('.page-guide');
    const last = area.locator('.rg-table tbody tr').last();
    await expect(last.locator('td')).toHaveText(['2', '2']);
    await expect(area.locator('.rg-table')).toContainText('−1.2');
    await exercise(page);
    await visit(page, '/en/study/attention/?walk=example&walkStep=2');
    await expect(area.locator('.study-art')).toBeVisible();
    await expect(area.locator('.worked-lines math').first()).toBeAttached();
    await expect(area.locator('.rg-ladder button[aria-pressed=true]')).toContainText('2');
    await exercise(page);
    await visit(page, '/zh/projects/text-classification/?walk=example');
    await expect(area.locator('.rg-code pre').first()).toBeVisible();
    await area.locator('.rg-result summary').click();
    await expect(area.locator('.rg-result pre')).toBeVisible();
    await area.locator('.rg-primary').click();
    await expect(area.locator('.rg-link')).toHaveAttribute('href', '#step-2');
    await exercise(page);
  });
  test('a separate small demo changes without training the page model', async ({ page }) => {
    await visit(page, '/en/explainers/train-gpt/');
    await expect(page.locator('astro-island[client="load"][ssr]')).toHaveCount(0);
    await page.locator('[data-train]').click();
    const player = page.locator('.gpt-player input');
    await expect(page.locator('[data-train-loss]')).toHaveText('0.381', { timeout: 24000 });
    await player.fill('17');
    await expect(player).toHaveValue('17');
    const old = await player.inputValue();
    const href = page.url();
    await page.locator('.guide-open').click();
    const area = page.locator('.page-guide');
    await area.locator('[data-walk=example]').click();
    await expect(area.locator('.rg-note')).toContainText('12.1%');
    await area.locator('.rg-scrub input').press('End');
    await expect(area.locator('.rg-note')).toContainText('91.3%');
    await dimensions(area);
    await page.keyboard.press('Escape');
    await expect(player).toHaveValue(old);
    await expect(page).toHaveURL(href);
  });
  test('history has the dated proposal and meeting. Typing a question mark does not open a guide', async ({
    page,
  }) => {
    await visit(page, '/en/history/');
    const input = page.locator('#event-query');
    await input.focus();
    await page.keyboard.press('?');
    await expect(page.locator('.page-guide')).toHaveCount(0);
    await input.fill('');
    await page.locator('.guide-open').click();
    const links = page.locator('.rg-journey li');
    await expect(links.nth(0)).toContainText('1955');
    await expect(links.nth(1)).toContainText('1956');
    await links.nth(1).locator('a').click();
    await expect(page.locator('#dartmouth')).toBeInViewport();
    await expect(page.locator('dialog.page-guide')).toHaveCount(0);
  });
});

test('switching from inside the guide preserves both the QKV lesson and the selected evidence', async ({
  page,
}) => {
  await visit(page, '/en/papers/attention-all-you-need/#qkv');
  const board = page.locator('#qkv');
  await expect(board.locator('.qv-outcome')).toHaveText('[0.277, 1.678]');
  await expect(page.locator('astro-island[client=load][ssr]')).toHaveCount(0);
  await expect(board.locator('.qv-value').nth(1)).toBeEnabled();
  await board.locator('.qv-value').nth(1).press('Enter');
  await board.getByRole('slider').press('End');
  await expect(board.locator('.qv-outcome')).toHaveText('[2.587, 1.678]');
  await page.locator('.guide-open').click();
  const box = page.locator('.page-guide');
  await box.locator('[data-walk=evidence]').click();
  await box.locator('.rg-ladder button').nth(1).click();
  await box.locator(langLink).click();
  await expect(box.locator('.rg-ladder [aria-pressed=true]')).toContainText('2');
  await expect(box.locator('#rg-title')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(board.locator('.qv-outcome')).toHaveText('[2.587, 1.678]');
  await expect(page).toHaveURL(/\/zh\/papers\/attention-all-you-need\/#qkv$/);
});
test('the relaunched lab index opens its own experiment guide independently of the explainer overview', async ({
  page,
}) => {
  await visit(page, '/en/explainers/#experiments');
  await page.locator('[data-reader-open=labs]').click();
  await expect(page.locator('.rg-journey a').first()).toHaveAttribute(
    'href',
    '/en/labs/overfitting/',
  );
  await page.locator(langLink).click();
  await expect(page.locator('.rg-journey a').first()).toHaveAttribute(
    'href',
    '/zh/labs/overfitting/',
  );
  await page.keyboard.press('Escape');
  await expect(page.locator('.page-guide')).toHaveCount(0);
  await page.locator('.guide-open').click();
  await expect(page.locator('.rg-journey a').first()).toHaveAttribute(
    'href',
    '/zh/explainers/transformer/',
  );
});

test('close reading keeps the real formula and a live route back to the derivation', async ({
  page,
}) => {
  await visit(page, '/en/wiki/transformer/?walk=example');
  const area = page.locator('.page-guide');
  const math = area.locator('.rg-formula');
  await expect(math.first()).toBeVisible();
  const tex = await page.locator('#equation-1 annotation').first().textContent();
  await expect(math.first().locator('annotation').first()).toHaveText(tex!);
  await expect(area.locator('.rg-goal')).toContainText('matrix shapes');
  await dimensions(area);
  await math.first().locator('a').click();
  await expect(area).toHaveCount(0);
  await expect(page.locator('#equation-1')).toBeInViewport();
  await visit(page, '/zh/wiki/ai-origins/?walk=example');
  await expect(area.locator('.rg-excerpt')).toContainText('1955');
  await expect(area.locator('.rg-excerpt')).toContainText('1956');
  await expect(area.locator('.rg-excerpt a').first()).toHaveAttribute('href', /^https:\/\//);
  await area.locator('.rg-ladder button').last().click();
  await expect(area.locator('.rg-passage a[href="#limitations"]')).toHaveCount(1);
  await expect(area.locator('.rg-passage a[href="#references"]')).toHaveCount(1);
  await dimensions(area);
  await visit(page, '/en/wiki/hopfield-networks/?walk=example&walkStep=3');
  await expect(area.locator('.rg-excerpt')).toContainText('Small classical capacity');
});

test('the embedded charts use their compact layout at 320 pixels', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 780 });
  for (const id of ['backpropagation', 'classic', 'rewards', 'generate']) {
    await visit(page, '/en/explainers/' + id + '/?walk=example');
    const area = page.locator('.page-guide');
    const range = area.locator('.rg-scrub input');
    await expect(range).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    await dimensions(area);
    await range.press('End');
    await dimensions(area);
  }
});
