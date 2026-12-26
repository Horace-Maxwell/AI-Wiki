import { test, expect, type Page } from '@playwright/test';
import { emptyProgress, progressKey, type Progress, today } from '../../src/lib/progress';
import { lessonOrder } from '../../src/data/lessons';
import { stages } from '../../src/data/study';
import { repairs } from '../../src/data/repairs';
import { pathStops } from '../../src/data/paths';
const state: Progress = {
  ...emptyProgress(),
  lessons: ['what-ai-does', 'variables'],
  bookmarks: ['transformer', 'gradient-descent'],
  lessonBookmarks: ['backprop'],
  read: ['ai-origins'],
  outputs: { backprop: false },
  checkpoints: { gpt: false },
  pathChecks: { 'research-2': false },
  repairs: { mask: false },
  notes: {
    'wiki/transformer': 'My angle Δθ\n<em>Private</em>',
    'learn/backprop': 'Try this with x = 2.',
  },
  practice: { 'what-ai-does-1': [2, today() + 3] },
};
async function init(page: Page, value: Progress = state, width = 1350, hash = '') {
  await page.setViewportSize({ width, height: 870 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/en/learning/' + hash);
  await page.locator('.desk[data-ready=true]').waitFor();
  await page.evaluate(
    ([key, data]) => localStorage.setItem(key!, data!),
    [progressKey, JSON.stringify(value)],
  );
  await page.reload();
  await page.locator('.desk[data-ready=true]').waitFor();
}
const get = (p: Page) =>
  p.evaluate((key) => JSON.parse(localStorage.getItem(key) ?? '{}'), progressKey);
const fit = async (p: Page) =>
  expect(
    await p.evaluate(
      () =>
        document.documentElement.scrollWidth <= innerWidth &&
        [
          ...document.querySelectorAll(
            '.desk,.desk-book,.desk-meter,.desk-library-head nav,.desk-task,.desk-course,.desk-practice',
          ),
        ].every((e) => e.scrollWidth <= e.clientWidth + 1),
    ),
  ).toBe(true);
test('continue, retry and due count use the same queues as the actual exercises', async ({
  page,
}) => {
  await init(page);
  await expect(page.locator('.desk-course a')).toHaveAttribute('href', '/en/learn/lists/');
  await expect(page.locator('.desk-due')).toHaveText('3 due for review');
  for (const [group, href] of Object.entries({
    outputs: 'learn/backprop/#practice',
    repairs: 'explainers/code-review/?task=mask',
    pathChecks: 'paths/?stop=2#research',
    checkpoints: 'study/gpt/',
  })) {
    await expect(page.locator('[data-track=' + group + ']')).toHaveAttribute('href', '/en/' + href);
  }
  await page.locator('.desk-due').click();
  await expect(page.locator('.practice .quiz')).toBeVisible();
  await expect(page.locator('.practice')).toContainText('Question 1 of 3');
  expect(await get(page)).toEqual(state);
});
test('searches across languages and note text, preserves the shelf and never places the query in a URL', async ({
  page,
}) => {
  await init(page, state, 390, '#notes');
  await expect(page.locator('.desk-library-head h2')).toBeInViewport();
  const search = page.locator('.desk-library-head input');
  await search.fill('Δθ');
  await expect(page.locator('.desk-book')).toHaveCount(1);
  await expect(page.locator('.desk-book p')).toContainText('<em>Private</em>');
  await expect(page.locator('.desk-book em')).toHaveCount(0);
  await page.locator('[data-language-switch]').click();
  await expect(search).toHaveValue('Δθ');
  await expect(page.locator('.desk-book a')).toHaveAttribute(
    'href',
    '/zh/wiki/transformer/#notebook',
  );
  expect(decodeURIComponent(page.url())).not.toContain('Δθ');
  await page.locator('.desk-library-head nav button').first().click();
  await search.fill('gradient descent');
  await expect(page.locator('.desk-book a')).toHaveAttribute('href', '/zh/wiki/gradient-descent/');
  await fit(page);
});
test('removal and import can be undone without merging the three lists', async ({ page }) => {
  await init(page, state, 380);
  await page.locator('#saved-lessons button').click();
  await expect(page.locator('#saved-lessons')).toHaveCount(0);
  expect((await get(page)).notes).toEqual(state.notes);
  await page.getByRole('button', { name: 'Undo removal' }).click();
  expect(await get(page)).toEqual(state);
  await page.locator('.desk-library-head nav button').last().click();
  await page.locator('.desk-book button').click();
  await expect(page.locator('.desk-empty')).toBeVisible();
  await page.getByRole('button', { name: 'Undo removal' }).click();
  expect(await get(page)).toEqual(state);
  const uploaded = { ...emptyProgress(), read: ['softmax'] };
  await page
    .locator('input[type=file]')
    .setInputFiles({
      name: 'export.json',
      mimeType: 'application/json',
      buffer: Buffer.from(JSON.stringify(uploaded)),
    });
  await expect(page.getByRole('status')).toContainText('imported');
  expect(await get(page)).toEqual(uploaded);
  await page.getByRole('button', { name: 'Undo import' }).click();
  expect(await get(page)).toEqual(state);
  await fit(page);
});
test('a later edit in a second tab invalidates undo', async ({ page, context }) => {
  await init(page);
  await page.locator('#saved-lessons button').click();
  await expect(page.getByRole('button', { name: 'Undo removal' })).toBeVisible();
  const other = await context.newPage();
  await other.goto('/en/learning/');
  await other.evaluate((key) => {
    const p = JSON.parse(localStorage.getItem(key)!);
    p.notes['wiki/transformer'] = 'A new thought.';
    localStorage.setItem(key, JSON.stringify(p));
  }, progressKey);
  await expect(page.getByRole('button', { name: 'Undo removal' })).toHaveCount(0);
  await expect(page.locator('.desk-book').filter({ hasText: 'A new thought.' })).toBeVisible();
  await other.close();
  expect((await get(page)).notes['wiki/transformer']).toBe('A new thought.');
});
test('large notebooks, complete course, all checks, no artificial due items and pagination at 320px', async ({
  page,
}) => {
  const flags = (items: { id: string }[]) => Object.fromEntries(items.map((o) => [o.id, true]));
  const lessons = lessonOrder.map((o) => o.lesson);
  const p: Progress = {
    ...state,
    notes: { 'wiki/softmax': 'θ'.repeat(4000) },
    lessons: lessons.map((o) => o.id),
    lessonBookmarks: lessons.map((o) => o.id),
    checkpoints: flags(stages),
    pathChecks: flags(pathStops),
    repairs: flags(repairs),
    outputs: flags(lessons.slice(1)),
    practice: Object.fromEntries(
      lessons.flatMap(({ id }) => [1, 2].map((i) => [id + '-' + i, [3, today() + 5]])),
    ),
  };
  await init(page, p, 320);
  await expect(page.locator('.desk-course h2')).toHaveText('All lessons finished');
  await expect(page.locator('.desk-due')).toHaveText('Review lessons');
  await fit(page);
  await expect(page.locator('.desk-book')).toHaveCount(8);
  await page.locator('.desk-load').press('Enter');
  await expect(page.locator('.desk-book')).toHaveCount(16);
  await fit(page);
  await page.locator('.desk-library-head nav button').nth(1).click();
  await fit(page);
  await expect(page.locator('.desk-book p')).toHaveText(p.notes!['wiki/softmax']!);
});
test('blocked storage keeps a useful first lesson and reports a failed import', async ({
  page,
}) => {
  await page.addInitScript(() =>
    Object.defineProperty(window, 'localStorage', {
      get() {
        throw Error('blocked');
      },
    }),
  );
  await page.goto('/zh/learning/');
  await page.locator('.desk[data-ready=true]').waitFor();
  await expect(page.locator('.desk-course a')).toHaveAttribute('href', '/zh/learn/what-ai-does/');
  await page
    .locator('input[type=file]')
    .setInputFiles({
      name: 'state.json',
      mimeType: 'application/json',
      buffer: Buffer.from(JSON.stringify(state)),
    });
  await expect(page.getByRole('status')).toContainText('未能保存');
  await expect(page.locator('.desk-empty')).toBeVisible();
});
