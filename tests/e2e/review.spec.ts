import { expect, test, type Page, type Locator } from '@playwright/test';
import { emptyProgress, today, progressKey } from '../../src/lib/progress';
import type { Question } from '../../src/lib/lesson-questions';
const root = '/en/learn/practice/';
const panel = (page: Page, key: string) => page.locator('#check-' + key);
const bank = async (page: Page, lang = 'en') =>
  (await (await page.request.get('/practice/' + lang + '.json')).json()) as Question[];
async function practice(page: Page) {
  return await page.evaluate(
    (k) => JSON.parse(localStorage.getItem(k) ?? '{}').practice ?? {},
    progressKey,
  );
}
async function choice(page: Page, list: Question[], right: boolean) {
  const section = page.locator('.round-check');
  const key = await section.getAttribute('data-key');
  const q = list.find((q) => q.key === key)!;
  const want = q.options.find((o) => !!o.right === right)!.text;
  const button = section.getByRole('button', { name: want, exact: true });
  await expect(button).toBeVisible();
  return button;
}
async function openInline(page: Page, key: string) {
  const section = panel(page, key);
  await section.scrollIntoViewIfNeeded();
  await expect(section.locator('xpath=ancestor::astro-island[1]')).not.toHaveAttribute('ssr', '');
  return section;
}
async function solve(section: Locator) {
  const choices = section.locator('.wc-answers button');
  for (let i = 0; i < 3; i++) {
    if (await section.locator('.is-right').count()) break;
    await choices.nth(i).click();
  }
  await expect(section.locator('.wc-math')).toBeVisible();
}
test.beforeEach(async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
});
test('both inline answers and two different sliders transfer together, without grading', async ({
  page,
}) => {
  const questions = await bank(page);
  await page.goto('/en/learn/backprop/');
  for (const key of ['backprop-1', 'backprop-2']) {
    const area = await openInline(page, key);
    const q = questions.find((q) => q.key === key)!;
    await area
      .locator('.wc-answers button')
      .nth(q.options.findIndex((o) => o.right))
      .click();
    await area.getByRole('slider').press('End');
    await expect(area.locator('.wc-math')).toContainText(key.endsWith('1') ? '192' : '48');
  }
  await expect.poll(() => practice(page)).toEqual({});
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/zh\/learn\/backprop\/$/);
  for (const key of ['backprop-1', 'backprop-2']) {
    const area = await openInline(page, key);
    await expect(area.locator('.is-right')).toHaveCount(1);
    await expect(area.getByRole('slider')).toHaveValue(key.endsWith('1') ? '4' : '1');
  }
  await expect.poll(() => practice(page)).toEqual({});
  await panel(page, 'backprop-1').getByRole('button', { name: '再答一次' }).click();
  await expect(panel(page, 'backprop-1').locator('.is-right')).toHaveCount(0);
  await expect(panel(page, 'backprop-2').locator('.is-right')).toHaveCount(1);
  await page.locator('.recall-link a').click();
  await expect(page.locator('.review-meta h2')).toContainText('共 2 题');
});
test('first keyboard attempt controls credit and retry starts clean after a language switch', async ({
  page,
}) => {
  const en = await bank(page);
  await page.goto(root + '?q=backprop-1');
  const section = panel(page, 'backprop-1');
  await expect(section.locator('h3')).toBeFocused();
  await section.getByRole('button', { name: 'Get a hint' }).click();
  await expect(section.locator('.wc-hint')).toContainText('Hold h fixed');
  const wrong = await choice(page, en, false),
    correct = await choice(page, en, true);
  const key = await wrong.getAttribute('aria-keyshortcuts');
  await page.keyboard.press(key!);
  await expect(wrong).toHaveClass(/is-wrong/);
  await expect.poll(() => practice(page)).toEqual({ 'backprop-1': [0, today()] });
  await section.getByRole('button', { name: 'Work it out' }).click();
  await section.getByRole('slider').press('Home');
  await expect(section.getByRole('slider')).toBeFocused();
  await expect(section.getByRole('slider')).toHaveValue('1');
  const pos = await correct.getAttribute('aria-keyshortcuts');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL('/zh/learn/practice/?q=backprop-1');
  await expect(section.getByRole('slider')).toHaveValue('1');
  await expect(section.locator('.is-wrong')).toHaveAttribute('aria-keyshortcuts', key!);
  await section.locator('h3').press(pos!);
  await section.getByRole('button', { name: '查看结果' }).click();
  await expect(page.locator('.review-summary')).toContainText('第一次选择');
  await expect.poll(() => practice(page)).toEqual({ 'backprop-1': [0, today()] });
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.review-meta h2')).toContainText('0 of 1 right the first time');
  await page.getByRole('button', { name: 'Retry missed questions' }).click();
  await expect(section.locator('.wc-answers button[aria-pressed=true]')).toHaveCount(0);
  await expect(section.getByRole('slider')).toHaveCount(0);
  await (await choice(page, en, true)).click();
  await expect.poll(() => practice(page)).toEqual({ 'backprop-1': [1, today() + 1] });
  await section.getByRole('button', { name: 'See the result' }).click();
  await expect(page.locator('.review-summary')).toContainText('You solved the whole set');
  await expect(page.locator('.review-summary a')).toHaveAttribute(
    'href',
    '/en/learn/backprop/#check-backprop-1',
  );
});
test('choose a lesson, filter a module, complete a round, replay only first misses', async ({
  page,
}) => {
  const qs = await bank(page);
  await page.goto(root);
  const picker = page.locator('.review-picker');
  await expect(picker.locator('.review-find>button')).toHaveCount(45);
  await picker.getByRole('combobox').selectOption('llm');
  await expect(picker.locator('.review-find>button')).toHaveCount(12);
  await picker.getByRole('searchbox').fill('causal mask');
  await expect(picker.locator('.review-find>button')).toHaveCount(1);
  await picker.locator('.review-find>button').click();
  await expect(page).toHaveURL(root + '?lesson=no-peeking');
  await expect(page.locator('.review-sequence li')).toHaveCount(2);
  await page.locator('.review-meta button').click();
  await picker.locator('.review-choices button').nth(2).click();
  await expect(page).toHaveURL(root + '?part=math');
  await expect(page.locator('.review-sequence li')).toHaveCount(8);
  const missed = [];
  for (let i = 0; i < 8; i++) {
    const area = page.locator('.round-check');
    await expect(page.locator('[aria-current="step"]')).toContainText(String(i + 1));
    if (i % 3 === 0) {
      missed.push(await area.getAttribute('data-key'));
      await (await choice(page, qs, false)).click();
    }
    await (await choice(page, qs, true)).click();
    await area.locator('.button.primary').click();
  }
  await expect(page.locator('.review-meta h2')).toContainText('5 of 8 right the first time');
  await expect(page.locator('.review-report [data-retry=true]')).toHaveCount(3);
  await page.locator('.review-summary-actions button').last().click();
  await page.getByRole('button', { name: 'Missed last time · 3' }).click();
  await expect(page.locator('.review-sequence li')).toHaveCount(3);
  for (let i = 0; i < 3; i++) {
    const area = page.locator('.round-check');
    expect(missed).toContain(await area.getAttribute('data-key'));
    await (await choice(page, qs, true)).click();
    await area.locator('.button.primary').click();
  }
  await expect(page.locator('.review-meta h2')).toContainText('3 of 3 right the first time');
});
test('only complete lessons are due, and a translated correct answer is never recorded twice', async ({
  page,
}) => {
  await page.goto(root);
  const data = {
    ...emptyProgress(),
    lessons: ['probability'],
    practice: { 'probability-1': [1, today() + 1], 'probability-2': [1, today() - 1] },
  };
  await page.evaluate(
    ([k, v]) => localStorage.setItem(k!, v!),
    [progressKey, JSON.stringify(data)],
  );
  await page.goto(root + '?due=1');
  await expect(page.locator('.review-meta h2')).toHaveText('Question 1 of 1');
  await (await choice(page, await bank(page), true)).click();
  await page.locator('[data-language-switch]').click();
  const area = panel(page, 'probability-2');
  await expect(area.locator('.is-right')).toHaveCount(1);
  await area.getByRole('slider').press('End');
  await area.locator('.button.primary').click();
  await page.locator('.review-summary-actions button').last().click();
  await expect(page.locator('.practice-main')).toBeDisabled();
  await expect.poll(async () => (await practice(page))['probability-2']).toEqual([2, today() + 3]);
});
test('animation advances on request, manual input stops it, page scroll stops it and reset restores the original', async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto(root + '?q=backprop-1');
  const area = panel(page, 'backprop-1');
  await solve(area);
  const player = area.locator('.wc-playback button').first(),
    slider = area.getByRole('slider');
  await player.click();
  await expect(player).toHaveAttribute('aria-pressed', 'true');
  await expect(slider).toHaveValue('3.25', { timeout: 4500 });
  await slider.press('Home');
  await expect(player).toHaveAttribute('aria-pressed', 'false');
  await expect(slider).toHaveValue('1');
  await player.click();
  await expect(player).toHaveAttribute('aria-pressed', 'true');
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
  await expect(area.locator('.wc-frame')).not.toBeInViewport({ ratio: 0.1 });
  await expect(player).toHaveAttribute('aria-pressed', 'false');
  await area.locator('.wc-reset').click();
  await expect(slider).toHaveValue('3');
  await slider.press('End');
  await player.click();
  await expect(slider).toHaveValue('1');
  await player.click();
  await expect(player).toHaveAttribute('aria-pressed', 'false');
});
test('recovery on missing question data and blocked storage, with a phone layout', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 650 });
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get() {
        throw Error('Unavailable');
      },
    });
    Object.defineProperty(window, 'sessionStorage', {
      get() {
        throw Error('Unavailable');
      },
    });
  });
  await page.route('**/practice/en.json', (r) => r.fulfill({ status: 503, body: '' }), {
    times: 1,
  });
  await page.goto(root + '?q=layers-1');
  await page.getByRole('button', { name: 'Retry', exact: true }).click();
  const area = panel(page, 'layers-1');
  await solve(area);
  await expect(page.locator('.review-live [role=alert]')).toContainText('could not save');
  await expect(area.locator('.review-plot')).toHaveAttribute('data-drawing', 'fork');
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBe(0);
  await area.locator('.button.primary').click();
  await expect(page.locator('.review-report')).toBeVisible();
});
for (const lesson of ['kv-cache', 'train-gpt']) {
  test(lesson + ' has two translated, live examples and records no grades', async ({ page }) => {
    await page.goto('/en/explainers/' + lesson + '/');
    for (let i = 1; i <= 2; i++) {
      const area = await openInline(page, lesson + '-' + i);
      await solve(area);
      await area.getByRole('slider').press('Home');
    }
    await page.locator('[data-language-switch]').click();
    for (let i = 1; i <= 2; i++) {
      const area = await openInline(page, lesson + '-' + i);
      await expect(area.locator('.is-right')).toHaveCount(1);
      await expect(area.getByRole('slider')).toHaveValue(
        lesson === 'kv-cache' ? (i === 1 ? '128' : '4') : '0',
      );
    }
    await expect.poll(() => practice(page)).toEqual({});
    await expect(page).toHaveURL(new RegExp('/zh/explainers/' + lesson + '/'));
  });
}
