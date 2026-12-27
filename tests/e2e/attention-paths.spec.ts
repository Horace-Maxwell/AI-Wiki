import { test, expect, type Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
const fixture = JSON.parse(readFileSync('src/data/block-fixture.json', 'utf8')) as {
  out: number[][];
};
async function load(page: Page, slug: string) {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/en/learn/' + slug + '/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  return page.locator('.lesson-board').first();
}
test('scaled dot product, editable value matrix and two reversible paths', async ({ page }) => {
  const board = await load(page, 'qkv');
  const result = board.locator('.attention-result');
  await expect(result).toContainText('[1.196, 2.413]');
  await board.locator('.motion-timeline button').last().click();
  await expect(board.locator('.attention-live')).toContainText('[1.196, 2.413]');
  await board.locator('.attention-room summary').click();
  const choices = board.locator('.attention-choices');
  await board.getByRole('button', { name: 'Try without scaling' }).click();
  await expect(choices).toContainText('0.881');
  await board.getByRole('button', { name: 'Restore scaling' }).click();
  await expect(choices).toContainText('0.804');
  await board.getByRole('button', { name: /V = X Wv/ }).click();
  await board.getByRole('slider').fill('0');
  await expect(choices).toContainText('0.804');
  await expect(result).toContainText('[1.196, 0]');
  await board.getByRole('button', { name: 'Reset', exact: true }).click();
  await board.getByRole('button', { name: '“the” asks' }).click();
  await expect(result).toContainText('[1.5, 1.5]');
});
test('a value edit changes the weighted sum but leaves all three shares unchanged', async ({
  page,
}) => {
  const board = await load(page, 'attention');
  const output = board.locator('.mix-summary output');
  const before = await board.locator('.mix-share').allTextContents();
  await expect(output).toHaveText('[0.755, 0.335]');
  await board.locator('table button').last().click();
  await expect(output).toHaveText('[0.665, 0.245]');
  expect(await board.locator('.mix-share').allTextContents()).toEqual(before);
  await board.getByRole('button', { name: 'Restore values' }).click();
  await expect(output).toHaveText('[0.755, 0.335]');
});
test('masking renders every edit of the next position irrelevant', async ({ page }) => {
  const board = await load(page, 'no-peeking');
  await board.getByRole('slider').press('End');
  await expect(board.locator('.mask-proof b').last()).toContainText('0.99');
  await board.getByRole('button', { name: 'Hide later words' }).click();
  await expect(board.locator('.mask-proof b')).toHaveText([
    '[0.731, 0.269, 0, 0]',
    '[0.731, 0.269, 0, 0]',
  ]);
  await board.getByRole('slider').press('Home');
  await expect(board.locator('.future-reading b')).toHaveText('0');
  await board.getByRole('button', { name: 'down', exact: true }).click();
  await expect(board.getByRole('slider')).toHaveCount(0);
});
test('a Python cell coordinate and all eight ReLU terms can be inspected on a phone', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 870 });
  const board = await load(page, 'transformer-block');
  await board.getByRole('button', { name: 'Match Python' }).click();
  await board.locator('.knob-steps button').last().click();
  await board.locator('.knob-table button').last().click();
  await expect(board.locator('.block-arithmetic b')).toContainText(fixture.out[2]![3]!.toFixed(4));
  await expect(board.locator('.cell-compare')).toContainText('out[2, 3]');
  await board.locator('.trace-working summary').click();
  await expect(board.locator('.trace-working tbody tr')).toHaveCount(8);
  await board.locator('.knob-steps button').nth(1).click();
  await expect(board.locator('.trace-working tbody tr')).toHaveCount(3);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBe(0);
});
test('learned coordinates point to the correct pair of tokens and recalculate the sum', async ({
  page,
}) => {
  const board = await load(page, 'embeddings');
  await expect(board.locator('.pair-tiles>div')).toHaveCount(96);
  const a = board.locator('.pair-math b');
  const before = await a.last().textContent();
  await board.locator('.nearby-words button').last().click();
  expect(await a.last().textContent()).not.toBe(before);
  await board.getByRole('button', { name: 'Largest product' }).click();
  await expect(board.locator('.pair-tiles [data-selected=true]')).toHaveCount(1);
  const previous = await a.first().innerText();
  await board.getByRole('button', { name: 'Smallest product' }).click();
  expect(await a.first().innerText()).not.toBe(previous);
});
test('manual and random draws can be undone and carry the exact IDs and settings into the model', async ({
  page,
}) => {
  await load(page, 'sampling');
  const lab = page.locator('.next-model');
  await expect(lab.locator('table tbody tr')).toHaveCount(5);
  await lab.getByRole('slider').last().fill('12');
  await lab.getByRole('slider').first().fill('0.6');
  await lab.getByRole('button', { name: 'Show all 12' }).click();
  await expect(lab.locator('table tbody tr')).toHaveCount(12);
  await lab.locator('table button').nth(6).click();
  await expect(lab.locator('.mini-piece-info').first()).toContainText('Rank 7');
  await lab.locator('summary').click();
  const ids = lab.locator('.mini-id-tape span');
  const four = await ids.allTextContents();
  await lab.getByRole('button', { name: 'Draw the next piece' }).click();
  await expect(ids).toHaveCount(5);
  await lab.getByRole('button', { name: 'Undo' }).click();
  expect(await ids.allTextContents()).toEqual(four);
  const token = await lab.locator('table button b').first().innerText();
  const link = lab.getByRole('link');
  expect(await link.getAttribute('href')).toContain('ids=' + four.join('.'));
  await link.click();
  await expect(page.locator('.tx-token')).toHaveCount(4);
  await expect(page.locator('.tx-next input')).toHaveCount(2);
  await expect(page.locator('.tx-next input').first()).toHaveValue('0.6');
  await expect(page.locator('.tx-next input').last()).toHaveValue('12');
  await expect(page.locator('.tx-next li b').first()).toHaveText(token.replace('␣', '·'));
});
