import { test, expect, type Page } from '@playwright/test';
import fruit from '../../src/data/projects/tabular.json' with { type: 'json' };
const cell = (p: Page, id: string) => p.locator('[data-project-cell="' + id + '"]');
const ready = async (p: Page, key: string, locale = 'en') => {
  await p.goto('/' + locale + '/projects/' + key + '/');
  await expect(p.locator('.pt-demo[data-ready=true]')).toBeVisible();
  await expect(p.locator('astro-island[ssr]:has(.pycell)')).toHaveCount(0);
};
const run = async (p: Page, id: string) => {
  const buttons = cell(p, id).locator('.pycell-bar button');
  await buttons.first().click();
  await expect(buttons.last()).toBeEnabled({ timeout: 25000 });
};
test('Filter projects across languages, dismiss a dead end, and return to unfinished work', async ({
  page,
}) => {
  await page.goto('/en/projects/');
  const field = page.locator('#project-search'),
    cards = page.locator('li[data-difficulty]:visible');
  await expect(cards).toHaveCount(12);
  await field.fill('垃圾');
  await expect(cards).toHaveCount(1);
  await expect(page.locator('#text-classification')).toBeVisible();
  await page.locator('[data-level="3"]').focus();
  await page.keyboard.press('Enter');
  await expect(page.locator('.shop-empty')).toBeVisible();
  await page.locator('.shop-empty button').click();
  await expect(field).toBeFocused();
  await expect(cards).toHaveCount(12);
  await page.locator('#project-open').check();
  await expect(page).toHaveURL(/open=1/);
  await page.locator('#tabular a').click();
  await page.locator('.project-completion input').check();
  await page.goto('/zh/projects/?open=1');
  await expect(page.locator('#tabular')).toBeHidden();
  await expect(cards).toHaveCount(11);
  await page.locator('#project-open').uncheck();
  await expect(page.locator('#tabular [data-project-done]')).toBeVisible();
});
test('Dependent code runs the current draft, reports the first differing line and invalidates stale results', async ({
  page,
}) => {
  await ready(page, 'tabular');
  const first = cell(page, 's1'),
    next = cell(page, 's2'),
    work = cell(page, 't1');
  await run(page, 's2');
  await expect(next.locator('[data-compare=match]')).toBeVisible();
  await first.locator('textarea').fill('mangoes =');
  await expect(next.locator('.pc-message')).toContainText('An earlier step changed.');
  await expect(next.locator('.pycell-out pre')).toHaveCount(0);
  await run(page, 's2');
  await expect(next.locator('.is-error')).toContainText('Step 1');
  await first.locator('.py-head button').last().click();
  await first.locator('textarea').fill(fruit.steps[0]!.code.en.join('\n') + '\nprint("new")');
  await run(page, 's1');
  await expect(first.locator('[data-compare=different]')).toContainText('new');
  await work.locator('textarea').fill(fruit.yours[0]!.answer.en.join('\n'));
  await work.locator('textarea').press('Control+Enter');
  await expect(work.locator('[data-compare=match]')).toBeVisible({ timeout: 15000 });
  await expect(page.locator('.project-completion input')).not.toBeChecked();
  await page.reload();
  await expect(work.locator('.pc-message')).toContainText('Restored');
  await expect(first.locator('textarea')).toHaveValue(/print\("new"\)/);
  await expect(first.locator('.pycell-out pre')).toHaveCount(0);
  await page.locator('[data-language-switch]').click();
  await expect(first.locator('textarea')).toHaveValue(fruit.steps[0]!.code.zh.join('\n'));
  await page.locator('[data-language-switch]').click();
  await expect(first.locator('textarea')).toHaveValue(/print\("new"\)/);
  await first.locator('.py-head button').last().click();
  await page.reload();
  await expect(first.locator('textarea')).toHaveValue(fruit.steps[0]!.code.en.join('\n'));
});
test('Walk through a function from an earlier editor, edit its definition and rerun', async ({
  page,
}) => {
  await ready(page, 'text-classification');
  const first = cell(page, 's1'),
    next = cell(page, 's2');
  await first.locator('textarea').fill('def add(x):\n    return x + 4');
  await next.locator('textarea').fill('n = add(5)\nprint(n)');
  const see = next.locator('.pycell-bar button').last();
  await see.click();
  await expect(next.locator('.step')).toBeVisible({ timeout: 20000 });
  await expect(next.locator('.step-code li')).toHaveCount(2);
  await first.locator('textarea').fill('def add(x):\n    return x + 5');
  await expect(next.locator('.step')).toHaveCount(0);
  await expect(next.locator('.pc-message')).toContainText('An earlier step changed');
  await run(page, 's2');
  await expect(next.locator('.pycell-out pre')).toHaveText('10');
  await see.click();
  await expect(next.locator('.step')).toBeVisible({ timeout: 12000 });
});
test('A project still runs with no session storage and a stopped loop can be replaced', async ({
  page,
}) => {
  await page.addInitScript(() =>
    Object.defineProperty(window, 'sessionStorage', {
      get() {
        throw new Error('Unavailable');
      },
    }),
  );
  await ready(page, 'tabular', 'zh');
  const one = cell(page, 's1'),
    runButton = one.locator('.pycell-bar button').first();
  await one.locator('textarea').fill('while True:\n    pass');
  await expect(one.locator('.pc-message')).toContainText('无法');
  await runButton.click();
  await expect(one.locator('textarea')).not.toBeEditable();
  await runButton.click();
  await one.locator('textarea').fill('print(7+3)');
  await run(page, 's1');
  await expect(one.locator('.pycell-out pre')).toHaveText('10');
});
test('Switch the type rule on a JSON Boolean, inspect a missing field and reset', async ({
  page,
}) => {
  await ready(page, 'model-service');
  const output = page.locator('.pt-formula');
  await expect(output).toContainText('0.97');
  await page.locator('.pt-samples button').first().click();
  await expect(output).toContainText('not ripe');
  await page.locator('.pt-options button').last().click();
  await expect(output).toHaveText('soft must be a number');
  await page.locator('.pt-entry textarea').fill('{"soft":4}');
  await expect(output).toHaveText('Missing smell');
  await page.locator('.pt-reset').click();
  await expect(output).toContainText('0.97');
});
test('A drawn digit and its flips survive the language switch on a narrow screen', async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await ready(page, 'image-classification');
  const squares = page.locator('.pt-pixel button');
  await expect(squares).toHaveCount(35);
  await page.locator('.pt-panel input[type=range]').press('Home');
  await squares.first().press('Space');
  const drawn = await squares.evaluateAll((nodes) =>
    nodes.map((x) => x.getAttribute('aria-pressed')),
  );
  await expect(page.locator('.pt-formula')).toContainText('1');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.pt-demo[data-ready=true]')).toBeVisible();
  await expect(page.locator('.pt-slider input')).toHaveValue('0');
  expect(
    await squares.evaluateAll((nodes) => nodes.map((x) => x.getAttribute('aria-pressed'))),
  ).toEqual(drawn);
  await expect(page.locator('.pt-formula')).toContainText('最少相差 1');
  await page.locator('.pt-reset').click();
  await expect(page.locator('.pt-formula')).toContainText('最少相差 6');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(375);
});
test('Follow the word votes in order and keep typed text out of the URL', async ({ page }) => {
  await ready(page, 'text-classification');
  const text = page.locator('.pt-entry input'),
    caption = page.locator('.pt-formula');
  await expect(caption).toContainText('free');
  await page.locator('.pt-tools [aria-label="Next frame"]').press('Enter');
  await expect(caption).toContainText('phone');
  await text.fill('pineAPPLE snow');
  await expect(caption).toContainText('pineAPPLE');
  await page.locator('.pt-play').click();
  await expect(caption).toContainText('snow');
  await page.locator('[data-language-switch]').click();
  await expect(text).toHaveValue('pineAPPLE snow');
  expect(page.url()).not.toContain('pineAPPLE');
  await page.locator('.pt-reset').click();
  await expect(text).not.toHaveValue('pineAPPLE snow');
  await text.fill('   ');
  await expect(page.locator('.pt-play')).toHaveCount(0);
  await expect(caption).toHaveText('没有词时，乘积从 1 开始。');
});
test('Compare reward and value, change the exponent, step across the grid and keep both activities in Chinese', async ({
  page,
}) => {
  await ready(page, 'reproduction');
  await page.locator('.pt-slider input').press('End');
  await page.locator('#replication').scrollIntoViewIfNeeded();
  await expect(page.locator('astro-island[ssr]:has(.dq-tour)')).toHaveCount(0);
  const scrub = page.locator('.dq-controls input'),
    exp = page.locator('.dq-head button').first();
  await expect(page.locator('.dq-explore p[aria-live]')).toContainText('1.072');
  await expect(page.locator('.dq-svg')).toHaveCount(2);
  for (let i = 0; i < 5; i++) await page.locator('.dq-step button').click();
  await expect(page.locator('.dq-step span')).toContainText('5/5');
  await exp.press('Enter');
  await expect(exp).toHaveAttribute('aria-pressed', 'true');
  await scrub.press('Home');
  await scrub.press('ArrowRight');
  await expect(scrub).toHaveValue('200');
  await page.locator('[data-language-switch]').click();
  await page.locator('#replication').scrollIntoViewIfNeeded();
  await expect(scrub).toHaveValue('200');
  await expect(exp).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.dq-step span')).toContainText('5/5');
  await expect(page.locator('.pt-slider input')).toHaveValue('10');
  await page.locator('.dq-controls button').last().click();
  await expect(scrub).toHaveValue('10000');
});

test('Service rounding changes the label before a type check can help', async ({ page }) => {
  await ready(page, 'model-service');
  await page.locator('.pt-samples button').last().click();
  const eq = page.locator('.pt-calc');
  await expect(eq).toContainText('raw model says unripe');
  await expect(page.locator('.pt-formula')).toHaveText('0.50 · ripe');
  await page.locator('.pt-options button').last().click();
  await expect(eq).toContainText('raw model says unripe');
  await page.locator('.pt-entry textarea').fill('{"soft":1}');
  await expect(eq).toHaveCount(0);
  await page.locator('.pt-reset').click();
  await expect(eq.locator('.worked-math')).toHaveCount(2);
});
test('Replay one face pixel and one distribution bar with keyboard, pointer and language switch', async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 943 });
  await ready(page, 'generative');
  const col = page.locator('.pt-slider input').last();
  const pixels = page.locator('.pt-face i[data-cursor=true]');
  await expect(pixels).toHaveCount(2);
  await expect(pixels.first()).toHaveAttribute('data-on', 'false');
  await expect(pixels.last()).toHaveAttribute('data-on', 'true');
  await col.press('Home');
  await expect(pixels.first()).toHaveAttribute('data-on', 'true');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.pt-demo[data-ready=true]')).toBeVisible();
  await expect(col).toHaveValue('1');
  await expect(page.locator('.pt-calc')).toContainText('第 7 行第 1 列');
  await ready(page, 'reproduction');
  const bar = page.locator('.pt-bar-control input');
  await page.locator('.pt-tail>div').nth(12).click();
  await expect(bar).toHaveValue('12');
  await expect(page.locator('.pt-bar-control small')).toContainText('Outside');
  await bar.press('ArrowRight');
  await expect(page.locator('.pt-bar-control small')).toContainText('Included');
  await bar.press('Home');
  await expect(page.locator('.pt-bar-control small')).toContainText('impossible');
  await expect(page.locator('.pt-calc')).toContainText('Chance A gets 0');
});
