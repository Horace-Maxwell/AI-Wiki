import { test, expect, type Page } from '@playwright/test';
async function start(page: Page, id: string) {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/en/papers/' + id + '/#try');
  await page.locator('.read-demo[data-ready=true]').waitFor();
  await page.locator('.paper-nav a[href="#try"]').click();
  await expect(page.locator('.read-heading button')).toBeInViewport();
  const nav = await page.locator('.paper-nav').boundingBox();
  const button = await page.locator('.read-heading button').boundingBox();
  expect(button!.y).toBeGreaterThanOrEqual(nav!.y + nav!.height - 1);
}
test('Masking a future word changes the raw score but leaves the output alone. Keep the full row and focus across languages', async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 900 });
  await start(page, 'attention-all-you-need');
  const output = page.locator('.read-solve .worked-math').last().locator('annotation').last();
  const slider = page.locator('.read-knob input');
  const before = await output.textContent();
  await slider.press('End');
  await expect(output).toHaveText(before!);
  await page.locator('.read-computation .studio-switch button').last().press('Enter');
  await expect(output).not.toHaveText(before!);
  const third = page.locator('.read-attention button').nth(2);
  await third.press('Space');
  await expect(third).toHaveAttribute('aria-pressed', 'true');
  const visible = await output.textContent();
  const button = page.locator('.read-solve .worked-head button').last();
  await button.click();
  const tex = page.locator('.read-solve .worked-source code');
  await expect(tex).toContainText(visible!);
  await button.press('Escape');
  await expect(tex).toHaveCount(0);
  await page.locator('[data-language-switch]').click();
  await expect(slider).toHaveValue('6');
  await expect(third).toHaveAttribute('aria-pressed', 'true');
  await expect(output).toHaveText(visible!);
  await page.locator('.read-heading button').click();
  await expect(slider).toHaveValue('2');
  await expect(output).toHaveText(before!);
});
test('A short last tile has the same result as the whole row, and changing width keeps a valid tile', async ({
  page,
}) => {
  await start(page, 'flashattention');
  const part = page.locator('.read-computation > small').first();
  await expect(part).toContainText('1–6 / 8');
  await page.locator('.read-tiles button').last().press('Enter');
  await expect(part).toContainText('1–8 / 8');
  await expect(page.locator('.read-tiles button[aria-pressed=true]')).toHaveCount(2);
  const score = (await page.locator('.read-fork > span').first().innerText()).split(' ').at(-1);
  await expect(part).toContainText(score!);
  await page.locator('.read-knob input').press('End');
  await expect(page.locator('.read-tiles button[aria-pressed=true]')).toHaveCount(8);
  await page.locator('.read-computation summary').click();
  await expect(page.locator('.read-computation tbody tr[data-active=true]')).toHaveCount(1);
  await page.locator('.read-heading button').click();
  await expect(part).toContainText('1–6 / 8');
});
test('Noise, rotary position and graph controls expose the selected numbers', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 970 });
  await start(page, 'denoising-diffusion-probabilistic-models');
  const last = page.locator('.read-solve .worked-lines annotation').last();
  const initial = await last.textContent();
  await page.locator('.read-axes input').first().press('Home');
  await page.locator('.read-axes input').last().press('End');
  await expect(last).not.toHaveText(initial!);
  await expect(page.locator('.read-solve')).toContainText('Row 1, column 9');
  await start(page, 'roformer');
  const old = await last.textContent();
  await page.locator('.read-computation .studio-switch button').last().click();
  const updated = await last.textContent();
  expect(old).not.toEqual(updated);
  expect(old!.split('k&').at(-1)).toEqual(updated!.split('k&').at(-1));
  await start(page, 'semi-supervised-classification-graph-convolutional');
  await page.locator('.read-graph button').last().press('Enter');
  await expect(page.locator('.read-solve')).toContainText('Node 3');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toEqual(320);
});
