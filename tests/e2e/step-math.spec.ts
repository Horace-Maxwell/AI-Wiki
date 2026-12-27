import { test, expect } from '@playwright/test';
test('a missing weather report still has a valid denominator at extreme transition rates', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/chance/?model=weather');
  await expect(page.locator('.ex-days button')).toHaveCount(7);
  const sliders = page.locator('.pr-lab .ex-side input[type="range"]');
  await expect(sliders).toHaveCount(4);
  for (const [i, v] of ['0.05', '0.95', '0.05', '0.95'].entries()) await sliders.nth(i).fill(v);
  await page.locator('.pr-sequences button').nth(4).click();
  const panel = page.locator('.pr-lab .ex-side').last();
  await expect(panel).toContainText('Nobody came');
  const formula = panel.locator(':scope > .worked-math').last();
  await expect(formula.locator('annotation').last()).toContainText(String.raw`\dfrac{0.947254}{1}`);
  await page.locator('.pr-smoothing summary').click();
  await expect(page.locator('.pr-smoothing annotation').last()).toContainText('p_{5}^*');
  expect(errors).toEqual([]);
});
test('first Adam step corrects both moments and makes a move on both axes', async ({ page }) => {
  await page.goto('/en/explainers/optimizers/?method=adam&step=1');
  const axes = page.locator('.op-math .ex-two>div');
  for (const [i, [m, v, x]] of [
    ['-0.34', '0.1156', '-3.3'],
    ['3.2', '10.24', '1.5'],
  ].entries()) {
    const eq = axes.nth(i).locator('.worked-lines');
    await expect(eq).toHaveCount(6);
    await expect(eq.nth(2).locator('annotation').last()).toContainText(String.raw`\approx${m}`);
    await expect(eq.nth(3).locator('annotation').last()).toContainText(String.raw`\approx${v}`);
    await expect(eq.nth(5).locator('annotation').last()).toContainText(String.raw`\approx ${x}`);
  }
  await expect(page.locator('.op-canvas input')).toBeEnabled();
  await page.locator('.op-canvas input').press('Home');
  await expect(axes).toHaveCount(0);
  await expect(page.locator('.op-expression .worked-lines')).toHaveCount(2);
});
