import { test, expect, type Page } from '@playwright/test';
async function lesson(page: Page, slug: string, lang = 'en') {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/' + lang + '/learn/' + slug + '/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  return page.locator('.lesson-board');
}
test('a chat template separates input, sample completion and a custom unanswered message', async ({
  page,
}) => {
  const reader = (await lesson(page, 'chat-assistant')).first();
  await reader.getByRole('button', { name: 'Tea stand' }).click();
  await reader.getByRole('button', { name: 'The text the model reads' }).click();
  await reader.locator('.role-phases button').last().click();
  await expect(reader.locator('.role-raw')).toContainText(
    '<user>I sold 84 cups at $6 each. What did I make?</user>',
  );
  await expect(reader.locator('.role-sample')).toContainText('84 × $6 = $504');
  await reader.locator('summary').first().click();
  await reader.locator('textarea').fill('Are you there?');
  await expect(reader.locator('.role-sample')).toBeEmpty();
  await expect(reader.locator('.role-raw')).toContainText('<user>Are you there?</user>');
  await reader.getByRole('button', { name: 'Restore example' }).click();
  await expect(reader.locator('.role-sample')).toContainText('profit');
  const context = page.locator('.lesson-board').nth(1);
  await context.locator('.motion-timeline button').last().click();
  await expect(context.locator('.tape-row[data-status="2"]')).toHaveCount(7);
});
for (const lang of ['en', 'zh']) {
  const zh = lang === 'zh';
  test('the answer cites its evidence or abstains in ' + lang, async ({ page }) => {
    await page.setViewportSize({ width: zh ? 360 : 375, height: 900 });
    const board = (await lesson(page, 'using-llms', lang)).first();
    const answer = board.locator('.shop-response');
    if (!zh)
      await expect(
        page.locator('.lesson p').filter({ hasText: 'The price page wins with' }),
      ).toContainText('tea $4. Now try delivery.');
    const reply = board.locator('.motion-timeline button').last();
    await reply.click();
    await expect(board.locator('[data-current=true] mark[data-cited=true]')).toHaveText(
      zh ? '茶 4 元。' : 'tea $4.',
    );
    await expect(answer).toContainText(zh ? '[价格]' : '[Prices]');
    const remove = answer.locator('button');
    await remove.click();
    await expect(board.locator('mark[data-cited=true]')).toHaveCount(0);
    await expect(answer).toContainText(zh ? '无法回答' : 'do not answer');
    await expect(board.locator('.shop-page[data-current=true] strong')).toHaveText(
      zh ? '配料' : 'Ingredients',
    );
    await remove.click();
    await expect(board.locator('mark[data-cited=true]')).toHaveCount(1);
    await board.locator('.shop-head > button').click();
    await reply.click();
    await expect(answer).toContainText(zh ? '无法回答' : 'do not answer');
    await expect(board.locator('.shop-page[data-current=true] .shop-score b')).toHaveText('16');
    await board.locator('.shop-head .knob-choice button').first().click();
    await reply.click();
    await remove.click();
    await expect(board.locator('.shop-page[data-current=true]')).toHaveCount(0);
    await expect(answer).toContainText(zh ? '无法回答' : 'do not answer');
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBe(0);
  });
  test('missing arguments and too little context in ' + lang, async ({ page }) => {
    await page.setViewportSize({ width: zh ? 390 : 1024, height: 952 });
    const boards = await lesson(page, 'using-llms', lang);
    const tools = boards.nth(1);
    await tools.locator('.motion-timeline button').nth(2).click();
    await expect(tools.locator('.tool-count b')).toHaveText(['32', '75', '137', '211', '302']);
    await expect(tools.locator('li[data-current=true]')).toContainText('RESULT 302');
    await tools.locator('.tool-entry button').first().click();
    await expect(tools.getByRole('alert')).toBeVisible();
    await expect(tools.locator('.tool-lines')).toHaveCount(0);
    await tools.locator('input').fill('0.1 0.2');
    await tools.locator('.motion-timeline button').last().click();
    await expect(tools.locator('.tool-lines')).toContainText('RESULT 0.3');
    await expect(tools.locator('li[data-current=true]')).toContainText('0.3');
    const window = boards.last();
    for (const [i, dropped] of [2, 3, 5].entries()) {
      await window.locator('.tape-cuts button').nth(i).click();
      await expect(window.locator('.tape-row[data-status="0"]')).toHaveCount(dropped);
      if (i === 0) await expect(window.locator('.conv-reason')).toContainText('504');
      else await expect(window.locator('.conv-reason')).not.toContainText('504');
    }
  });
}
test('check each claim, revisit a miss, reset and test a coherent but false report', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 920 });
  const boards = await lesson(page, 'limits');
  const game = boards.first(),
    tone = boards.last();
  await expect(page.locator('.quiz')).toHaveCount(7);
  const cards = game.locator('fieldset.fact-card');
  await expect(cards).toHaveCount(5);
  await game.locator('.fact-head button').click();
  for (const [i, v] of [0, 0, 1, 2, 0].entries())
    await cards.nth(i).locator('button').nth(v).click();
  await expect(game.locator('.fact-head')).toContainText('4 correct');
  await expect(game.locator('.fact-letters [data-hit=true]')).toHaveCount(3);
  await game.getByRole('button', { name: /Retry missed/ }).click();
  await cards.first().locator('button').nth(1).click();
  await expect(game.locator('.fact-grid')).toContainText('408');
  await expect(game.locator('.fact-head')).toContainText('5 correct');
  await game.locator('.fact-turn button').last().click();
  await expect(game.locator('.fact-head')).toContainText('0 correct');
  await tone.getByRole('button', { name: 'Add it up yourself' }).click();
  await expect(tone.locator('.claim-diff')).toContainText('10 cups too high');
  await tone.getByRole('button', { name: 'Use the measured total' }).click();
  await expect(tone.locator('.claim-text')).toContainText('60.4');
  await expect(tone.locator('.claim-diff')).toContainText('both match');
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBe(0);
});
