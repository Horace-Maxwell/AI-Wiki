import { expect, test } from '@playwright/test';

test('change the GRU bracket, reopen the selected gate in Chinese and check the derivative', async ({
  page,
}) => {
  await page.goto('/en/explainers/memory/?length=10&step=4&net=gru');
  await expect(page.locator('.rec-step h2')).toContainText('Step 4');
  const rule = page
    .locator('#gate-calculation > .worked-math')
    .first()
    .locator('annotation')
    .first();
  await expect(rule).toHaveText('a=A+r_t[B]');
  await page.locator('.rec-derive summary').click();
  await expect(page.locator('.rec-derive details annotation').nth(2)).toContainText('+b_h');
  await page.locator('[data-gate=reset]').click();
  await expect(rule).toHaveText('a=A+B');
  await expect(page.locator('.rec-derive details annotation').nth(2)).not.toContainText('+b_h');
  await expect(page).toHaveURL(/gate=reset/);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('[data-gate=reset]')).toHaveAttribute('aria-pressed', 'true');
  await page.locator('.rec-trace header button').click();
  await expect(page.locator('.rec-trace .worked-lines annotation').last()).toContainText('t&=4');
  await page.locator('.rec-player input').press('End');
  await expect(page.locator('.rec-trace .worked-lines annotation').last()).toContainText('t&=10');
});
test('inspect one pooled maximum, a normalized shape score and an off-center strided window', async ({
  page,
}) => {
  await page.goto('/en/explainers/convolution/?step=pool1');
  const rule = page.locator('#vision-calculation .worked-lines annotation');
  await expect(rule.first()).toContainText('max_');
  await page.locator('.cv-layers button').last().click();
  await expect(rule.last()).toContainText('0.939');
  const calc = page.locator('.ex-before .worked-lines annotation');
  await expect(calc.nth(1)).toContainText('&=20');
  for (const row of await page.locator('.ex-slide .knob-choice').all())
    await row.locator('button').nth(1).click();
  await expect(calc.nth(1)).toContainText('&=10');
  await page.locator('.cv-scan input').press('End');
  await expect(calc.last()).toContainText('(u,v)&=(19,19)');
});
