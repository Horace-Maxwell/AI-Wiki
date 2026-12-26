import { test, expect, type Page } from '@playwright/test';
import { labs } from '../../src/data/labs';
import { experiments } from '../../src/data/experiment-guides';

function observe(page: Page) {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(String(e).slice(-240)));
  page.on('console', (m) => {
    if (m.type() === 'error' || /hydrat|duplicate key/.test(m.text()))
      errors.push(m.text().slice(-220));
  });
  return errors;
}
async function ready(page: Page) {
  await expect(page.locator('.xl-lab[data-ready=true]')).toBeVisible();
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
}
for (let start = 0; start < 24; start += 4) {
  test(
    'Small experiments ' +
      (start + 1) +
      ' through ' +
      (start + 4) +
      ' support four phases, presets, reset and prediction in both languages',
    async ({ page }) => {
      test.setTimeout(120000);
      const errors = observe(page);
      for (const locale of ['en', 'zh'] as const) {
        await page.setViewportSize({ width: locale === 'en' ? 1280 : 375, height: 900 });
        for (const lab of labs.slice(start, start + 4)) {
          await page.goto('/' + locale + '/labs/' + lab.id + '/');
          await ready(page);
          const d = experiments[lab.id]!;
          const initial = await page.locator('.xl-metrics').innerText();
          const phases = page.locator('.lab-phases button');
          await expect(phases).toHaveCount(4);
          for (let i = 0; i < 4; i++) {
            await phases.nth(i).click();
            await expect(page.locator('.xl-board')).toHaveAttribute('data-stage', String(i));
            await expect(page.locator('.xl-hint p')).not.toBeEmpty();
          }
          await page.locator('.xl-pin button').first().click();
          await page.locator('.xl-presets button').nth(1).click();
          await expect(page.locator('.xl-settings input').first()).toHaveValue(
            String(d.trials[1][0]),
          );
          await expect(page.locator('.xl-settings input').last()).toHaveValue(
            String(d.trials[1][1]),
          );
          await expect(page.locator('.lab-stat small').first()).toBeVisible();
          await page.locator('.xl-check button').nth(d.answer).click();
          await expect(page.locator('.xl-check [role=status]')).toContainText(
            d.words[locale].explanation,
          );
          await page.locator('.xl-presets button').last().click();
          await expect(page.locator('.xl-metrics')).toHaveText(initial.replaceAll('\n', ''));
          await expect(page.locator('.xl-check [role=status]')).toHaveCount(0);
          await expect(page.locator('.xl-math .katex')).toHaveCount(1);
          expect(
            await page.evaluate(() => document.documentElement.scrollWidth - innerWidth),
            lab.id,
          ).toBe(0);
          await expect(page.locator('.xl-reading ol li').count()).resolves.toBeGreaterThanOrEqual(
            2,
          );
        }
      }
      expect(errors).toEqual([]);
    },
  );
}
test('Small experiments carry a selected attention cell through zoom, link and language change', async ({
  page,
  context,
}) => {
  await context.grantPermissions(['clipboard-write', 'clipboard-read']);
  await page.goto('/en/labs/attention/?b=1&pick=0');
  await ready(page);
  const cells = page.locator('.xl-matrix td button');
  await expect(cells.nth(3)).toHaveAttribute('aria-pressed', 'true');
  await page.locator('[data-zoom]').click();
  await cells.nth(7).click();
  await expect(page.locator('.xl-settings input').last()).toHaveValue('2');
  await page.locator('.lab-phases button').last().press('Home');
  await page.keyboard.press('Escape');
  await expect(page.locator('.full-zoom')).toHaveCount(0);
  await page.getByRole('button', { name: 'Copy link', exact: true }).click();
  const link = await page.evaluate(() => navigator.clipboard.readText());
  expect(new URL(link).search).toBe('?a=1&b=2&stage=0&pick=1');
  await page.locator('[data-language-switch]').click();
  await ready(page);
  await expect(cells.nth(7)).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.xl-board')).toHaveAttribute('data-stage', '0');
  await page.goto(link);
  await ready(page);
  await expect(cells.nth(7)).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.xl-hint b')).toContainText('sat · cat = 1');
});
test('Small experiments run and keep editable Python separate from the picture', async ({
  page,
}) => {
  test.setTimeout(90000);
  const errors = observe(page);
  await page.goto('/en/labs/attention/?a=1&b=1');
  await ready(page);
  const show = page.getByRole('button', { name: 'Try in Python' });
  await show.click();
  const editor = page.locator('.xl-code textarea');
  await expect(editor).toHaveValue(/temperature, query = 1, 1/);
  await page.locator('.xl-code .pycell-bar .is-main').click();
  await expect(page.locator('.xl-code .pycell-out')).toContainText('0.598887', { timeout: 55000 });
  await editor.fill('print(7)');
  await page.locator('.xl-settings input').first().fill('0.1');
  await page.getByRole('button', { name: 'Hide editor' }).click();
  await show.click();
  await expect(editor).toHaveValue('print(7)');
  await page.getByRole('button', { name: 'Replace code with current settings' }).click();
  await expect(editor).toHaveValue(/temperature, query = 0.1, 1/);
  expect(errors).toEqual([]);
});
test('Small experiments reveal the matching Q entry and receptive field', async ({ page }) => {
  await page.goto('/en/labs/qlearning/');
  await ready(page);
  await page.locator('.xl-matrix td button').last().click();
  await expect(page.locator('.xl-board .xl-bar')).toContainText('State 15');
  await page.goto('/zh/labs/convolution/');
  await ready(page);
  await page.locator('.xl-matrix td button').first().click();
  await expect(page.locator('.xl-figure')).toContainText('Y[1, 1] ≈ 0');
  await page.locator('.lab-play').click();
  await expect(page.locator('.xl-board')).toHaveAttribute('data-playing', 'true');
  await page.locator('.xl-settings input').first().fill('2');
  await expect(page.locator('.xl-board')).toHaveAttribute('data-playing', 'false');
});
test('Small experiments separate parameter animation from four-phase playback', async ({
  page,
}) => {
  await page.goto('/en/labs/gradient-descent/?a=0.5&b=3&pick=0');
  await ready(page);
  const value = page.locator('.xl-pick input');
  await page.locator('.xl-auto').click();
  await expect(value).not.toHaveValue('0');
  await page.locator('.lab-play').click();
  await expect(page.locator('.xl-board')).toHaveAttribute('data-cycling', 'false');
  await expect(page.locator('.xl-board')).toHaveAttribute('data-playing', 'true');
  await page.getByRole('button', { name: 'Next value' }).click();
  await expect(page.locator('.xl-board')).toHaveAttribute('data-playing', 'false');
  await page.locator('.xl-auto').click();
  await page.locator('.xl-presets button').last().click();
  await expect(value).toHaveValue('1');
  await expect(page.locator('.xl-board')).toHaveAttribute('data-cycling', 'false');
});

test('The equation slider follows the selected key and keeps it through translation', async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 920 });
  await page.goto('/en/labs/attention/?b=1.0000000001&pick=0');
  await ready(page);
  const math = page.locator('.xl-substitution');
  const key = page.locator('.xl-explore input');
  await expect(math).toContainText('Query cat · key The');
  await key.press('End');
  await expect(math).toContainText('Query cat · key sat');
  await expect(page.locator('.xl-matrix td button').nth(5)).toHaveAttribute('aria-pressed', 'true');
  const answer = await math.locator('annotation').allTextContents();
  await math.locator('.worked-head button').first().click();
  await expect(math.locator('.worked-source code')).toContainText(answer[1]!);
  await page.locator('[data-language-switch]').click();
  await ready(page);
  await expect(key).toHaveValue('2');
  expect(await math.locator('annotation').allTextContents()).toEqual(answer);
  await page.locator('.xl-matrix td button').nth(3).click();
  await expect(key).toHaveValue('0');
  await expect(math).toContainText('查询 cat · 键 The');
  await expect(page.locator('.xl-note .katex').first()).toBeVisible();
});
test('The empty retrieval view uses the defined precision instead of dividing by zero', async ({
  page,
}) => {
  await page.goto('/en/labs/retrieval/?a=1&b=1');
  await ready(page);
  const output = page.locator('.xl-substitution');
  await expect(output).toContainText('Empty set');
  await page.locator('.xl-settings input').first().press('Home');
  await expect(output).toContainText('Five relevant items');
  await expect(output.locator('annotation').last()).toContainText('0.33333');
});
