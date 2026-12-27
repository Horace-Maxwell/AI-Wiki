import { test, expect, type Page } from '@playwright/test';
async function visit(page: Page, id: string, locale = 'en') {
  await page.goto(`/${locale}/learn/${id}/`);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  return page.locator('.lesson-board').first();
}
test('compare totals, erase history and inspect a different day', async ({ page }) => {
  const scene = await visit(page, 'loops');
  await scene.getByRole('button', { name: 'Day 5', exact: true }).click();
  await expect(scene.locator('.loop-total span')).toHaveText(['2', '2', '2', '1', '1']);
  await expect(scene.locator('.loop-caption')).toContainText('8 ÷ 5 = 1.6');
  await scene.getByRole('button', { name: 'total = 0 inside the loop' }).click();
  await scene.getByRole('button', { name: 'Play steps' }).click();
  await scene.locator('.drink-shelf button').nth(2).click();
  await expect(scene.getByRole('button', { name: 'Play steps' })).toBeVisible();
  await expect(scene.locator('.loop-total span')).toHaveText(['2']);
  await expect(scene.locator('.loop-reckon s')).toHaveText('2');
  await expect(scene.locator('.day-code li').nth(1)).toHaveText('total = 0');
  await scene.getByRole('button', { name: 'Start over' }).click();
  await expect(scene.locator('.loop-total span')).toHaveCount(0);
});
test('list limits, equality, function calls and array indexing use the same data', async ({
  page,
}) => {
  let s = await visit(page, 'lists');
  await s.getByRole('button', { name: 'sold[-1]' }).click();
  await s.getByRole('slider').press('Home');
  for (let i = 0; i < 4; i++) await s.getByRole('button', { name: 'sold.append(0)' }).click();
  await expect(s.getByRole('button', { name: 'sold.append(0)' })).toBeDisabled();
  await expect(s.locator('.knob-score').first()).toContainText('now position 8');
  await s.getByRole('button', { name: 'Start over' }).click();
  await expect(s.getByRole('slider')).toHaveValue('84');
  s = await visit(page, 'decisions');
  await s.getByText('Try exactly 25°').click();
  await expect(s.locator('.gate-option[data-selected=true]')).toContainText('Regular ice');
  await s.getByRole('button', { name: '== equal to' }).click();
  await expect(s.locator('.gate-option[data-selected=true]')).toContainText('Put out extra ice');
  s = await visit(page, 'functions');
  await s.getByRole('button', { name: 'average_miss(4)' }).click();
  await s.locator('.drink-shelf button').last().click();
  await expect(s.locator('.call-single annotation')).toHaveText(String.raw`\lvert 120-91\rvert=29`);
  await expect(s.locator('.call-path')).toContainText('return 19.6');
  await expect(s.locator('[data-best=true]')).toContainText('1.6');
  s = await visit(page, 'numpy');
  await s.getByRole('button', { name: 'Next column' }).click();
  await expect(s.locator('.array-thread b')).toHaveText(['15', '45', '43', '2', '2']);
  await s.getByRole('button', { name: 'Plain list' }).click();
  await expect(s.locator('.knob-run span')).toHaveCount(15);
});
test('a word can be traced through a dictionary by hand, edited or replayed', async ({ page }) => {
  const s = await visit(page, 'counting-words');
  await s.getByRole('button', { name: 'Count what follows “the”' }).click();
  await s.getByRole('button', { name: 'Through word 8, “cat”' }).click();
  await expect(s.locator('.tally-explain')).toContainText('1 + 1 = 2');
  await s.getByRole('textbox').fill('鱼 水 鱼 河 鱼 水');
  await s.getByRole('button', { name: 'Count them all' }).click();
  await expect(s.locator('.knob-dict tbody tr')).toHaveCount(2);
  await expect(s.locator('.knob-dict tbody tr').first()).toContainText('"水" 2');
  await s.getByRole('textbox').fill(' ');
  await expect(s.getByRole('button', { name: 'Play steps' })).toBeDisabled();
});
test('a syntactically valid repair can still print 34 when you expected 7', async ({ page }) => {
  test.slow();
  const s = await visit(page, 'errors');
  await s.locator('[data-board-zoom]').click();
  await s.getByRole('button', { name: 'TypeError' }).click();
  for (let i = 1; i <= 3; i++)
    await s.getByRole('button', { name: new RegExp('^' + i + '\\.') }).click();
  await s.getByRole('button', { name: 'print(knob + "4")' }).click();
  const cell = s.locator('.repair-test .pycell');
  await cell.getByRole('button', { name: 'Run', exact: true }).click();
  await expect(cell.locator('.pycell-out')).toHaveText('34', { timeout: 60000 });
  await s.getByRole('button', { name: 'knob = 3' }).click();
  await cell.getByRole('button', { name: 'Run', exact: true }).click();
  await expect(cell.locator('.pycell-out')).toHaveText('7');
  await cell.getByRole('button', { name: 'Watch line by line' }).click();
  await cell.getByRole('button', { name: 'Enlarge debugger' }).click();
  await page.keyboard.press('Escape');
  await expect(s.locator('dialog.step-dialog')).not.toBeVisible();
  await expect(s.locator('[data-board-zoom]')).toHaveAttribute('aria-expanded', 'true');
  await page.keyboard.press('Escape');
  await expect(s.locator('[data-board-zoom]')).toHaveAttribute('aria-expanded', 'false');
});

test('the new axis compares every pair, and changing language keeps the axes aligned', async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 875 });
  await page.goto('/en/learn/numpy/?view=broadcast#arrays');
  const square = page.locator('#arrays');
  const table = square.locator('.array-pair-lens table');
  await expect(table.locator('[data-match=true]')).toHaveCount(5);
  await expect(table.getByRole('button')).toHaveCount(25);
  await expect(square.locator('.array-means annotation')).toHaveText([
    String.raw`\dfrac{606}{25}=24.24`,
    String.raw`\dfrac{8}{5}=1.6`,
  ]);
  const selected = table.locator('[aria-pressed=true]');
  await expect(selected).toHaveText('−13');
  await expect(selected).toBeEnabled();
  await selected.press('ArrowLeft');
  await expect(selected).toBeFocused();
  await expect(selected).toHaveText('−2');
  await selected.press('Control+End');
  await expect(selected).toHaveText('−1');
  await selected.press('ArrowUp');
  await expect(selected).toHaveText('−16');
  await square.getByRole('button', { name: 'Match the dates' }).click();
  await expect(selected).toHaveText('1');
  await square.getByRole('slider').press('Home');
  const all = [40.4, 26.64, 24.24, 33.04, 47.04],
    matched = [40.4, 20.4, 1.6, 19.6, 39.6];
  for (let k = 1; k <= 5; k++) {
    if (k > 1) await square.getByRole('slider').press('ArrowRight');
    await expect(table.getByRole('button')).toHaveText(
      [10, 15, 20, 25, 30].flatMap((t) =>
        [32, 43, 62, 74, 91].map((v) => String(t * k - v).replace('-', '−')),
      ),
    );
    const expected = [all[k - 1]!, matched[k - 1]!];
    await expect(square.locator('.array-means annotation')).toHaveText(
      expected.map(
        (v, i) => String.raw`\dfrac{${Math.round(v * (i ? 5 : 25))}}{${i ? 5 : 25}}=${v}`,
      ),
    );
  }
  await page.locator('[data-language-switch]').click();
  await expect(square.getByRole('slider')).toHaveValue('5');
  await expect(selected).toHaveText('51');
  await expect(selected).toHaveAccessibleName(/第 4 天预测 125/);
  await expect(page).toHaveURL(/\/zh\/learn\/numpy\/\?view=broadcast#arrays/);
  await square.getByRole('button', { name: 'NumPy 数组' }).click();
  await expect(square.locator('.array-mean annotation')).toContainText(
    String.raw`\dfrac{198}{5}=39.6`,
  );
});
test('strict and inclusive tests at the threshold, with signed differences in the second board', async ({
  page,
}) => {
  const scene = await visit(page, 'decisions');
  await scene.getByText('Try exactly 25°').click();
  await expect(scene.locator('.gate-test b')).toHaveText('False');
  await scene.getByRole('button', { name: '>= at least' }).press('Enter');
  await expect(scene.locator('.gate-test b')).toHaveText('True');
  await expect(scene.locator('.gate-test annotation')).toHaveText(String.raw`25 \ge 25`);
  const gap = page.locator('.day-branch').last();
  await gap.getByRole('slider').last().press('End');
  await expect(gap.locator('annotation')).toHaveText([
    '30-100=-70',
    String.raw`\lvert -70\rvert=70`,
  ]);
  await page.locator('[data-language-switch]').click();
  await expect(scene.locator('.gate-test b')).toHaveText('True');
  await expect(scene.locator('.threshold-end')).toHaveAttribute('data-includes', 'true');
  await expect(gap.locator('annotation')).toHaveText([
    '30-100=-70',
    String.raw`\lvert -70\rvert=70`,
  ]);
});
test('conditional counts use the actual denominator and learner text stays out of TeX', async ({
  page,
}) => {
  const scene = await visit(page, 'counting-words');
  await scene.getByRole('button', { name: 'Count them all' }).click();
  await expect(scene.locator('tr').filter({ hasText: '"cat"' }).locator('annotation')).toHaveText(
    String.raw`\dfrac{2}{9}`,
  );
  await scene.getByRole('button', { name: 'Count what follows “the”' }).click();
  await scene.getByRole('button', { name: 'Count them all' }).click();
  await expect(scene.locator('.knob-dict annotation')).toHaveText([
    String.raw`\dfrac{2}{3}`,
    String.raw`\dfrac{1}{3}`,
  ]);
  await scene.getByRole('textbox').fill(String.raw`the \alpha the cat the`);
  await scene.getByRole('button', { name: 'Count them all' }).click();
  await page.locator('[data-language-switch]').click();
  await expect(scene.getByRole('textbox')).toHaveValue(String.raw`the \alpha the cat the`);
  await expect(scene.locator('.knob-dict annotation')).toHaveText([
    String.raw`\dfrac{1}{2}`,
    String.raw`\dfrac{1}{2}`,
  ]);
  expect(page.url()).not.toContain('alpha');
});
test('the printed floating-point value stays separate from its rounded calculation', async ({
  page,
}) => {
  const scene = await visit(page, 'first-code');
  await scene.getByRole('button', { name: 'Divide /' }).click();
  await expect(scene.locator('annotation')).toHaveText(String.raw`\dfrac{3}{28} \approx 0.1071`);
  await expect(scene.locator('.is-screen b')).toHaveText(String(3 / 28));
  await scene.getByRole('slider').last().press('Home');
  await expect(scene.locator('annotation')).toHaveText(String.raw`\dfrac{3}{1} = 3`);
  await expect(scene.locator('.is-screen b')).toHaveText('3.0');
  await scene.getByRole('button', { name: 'With quotation marks' }).click();
  await expect(scene.locator('annotation')).toHaveCount(0);
});
