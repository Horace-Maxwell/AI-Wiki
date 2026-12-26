import { test, expect, type Page } from '@playwright/test';
async function visit(page: Page, id: string, locale = 'en') {
  await page.goto(`/${locale}/learn/${id}/`);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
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
  await expect(s.locator('.call-single')).toContainText('|120 − 91| = 29');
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
