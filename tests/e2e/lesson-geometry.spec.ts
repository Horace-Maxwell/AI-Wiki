import { expect, test, type Locator, type Page } from '@playwright/test';
async function open(page: Page, id: string, lang = 'en') {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto(`/${lang}/learn/${id}/`);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  return page.locator('.lesson-board').first();
}
async function change(slider: Locator, value: string) {
  await slider.fill(value);
  await expect(slider).toHaveValue(value);
}

test('a single sales day is the same in the glasses, line and arithmetic', async ({ page }) => {
  const lab = await open(page, 'what-ai-does');
  await expect(lab.locator('.sale-eq')).toHaveText('2 × 20 = 40 cups');
  await lab.getByRole('button', { name: /Day 1,/ }).click();
  await expect(lab.locator('.lemon-diff')).toHaveText(/12 cups/);
  await lab.locator('.sale-table summary').click();
  await lab.locator('.sale-table td button').last().click();
  await expect(lab.locator('.sale-eq')).toContainText('2 × 30 = 60');
  await lab.getByRole('button', { name: 'Step', exact: true }).click();
  await expect(lab.locator('.sale-eq')).toContainText('2.1 × 30 = 63');
  await lab.getByRole('button', { name: 'Back', exact: true }).click();
  await expect(lab.locator('.sale-eq')).toContainText('2 × 30 = 60');
  await lab.getByRole('button', { name: 'Let the computer turn it' }).click();
  await expect(lab.locator('.knob-score')).toContainText('1.6', { timeout: 12000 });
  await expect(lab.locator('.sale-result')).toContainText('84 cups');
});
test('both loss minima, isolated square and impossible negative prediction', async ({ page }) => {
  const lab = await open(page, 'loss');
  await lab.getByRole('button', { name: /best setting/ }).click();
  await expect(lab.locator('.sale-result')).toContainText('2.62');
  await expect(lab.locator('.sale-result')).toContainText('1.52');
  await lab.getByRole('button', { name: /Minimize/ }).click();
  await expect(lab.locator('.sale-result')).toContainText('1.32');
  await expect(lab.locator('.sale-result')).toContainText('3.64');
  await lab.getByRole('button', { name: /Isolate/ }).click();
  await expect(lab.locator('.sale-square')).toHaveCount(1);
  await change(lab.getByRole('slider').first(), '0');
  await change(lab.getByRole('slider').last(), '-20');
  await expect(lab.locator('.sales-warning')).toContainText('negative');
  await lab.getByRole('button', { name: 'Start over' }).click();
  await expect(lab.locator('.sale-square')).toHaveCount(5);
  await expect(lab.locator('.sales-warning')).toHaveCount(0);
});
test('zoom converges, angles can be undefined, downhill and undo share a trail', async ({
  page,
}) => {
  let lab = await open(page, 'derivatives');
  await lab.getByRole('button', { name: 'Across 0.01', exact: true }).click();
  await expect(lab.locator('.slope-details')).toContainText('6.01');
  await expect(lab.locator('.slope-note')).toContainText('0.01');
  await change(lab.getByRole('slider').first(), '4');
  await expect(lab.locator('.slope-details')).toContainText('8.01');
  await lab.getByRole('button', { name: 'Reset', exact: true }).click();
  await expect(lab.locator('.slope-details')).toContainText('÷ 1 = 7');
  lab = await open(page, 'dot-product');
  await lab.getByRole('button', { name: 'Right angle' }).click();
  await expect(lab.locator('.knob-score')).toContainText('perpendicular');
  await change(lab.getByRole('slider').first(), '0');
  await expect(lab).toContainText('undefined');
  lab = await open(page, 'many-knobs');
  const point = lab.locator('.bowl-view .bowl-dot');
  const original = await point.getAttribute('cx');
  await lab.getByRole('button', { name: /Step against/ }).click();
  await expect(lab.locator('.bowl-aside')).toContainText('3.2');
  await lab.getByRole('button', { name: 'Back', exact: true }).click();
  await expect(point).toHaveAttribute('cx', original!);
  await lab.getByRole('slider').first().press('Home');
  expect(await point.getAttribute('cx')).not.toBe(original);
});
test('the last draw, history and actual shares agree, even on a boundary', async ({ page }) => {
  await page.addInitScript(() => {
    Math.random = () => 0.5;
  });
  const lab = await open(page, 'probability');
  await lab.getByRole('button', { name: 'Draw once' }).click();
  await expect(lab.locator('.draw-status')).toContainText('ball 6, blue');
  await expect(lab.locator('.sample-pin')).toHaveText('0.500');
  await expect(lab.locator('.globe-balls [data-drawn=true]')).toHaveText('6');
  await lab.getByRole('button', { name: 'Draw 1000 times' }).click();
  await expect(lab.locator('.draw-actions b')).toHaveText('1001');
  await expect(lab.locator('.recent-marbles .lotto-ball')).toHaveCount(10);
  await expect(lab.locator('.draw-table .draw-observed b').nth(1)).toHaveText('1');
  await lab.getByRole('button', { name: /rule out red/ }).click();
  await expect(lab.locator('.condition-balls .lotto-ball')).toHaveCount(5);
  await lab.getByRole('button', { name: 'Clear' }).click();
  await expect(lab.locator('.sample-pin')).toHaveCount(0);
  await expect(lab.locator('.globe-balls .lotto-ball')).toHaveCount(10);
});
test('the same sample survives a logit shift, but a different top-k can change the result', async ({
  page,
}) => {
  let lab = await open(page, 'softmax');
  await expect(lab.locator('.sample-label strong')).toHaveText('Cola');
  const before = await lab.locator('.strip-key').innerText();
  await lab.getByRole('button', { name: /Add 10/ }).click();
  expect(await lab.locator('.strip-key').innerText()).toBe(before);
  await lab.getByRole('button', { name: 'Tea', exact: true }).click();
  await expect(lab.locator('.purchase')).toContainText('2.408');
  lab = await open(page, 'sampling');
  await expect(lab.locator('.sample-label strong')).toHaveText('Cola');
  await lab.getByRole('button', { name: 'Top 2' }).click();
  await expect(lab.locator('.strip-key')).toContainText('0.731');
  await expect(lab.locator('.sample-label strong')).toHaveText('Lemonade');
  await lab.getByRole('slider', { name: /draw position/ }).press('End');
  await expect(lab.locator('.sample-label strong')).toHaveText('Cola');
  await lab.getByRole('button', { name: 'Top 1' }).click();
  await expect(lab.locator('.sample-label strong')).toHaveText('Lemonade');
  await lab.getByRole('button', { name: 'Start over' }).click();
  await expect(lab.locator('.sample-label strong')).toHaveText('Cola');
});
test('word transition, terminal words, undo and a custom corpus', async ({ page }) => {
  const lab = await open(page, 'next-word');
  await lab.getByRole('slider').press('End');
  await lab.getByRole('button', { name: 'Use the pointer' }).click();
  await expect(lab.locator('.knob-written b')).toHaveText('mat');
  await expect(lab.locator('.latest-pick')).toContainText('1 out of 3');
  await lab.getByRole('button', { name: /Undo/ }).click();
  await expect(lab.locator('.knob-written b')).toHaveText('the');
  await lab.locator('.source-pairs button').last().click();
  await expect(lab.locator('.word-stop')).toContainText('ran');
  await expect(lab.getByRole('button', { name: 'Draw the next word' })).toBeDisabled();
  const box = lab.getByRole('textbox');
  await box.fill('');
  await expect(lab.locator('.word-stop')).toContainText('two or more');
  await box.fill('One two ONE three');
  await expect(lab.locator('.source-pairs button[aria-pressed=true]')).toHaveCount(2);
  await expect(lab.locator('.strip-key b')).toHaveText(['0.5', '0.5']);
});
test('binary outcome flips the loss at a fixed score', async ({ page }) => {
  const lab = await open(page, 'yes-or-no');
  await lab.getByRole('slider').press('End');
  await expect(lab.locator('.odds-feedback b').last()).toHaveText('0.002');
  await lab.getByRole('button', { name: 'They did not' }).click();
  await expect(lab.locator('.odds-feedback b').last()).toHaveText('6.002');
  await lab.locator('.odds-gradient summary').click();
  await expect(lab.locator('.odds-gradient p').last()).toContainText('positive slope');
});

test('the chain rule separates the output from the slope and verifies it numerically', async ({
  page,
}) => {
  const lab = await open(page, 'chain-rule');
  await lab.getByRole('button', { name: 'y = (3x)²' }).click();
  await lab.getByRole('button', { name: /Multiply both rates/ }).click();
  await expect(lab.locator('.probe-results b')).toHaveText([/36\.009$/, '36', '0.009']);
  await change(lab.getByRole('slider').first(), '-1');
  await expect(lab.locator('.probe-results b')).toHaveText([/−17\.991$/, '−18', '0.009']);
  await lab.getByRole('button', { name: '0.1', exact: true }).click();
  await expect(lab.locator('.probe-results b').last()).toHaveText('0.9');
});
test('a fast step goes off the plot, the landing and actual overshoot are recoverable', async ({
  page,
}) => {
  const lab = await open(page, 'gradient-descent');
  await lab.getByRole('button', { name: 'Learning rate 0.003' }).click();
  await lab.getByRole('button', { name: 'Take a step' }).click();
  await expect(lab.locator('.fit-stats dd').first()).toHaveText('8.142');
  await expect(lab.locator('.descent-now')).toHaveCount(0);
  await lab.locator('.fit-focus').click();
  await expect(lab.locator('.descent-now')).toHaveCount(1);
  await lab.getByRole('button', { name: 'Learning rate 0.001' }).click();
  await lab.getByRole('button', { name: 'Take a step' }).click();
  await lab.locator('.fit-focus').click();
  await expect(lab.locator('.fit-stats dd').first()).toHaveText('2.714');
  await expect(lab.locator('.descent-next')).toHaveCount(1);
});
test('the held-out examples are hidden until a choice and not silently reused', async ({
  page,
}) => {
  const lab = await open(page, 'overfitting');
  await lab.getByRole('slider').press('End');
  await expect(lab.locator('.bend-values b')).toHaveText(['0', '?']);
  await lab.getByRole('button', { name: 'Test it on new days' }).click();
  await expect(lab.locator('.fit-new')).toHaveCount(6);
  await expect(lab.locator('.bend-values b')).toHaveText(['0', '9.13']);
  await lab.getByRole('slider').press('Home');
  await expect(lab.locator('.bend-values b')).toHaveText(['4.33', '2.51']);
  await expect(lab.locator('.knob-note')).toContainText('degree 6');
  await lab.getByRole('button', { name: 'Hide the new days' }).click();
  await lab.locator('.fit-detail summary').click();
  await expect(lab.locator('.fit-detail tbody tr')).toHaveCount(7);
});
