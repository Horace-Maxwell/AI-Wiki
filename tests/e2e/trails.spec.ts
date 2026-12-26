import { test, expect, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { challenges } from '../../src/data/trails';
import { paths } from '../../src/data/paths';
import { progressKey } from '../../src/lib/progress';

async function load(page: Page, url: string, width = 1480) {
  await page.setViewportSize({ width, height: 900 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto(url);
  await expect(page.locator('.trail-chooser[data-ready=true]')).toBeVisible();
}
const report = (p: Page) =>
  p.evaluate((key) => JSON.parse(localStorage.getItem(key) ?? '{}'), progressKey);
const fits = async (p: Page) =>
  expect(
    await p.evaluate(
      () =>
        document.documentElement.scrollWidth <= innerWidth &&
        [
          ...document.querySelectorAll(
            '.trail-practice,.trail-map,.trail-change,.trail-body,.trail-tabs a,.trail-stop,.trail-chart,.trail-change .worked-lines,.trail-change .live-tex',
          ),
        ].every((e) => e.scrollWidth <= e.clientWidth + 1),
    ),
  ).toBe(true);
for (const locale of ['en', 'zh'] as const)
  test(`${locale} path questions, wrong answer, retry, transfer to a project`, async ({ page }) => {
    await load(page, `/${locale}/paths/`, locale === 'en' ? 1400 : 360);
    const panel = page.locator('.trail-practice');
    for (const [n, path] of paths.entries()) {
      await page.locator('.trail-tabs a').nth(n).click();
      const titles = page.locator('.trail-stop:visible h3 button');
      await expect(titles).toHaveCount(3);
      for (const [j, s] of path.stages.entries()) {
        if (j > 0) await titles.nth(j).click();
        const key = path.id + '-' + (j + 1);
        const c = challenges[key]!;
        await expect(panel).toHaveAttribute('data-scene', c.scene);
        await expect(page.locator('.trail-article:visible')).toHaveCount(s.topics.length);
        await expect(page.locator('.trail-play:visible')).toHaveCount(s.topics.length);
        await expect(panel.locator('legend')).toHaveText(c.prompt[locale]);
        const wrong = (c.answer + 1) % 3;
        await panel.locator('input').nth(wrong).check();
        await panel.locator('.trail-main').click();
        await expect(panel.locator('.trail-feedback')).toContainText(
          c.choices[wrong]!.feedback[locale],
        );
        expect((await report(page)).pathChecks[key]).toBe(false);
        await panel.locator('.trail-actions button').first().click();
        await expect(panel.locator('input:checked')).toHaveCount(0);
        await panel.locator('input').nth(c.answer).check();
        await panel.locator('.trail-main').click();
        await expect(panel.locator('.trail-feedback[data-pass=true]')).toBeVisible();
        expect((await report(page)).pathChecks[key]).toBe(true);
        const initial = await panel.locator('legend').innerText();
        const range = panel.locator('[type=range]');
        await range.press('Home');
        const previous = await panel.locator('.trail-change p').innerText();
        await range.press('End');
        await expect(range).toBeFocused();
        if (!['proposal', 'validation', 'hours'].includes(c.scene)) {
          const box = panel.locator('.trail-change .worked-math');
          await expect(box.locator('math annotation')).toHaveCount(2);
          await box.locator('.worked-head button').click();
          await expect(box.locator('.worked-source code')).toContainText(
            (await box.locator('annotation').last().textContent())!,
          );
          await box.locator('.worked-head button').click();
        }
        await expect(panel.locator('.trail-change p')).not.toHaveText(previous);
        expect(await panel.locator('legend').innerText()).toBe(initial);
        if (j === 2)
          await expect(panel.locator('.trail-actions a')).toHaveAttribute('href', /projects/);
        await fits(page);
      }
    }
    const data = await report(page);
    expect(data.read).toHaveLength(0);
    expect(data.quizzes).toEqual({});
    expect(data.checkpoints).toBeUndefined();
    expect(data.projects).toEqual({});
    expect(Object.values(data.pathChecks)).toEqual(Array(12).fill(true));
  });
test('a shared phone link, standalone stop, locale change, keyboard and back stack', async ({
  page,
}) => {
  await load(page, '/en/paths/?stop=2#mathematics', 390);
  await expect(page.locator('.trail-head h1')).toBeInViewport();
  const quiz = page.locator('.trail-practice');
  await expect(quiz).toHaveAttribute('data-scene', 'slope');
  await page.locator('.trail-practice-link:visible').press('Enter');
  await expect(quiz).toBeFocused();
  await quiz.locator('.trail-main').press('Enter');
  await expect(quiz.locator('[role=alert]')).toContainText('Choose');
  await expect(quiz.locator('[type=radio]').first()).toBeFocused();
  await page.keyboard.press('ArrowUp');
  await quiz.locator('.trail-main').press('Enter');
  await expect(quiz.locator('.trail-feedback[data-pass=true]')).toBeVisible();
  await quiz.locator('input[type=range]').press('End');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.trail-chooser[data-ready=true]')).toBeVisible();
  await expect(page).toHaveURL(/zh\/paths\/\?stop=2#mathematics/);
  await expect(quiz.locator('.trail-feedback')).toContainText('答对了');
  await expect(quiz.locator('input[type=range]')).toHaveValue('4');
  await quiz.getByRole('button', { name: '下一站' }).click();
  await expect(quiz).toHaveAttribute('data-scene', 'reward');
  await expect(page.locator('.trail-stop:visible h3 button').last()).toBeFocused();
  await page.goBack();
  await expect(quiz).toHaveAttribute('data-scene', 'slope');
  await fits(page);
  await page.locator('.trail-stop:visible h3 button').nth(1).press('Enter');
  await expect(page.locator('.trail-body:visible')).toHaveCount(0);
  await page.locator('.trail-stop:visible h3 button').nth(1).press('Enter');
  await expect(page.locator('.trail-body:visible')).toHaveCount(1);
});
test('path answers export, reject unknown stop without overwrite and restore', async ({ page }) => {
  await load(page, '/en/paths/');
  await page.locator('.trail-practice input').nth(1).check();
  await page.locator('.trail-main').click();
  const saved = await report(page);
  await page.locator('.trail-head a').click();
  const pathResults = page.getByRole('link', { name: /Path checks correct/ });
  await expect(pathResults).toContainText('1 / 12');
  await expect(pathResults).toHaveAttribute('href', '/en/paths/?stop=2#foundations');
  const event = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export progress' }).click();
  const file = await event;
  const bytes = await readFile(await file.path(), 'utf8');
  expect(JSON.parse(bytes)).toEqual(saved);
  const picker = page.locator('input[type=file]');
  await picker.setInputFiles({
    name: 'bad.json',
    mimeType: 'application/json',
    buffer: Buffer.from(JSON.stringify({ ...saved, pathChecks: { 'research-4': true } })),
  });
  await expect(page.locator('.status-line')).toContainText('Import failed');
  expect(await report(page)).toEqual(saved);
  await page.evaluate(() => localStorage.clear());
  await picker.setInputFiles(await file.path());
  await expect(page.locator('.status-line')).toContainText('imported');
  expect(await report(page)).toEqual(saved);
});
test('private storage failure leaves the explanation, counterfactual and reading usable', async ({
  page,
}) => {
  await page.addInitScript(() =>
    Object.defineProperty(window, 'localStorage', {
      get: () => {
        throw Error('blocked');
      },
    }),
  );
  await load(page, '/zh/paths/?stop=3#engineering', 320);
  const quiz = page.locator('.trail-practice');
  await quiz.locator('input').nth(2).check();
  await quiz.locator('.trail-main').click();
  await expect(quiz.locator('.trail-feedback')).toContainText('无法保存');
  await quiz.locator('input[type=range]').press('End');
  await expect(quiz.locator('input[type=range]')).toBeFocused();
  await expect(quiz.locator('input[type=range]')).toHaveValue('50');
  await expect(quiz.locator('.trail-change p')).toContainText('10%');
  await expect(quiz.locator('.trail-change annotation').last()).toContainText(
    String.raw`\frac{1000}{10\,000}=10\%`,
  );
  await fits(page);
  await expect(page.locator('.trail-article:visible')).toHaveCount(4);
});
test('all reading links work with scripts disabled or when printing', async ({
  browser,
  baseURL,
}) => {
  const context = await browser.newContext({ javaScriptEnabled: false, baseURL });
  const p = await context.newPage();
  await p.goto('/en/paths/#research');
  await expect(p.locator('.trail-article:visible')).toHaveCount(49);
  await expect(p.locator('.trail-goal a:visible')).toHaveCount(4);
  await context.close();
});
