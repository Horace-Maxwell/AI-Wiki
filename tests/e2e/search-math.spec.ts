import { test, expect } from '@playwright/test';
test('choose a BM25 term, keep a custom question in Chinese and verify an absent vote', async ({
  page,
}) => {
  await page.goto('/en/explainers/retrieval/?method=words');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page.locator('.rt-mode .ex-steps button').first().click();
  const ask = page.locator('.rt-header input');
  await ask.fill('red red berry');
  await page.locator('.rt-lab textarea').first().fill('red red berry.\n\nberry.');
  const cell = page.locator('.rt-words button').filter({ hasText: 'berry' });
  await cell.click();
  await expect(page.locator('.rt-token')).toContainText('berry');
  await expect(page.locator('.rt-words button')).toHaveCount(2);
  const eq = await page.locator('.rt-explain annotation').allTextContents();
  expect(eq).toHaveLength(8);
  expect(eq.join(' ')).not.toContain('berry');
  await page.locator('[data-language-switch]').click();
  await expect(cell).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.rt-explain annotation')).toHaveText(eq);
  await ask.fill('9876543210123456');
  await page.locator('.rt-lab textarea').first().fill('9876543210123456');
  await page.locator('.rt-mode .ex-steps button').last().click();
  await expect(page.locator('.rt-explain .worked-lines annotation').last()).toContainText(
    String.raw`\dfrac1{60+1}+0`,
  );
});
test('switch a queue rule, then distinguish a fresh move from the UCB choice', async ({ page }) => {
  await page.goto('/en/explainers/search/?step=10');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await page.locator('.pf-calc summary').click();
  const priority = page.locator('.pf-calc .worked-lines').last().locator('annotation').first();
  await expect(priority).toHaveText('f=g+h');
  await page.locator('.pf-bar .ex-steps button').nth(1).click();
  await expect(priority).toHaveText('f=-i');
  const choices = page.locator('.pf-trial .worked-lines');
  await expect(choices).toHaveCount(2);
  await page.locator('.pf-trial input').press('Home');
  await expect(choices).toHaveCount(1);
  await expect(choices.locator('annotation').last()).toContainText('0+1');
});

test('the most useful term differs by language and muting never edits the prompt', async ({
  page,
}) => {
  for (const [lang, word] of [
    ['en', 'which'],
    ['zh', '得分'],
  ] as const) {
    await page.goto('/' + lang + '/explainers/retrieval/?method=words');
    await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
    await page.locator('.rt-mode .ex-steps button').first().click();
    const trial = page.locator('.rt-trap button');
    await expect(trial).toContainText(word);
    const first = await page.locator('.ex-hits button').first().textContent();
    const old = await page.locator('.rt-header input').inputValue();
    const scores = page.locator('.rt-words button');
    await expect(scores.first()).toHaveText(word);
    await trial.click();
    await expect(scores.filter({ hasText: new RegExp('^' + word + '$') })).toHaveCount(0);
    await expect(page.locator('.ex-prompt')).toContainText(old);
    await page.locator('.rt-restore').click();
    await expect(page.locator('.ex-hits button').first()).toHaveText(first!);
    await expect(trial).toBeVisible();
  }
});
