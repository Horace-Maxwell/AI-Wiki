import { test, expect } from '@playwright/test';
test('Retrieval study traces a coordinate, skips a piece and preserves the original question', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => {
    if (m.type() === 'error' || (m.type() === 'warning' && m.text().includes('same key')))
      errors.push(m.text().slice(0, 180));
  });
  await page.goto('/en/explainers/retrieval/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const vector = page.locator('.rt-vector button');
  await expect(vector).toHaveCount(32);
  await expect(vector.first()).toBeEnabled();
  await vector.first().press('End');
  await expect(vector.last()).toBeFocused();
  await expect(page.locator('.rt-factor')).toContainText('#32');
  const prompt = page.locator('.ex-prompt');
  await expect(prompt).toContainText('reinforcement learning');
  await page.locator('.rt-sources button').first().click();
  await expect(prompt).not.toContainText('reinforcement learning');
  await page.locator('.rt-tokens button').nth(1).click();
  await expect(prompt).toContainText('Which policy earns the most points in a game?');
  await page.locator('.rt-mode button').last().click();
  await expect(page.locator('.rt-combo strong')).toHaveCount(3);
  await page.locator('.rt-header input').fill('!!!!');
  await expect(page.locator('.ex-hits li')).toHaveCount(0);
  await expect(prompt).not.toContainText('[Source 1]');
  expect(errors).toEqual([]);
});
test('Retrieval study handles duplicate text, custom notes and a simulated approval on a phone', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 910 });
  await page.goto('/en/explainers/retrieval/?example=2&method=words');
  await expect(page.locator('.rt-header input')).toHaveValue('What does code 507 mean?');
  const text = 'Code 507.\n\nCode 507.\n\nCode 429.';
  await page.locator('.ex-field textarea').fill(text);
  await page.locator('.ex-hits button').nth(1).click();
  await expect(page.locator('.ex-hits button').nth(1)).toHaveAttribute('aria-pressed', 'true');
  await page.locator('.rt-sources button').first().click();
  await page.getByRole('button', { name: 'Do not send' }).click();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.ex-field textarea')).toHaveValue(text);
  await expect(page.locator('.rt-header input')).toHaveValue('What does code 507 mean?');
  await expect(page.locator('.ex-hits button').nth(1)).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.rt-sources button').first()).toHaveAttribute('aria-pressed', 'false');
  await expect(page.locator('.rt-agent')).toContainText('已拒绝');
  expect(page.url()).not.toContain('507');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
