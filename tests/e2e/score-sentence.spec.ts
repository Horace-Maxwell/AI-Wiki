import { test, expect, type Page } from '@playwright/test';
async function open(page: Page, slug = 'train-tiny-gpt', extra = '') {
  await page.goto('/en/learn/' + slug + '/' + extra);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  await page.evaluate(() => document.fonts.ready);
  return page.locator('.lesson-board').first();
}
test('Replays the stored curve, then scores the observed text using the exported model', async ({
  page,
}) => {
  const board = await open(page);
  const stats = board.locator('.training-stats b');
  const slider = board.getByRole('slider');
  await expect(stats).toHaveText(['1', '7.622', '—']);
  await slider.press('ArrowRight');
  await expect(stats).toHaveText(['1001', '4.392', '−3.230']);
  await slider.press('End');
  await expect(stats).toHaveText(['14000', '3.841', '−0.002']);
  await board.locator('.report-notes summary').click();
  await expect(board.locator('.report-notes')).toContainText('36,591');
  await board.getByRole('button', { name: 'Score a sentence' }).click();
  const tokens = board.locator('.surprise-tape button');
  await expect(tokens).toHaveCount(6);
  await expect(board.locator('.sentence-summary b')).toHaveText([
    '2 / 6',
    '4.241',
    '1.44%',
    '69.46',
  ]);
  await expect(board.locator('.score-ranks b')).toHaveText(['26.36%', '26.36%']);
  await expect(board.locator('.prediction-detail annotation').last()).toContainText('-0.7364');
  await board.getByRole('button', { name: 'Largest loss' }).press('Enter');
  await expect(tokens.first()).toHaveAttribute('aria-pressed', 'true');
  await expect(board.locator('.score-context mark')).toHaveText('␣neural');
  await board.getByRole('button', { name: 'Smallest loss' }).click();
  await expect(board.locator('.score-ranks b')).toHaveText(['70.81%', '70.81%']);
  await expect(board.locator('.score-context-link a')).toHaveAttribute(
    'href',
    /ids=27\.1739\.1127\.553&layer=3/,
  );
  await board.getByRole('button', { name: 'Training record' }).click();
  await expect(stats.first()).toHaveText('14000');
  await board.getByRole('button', { name: 'Score a sentence' }).click();
  await expect(tokens.nth(3)).toHaveAttribute('aria-pressed', 'true');
});
test('A learner can inspect their own sentence, switch languages and edit locally', async ({
  page,
}) => {
  const board = await open(page, undefined, '?view=score');
  const box = board.getByRole('textbox');
  await expect(board.locator('.sentence-summary')).toBeVisible();
  await box.fill('the gradient of the loss');
  await expect(board.locator('.score-pending')).toBeVisible();
  await box.press('Enter');
  await board.locator('.surprise-tape button').last().click();
  await expect(board.locator('.score-context mark')).toHaveText('␣loss');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/zh\/learn\/train-tiny-gpt/);
  await expect(box).toHaveValue('the gradient of the loss');
  await expect(board.locator('.score-context mark')).toHaveText('␣loss');
  await expect(board.locator('.score-ranks')).toContainText('模型首选');
  expect(page.url()).not.toContain('gradient');
  expect(page.url()).not.toContain('resume');
  await box.fill('a');
  await box.press('Enter');
  await expect(board.getByRole('alert')).toContainText('至少');
  await box.fill('a 不支持');
  await box.press('Enter');
  await expect(board.getByRole('alert')).toContainText('词表');
  await box.fill('a '.repeat(50));
  await box.press('Enter');
  await expect(board.getByRole('alert')).toContainText('50');
  await box.fill('a '.repeat(49));
  await box.press('Enter');
  await expect(board.locator('.surprise-tape button')).toHaveCount(48);
  await expect(board.getByRole('alert')).toHaveCount(0);
});
test('No model file still leaves the record and the authored math readable', async ({ page }) => {
  await page.route('**/models/mini/weights.bin', (route) => route.abort());
  const board = await open(page, undefined, '?view=score');
  await expect(board.getByRole('alert')).toContainText('Model unavailable');
  await board.getByRole('button', { name: 'Training record' }).click();
  await expect(board.getByRole('slider')).toBeVisible();
  await expect(page.locator('.equation-paper')).toHaveCount(4);
});
test('The square root is actually painted in a live fraction on a phone', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 860 });
  const board = await open(page, 'qkv');
  await board.locator('.motion-timeline button').nth(4).click();
  const radicals = board.locator('.live-tex .sqrt svg');
  await expect(radicals).toHaveCount(4);
  expect(
    await radicals.evaluateAll((nodes) =>
      nodes.every(
        (n) => n.getBoundingClientRect().height > 6 && n.getBoundingClientRect().width > 7,
      ),
    ),
  ).toBe(true);
  await board.locator('.attention-room summary').click();
  await board.getByRole('button', { name: 'Try without scaling' }).click();
  await expect(radicals).toHaveCount(0);
  await board.getByRole('button', { name: 'Restore scaling' }).click();
  await expect(radicals).toHaveCount(2);
});
test('The sentence panel contains the math and results at phone and tablet widths', async ({
  page,
}) => {
  const board = await open(page, undefined, '?view=score');
  await expect(board.locator('.sentence-summary')).toBeVisible();
  for (const width of [320, 390, 740, 945, 1440]) {
    await page.setViewportSize({ width, height: 910 });
    for (const name of ['Neural network', 'Next token', 'Loss gradient']) {
      await board.getByRole('button', { name, exact: true }).click();
      await board.getByRole('button', { name: 'Largest loss' }).click();
      const overflow = await board.locator('.sentence-score').evaluate((root) => {
        return [
          root,
          ...root.querySelectorAll(
            '.prediction-detail, .score-ranks, .surprise-tape, button,.sentence-summary, .live-tex, .score-context, .score-context-link',
          ),
        ]
          .filter((el) => el.clientWidth && el.scrollWidth > el.clientWidth + 2)
          .map((el) => [el.className || el.nodeName, el.scrollWidth - el.clientWidth]);
      });
      expect(overflow, String(width) + ' ' + name).toEqual([]);
    }
  }
});
test('Reward probability uses a difference while claims use the independent total', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 910 });
  const board = await open(page, 'chat-assistant');
  await board.getByRole('button', { name: 'Tea stand' }).click();
  await board.locator('.reward-pair summary').click();
  const lines = board.locator('.reward-pair annotation');
  await expect(lines.nth(1)).toContainText('0.7311');
  await board.getByRole('button', { name: 'Add 10 to both' }).click();
  await expect(lines.nth(0)).toContainText('12-11=1');
  await expect(lines.nth(1)).toContainText('0.7311');
  await board.getByRole('button', { name: 'Swap scores' }).click();
  await expect(lines.nth(2)).toContainText('1.3133');
  await board.locator('.reward-choices input').first().press('Home');
  await board.locator('.reward-choices input').last().press('End');
  await expect(lines.nth(1)).toContainText('10^{-8}');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await open(page, 'limits');
  const tone = page.locator('.lesson-board').last();
  await tone.getByRole('button', { name: 'Add it up yourself' }).click();
  const math = tone.locator('.check-reveal annotation');
  await expect(math.nth(0)).toHaveText('32+43+62+74+91=302');
  await expect(math.last()).toContainText('=2.0');
  await tone.getByRole('button', { name: 'Use the measured total' }).click();
  await expect(math.last()).toContainText('=0.0');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
