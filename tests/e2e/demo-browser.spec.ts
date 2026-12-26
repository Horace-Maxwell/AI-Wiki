import { test, expect, type Page } from '@playwright/test';
import { demos } from '../../src/data/demos';

async function openDemos(page: Page, route = '/en/explainers/') {
  await page.goto(route);
  await expect(
    page.locator('astro-island[client="load"][ssr],astro-error-overlay,vite-error-overlay'),
  ).toHaveCount(0);
}
test('the live GPT preview hands off exactly the selected update, preserving the other run', async ({
  page,
}) => {
  await openDemos(page, '/en/explainers/train-gpt/?step=train');
  const key = 'ai-wiki:tiny-gpt:1';
  await page.locator('[data-train] + button').click();
  const before = await page.locator('[data-train-loss]').innerText();
  await expect
    .poll(() =>
      page.evaluate((k) => JSON.parse(sessionStorage.getItem(k) || '{}').schedule?.length, key),
    )
    .toBe(1);
  const saved = await page.evaluate((k) => sessionStorage.getItem(k), key);
  await openDemos(page);
  await expect(page.locator('.demo-legend')).toContainText('1.126');
  await page.locator('.demo-next').click();
  const current = await page.locator('.demo-legend span').innerText();
  await page.locator('.demo-action').click();
  await expect(page.locator('[data-cats]')).toBeVisible();
  await expect(page.locator('[data-inspected-step]')).toHaveAttribute('data-inspected-step', '6');
  await expect(page.locator('[data-train-loss]')).toHaveText(current.trim());
  await page.locator('[data-train] + button').click();
  await expect(page.locator('[data-inspected-step]')).toHaveAttribute('data-inspected-step', '7');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('[data-inspected-step]')).toHaveAttribute('data-inspected-step', '7');
  expect(await page.evaluate((k) => sessionStorage.getItem(k), key)).toEqual(saved);
  await page.locator('[data-cats] a').click();
  await expect(page.locator('[data-train-loss]')).toHaveText(before);
});
test('search, scrub and share with keyboard, returning to the same calculation', async ({
  page,
}) => {
  await openDemos(page);
  await expect(page.locator('.demo-list a')).toHaveCount(14);
  await expect(page.locator('.demo-tiles a')).toHaveCount(24);
  const box = page.locator('.demo-find input');
  await box.fill('no-matches');
  await expect(page.locator('.demo-no')).toBeVisible();
  await box.press('Escape');
  await expect(box).toHaveValue('');
  await box.fill('GQA');
  await box.press('ArrowDown');
  await page.keyboard.press('Enter');
  const stage = page.locator('.demo-stage');
  await expect(stage).toContainText('32 MiB');
  await page.locator('.demo-controls input').press('ArrowRight');
  await expect(stage).toContainText('16 MiB');
  await page.locator('.demo-play').click();
  await expect(stage).toContainText('8 MiB', { timeout: 7000 });
  await page.locator('.demo-play').click();
  await expect(page.locator('.demo-play')).toHaveAccessibleName('Play');
  await page.locator('[data-language-switch]').click();
  await expect(stage).toContainText('8 MiB');
  await expect(page.locator('.demo-panel')).toHaveAttribute('data-demo', 'kv-cache');
  await page.locator('.demo-reset').click();
  await expect(stage).toContainText('32 MiB');
  await page.locator('[data-select=chance]').click();
  await page.goBack();
  await expect(page.locator('.demo-panel')).toHaveAttribute('data-demo', 'kv-cache');
});
test('run the actual Python snapshot, keep code edits when switching topics', async ({ page }) => {
  test.slow();
  await openDemos(page);
  await page.locator('.demo-links button').click();
  const cell = page.locator('#demo-code .pycell:visible');
  await cell.getByRole('button', { name: 'Run', exact: true }).click();
  await expect(cell.locator('.pycell-out')).toContainText('1.126381', { timeout: 50000 });
  await expect(cell.locator('.pycell-out')).toContainText('sleeps  38.5404%');
  await cell.locator('textarea').fill('print(37)');
  await page.locator('[data-select=convolution]').click();
  await page.locator('.demo-links button').click();
  await cell.getByRole('button', { name: 'Run', exact: true }).click();
  await expect(cell.locator('.pycell-out')).toContainText('Output 0', { timeout: 35000 });
  await page.locator('[data-select=train-gpt]').click();
  await page.locator('.demo-links button').click();
  await expect(cell.locator('textarea')).toHaveValue('print(37)');
  await page.locator('.demo-next').click();
  await expect(cell.locator('textarea')).toHaveValue('print(37)');
  await page.locator('#demo-code .demo-code-note:visible button').click();
  await expect(cell.locator('textarea')).toHaveValue(/rates = \[0.03,0.03,0.03,0.03,0.03,0.03\]/);
});
for (const lang of ['en', 'zh'])
  test('all 14 demos in ' + lang + ' at both ends on 320px', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text().slice(0, 140));
    });
    await page.emulateMedia({
      reducedMotion: 'reduce',
      colorScheme: lang === 'zh' ? 'dark' : 'light',
    });
    await page.setViewportSize({ width: 320, height: 935 });
    await openDemos(page, '/' + lang + '/explainers/');
    for (const demo of demos) {
      await page.locator('.demo-menu').click();
      await page.locator('[data-select="' + demo.id + '"]').click();
      await expect(page.locator('#demo-title')).toHaveText(demo.title[lang as 'en' | 'zh']);
      for (const k of ['Home', 'End']) {
        await page.locator('.demo-controls input').press(k);
        const overflow = await page.evaluate(() =>
          [
            document.documentElement,
            ...document.querySelectorAll(
              '.demo-stage,.demo-frames,.demo-duo,.demo-controls,.demo-game,.demo-bars>div,.demo-home button',
            ),
          ]
            .filter((e) => e.clientWidth && e.scrollWidth > e.clientWidth + 2)
            .map((e) => [e.className, e.clientWidth, e.scrollWidth]),
        );
        expect(overflow, demo.id + ' ' + k).toEqual([]);
      }
    }
    expect(errors).toEqual([]);
  });

test('The derivation follows the preview frame and the displayed code follows the same step', async ({
  page,
}) => {
  await openDemos(page, '/en/explainers/?demo=backpropagation&frame=4');
  const panel = page.locator('.demo-panel[data-ready=true][data-demo="backpropagation"]');
  await expect(panel).toBeVisible();
  await panel.locator('.demo-understand summary').click();
  const output = panel.locator('.demo-equations annotation').last();
  await expect(output).toContainText('=-3');
  await panel.locator('.demo-controls input').press('End');
  await expect(output).toContainText('0.0025');
  await expect(panel.locator('.demo-formula annotation')).toHaveText((await output.textContent())!);
  await panel.locator('.worked-head button').last().press('Enter');
  await expect(panel.locator('.worked-source code')).toContainText('0.0025');
  await panel.locator('.demo-controls input').press('Home');
  await expect(panel.locator('.worked-source code')).toHaveCount(0);
  await expect(output).toContainText('=1');
});
