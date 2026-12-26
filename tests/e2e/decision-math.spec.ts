import { expect, test } from '@playwright/test';
test('follow the same dot through one assignment, a partial projection and translation', async ({
  page,
}) => {
  await page.goto('/en/explainers/classic/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const circled = page.locator('.ml-picked'),
    choice = page.locator('.ml-point-choice select');
  const origin = await circled.getAttribute('transform');
  await choice.selectOption('14');
  await expect(circled).not.toHaveAttribute('transform', origin!);
  const picked = await circled.getAttribute('transform');
  await page.locator('.ml-advance button').first().click();
  const eq = page.locator('.ex-bare .worked-lines annotation');
  await expect(eq.nth(1)).toContainText('x_{15}');
  await expect(eq).toHaveCount(6);
  await page.locator('.ex-bare .knob-choice button').nth(1).click();
  await page.locator('.ex-bare input[type=range]').fill('66');
  await expect(circled).not.toHaveAttribute('transform', picked!);
  await expect(eq.nth(1)).toContainText('t&=0.66');
  const check = await eq.nth(1).textContent();
  await page.locator('[data-language-switch]').click();
  await expect(choice).toHaveValue('14');
  await expect(eq.nth(1)).toHaveText(check!);
});
test('rewinding a pull restores the terms of that update without changing later probabilities', async ({
  page,
}) => {
  await page.goto('/en/explainers/rewards/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const hold = page.locator('.rl-hold input'),
    lines = page.locator('.ex-bare .worked-lines annotation');
  await page.getByRole('button', { name: 'Pull once', exact: true }).click();
  const first = await lines.allTextContents();
  await expect(lines).toHaveCount(10);
  await page.locator('.ex-bare .ex-side').first().locator('input[type=range]').last().press('End');
  await page.getByRole('button', { name: 'Pull 100 times', exact: true }).click();
  const last = await lines.allTextContents();
  expect(first).not.toEqual(last);
  await hold.press('Home');
  await expect(lines).toHaveCount(2);
  await hold.press('ArrowRight');
  await expect(lines).toHaveText(first);
  await hold.press('End');
  await expect(lines).toHaveText(last);
  await expect(hold).toHaveValue('101');
});
