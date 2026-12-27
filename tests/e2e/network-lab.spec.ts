import { expect, test, type Page } from '@playwright/test';
async function scene(page: Page, id: string, lang = 'en') {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto(`/${lang}/learn/${id}/`);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  return page.locator('.lesson-board').first();
}

test('keyboard switches and row selection agree with the actual circuit and lamp', async ({
  page,
}) => {
  const lab = await scene(page, 'layers');
  const lamp = lab.locator('.xor-light');
  await expect(lamp).toHaveAttribute('data-lit', 'true');
  await lab.getByRole('button', { name: 'Switch B' }).press('Space');
  await expect(lamp).toHaveAttribute('data-lit', 'false');
  await expect(lab.locator('.xor-lines b')).toHaveText(['2', '1', '0']);
  await lab.getByRole('button', { name: 'A = 0, B = 1' }).click();
  await expect(lamp).toHaveAttribute('data-lit', 'true');
  await expect(lab.locator('.xor-table [data-current=true] td')).toHaveText([
    '0',
    '1',
    '1',
    '0',
    '1',
  ]);
  await lab.getByRole('button', { name: 'Spot the exception' }).click();
  await expect(lab.locator('.xor-steps div')).toContainText('both switches');
  await lab.locator('.xor-check summary').click();
  await expect(lab.locator('.xor-check p')).toContainText('(0.5, 0.5)');
});
test('a ReLU term can turn off and the full curves stay on the plot', async ({ page }) => {
  const lab = await scene(page, 'activation');
  const slider = lab.getByRole('slider').first();
  await expect(lab.locator('.hinge-sum strong')).toHaveText('2');
  await slider.press('Home');
  await expect(lab.locator('.hinge-sum strong')).toHaveText('0');
  await lab.getByRole('button', { name: 'Without ReLU' }).click();
  await expect(lab.locator('.hinge-sum strong')).toHaveText('5');
  await lab.getByRole('slider').nth(1).press('End');
  await lab.getByRole('slider').nth(2).press('End');
  await expect(lab.locator('.hinge-sum strong')).toHaveText('−12');
  await lab.getByRole('button', { name: 'Reset' }).click();
  await expect(lab.locator('.hinge-sum strong')).toHaveText('2');
});
test('two predictions share the same day and only one reacts to the weekend weight', async ({
  page,
}) => {
  const lab = await scene(page, 'neuron');
  const output = lab.locator('.neuron-compare-row b');
  await expect(output).toHaveText(['85', '95']);
  await lab.getByRole('button', { name: 'Weekday', exact: true }).click();
  await lab.getByRole('slider', { name: /weight for the weekend/i }).press('Home');
  await expect(output).toHaveText(['85', '65']);
  await expect(lab.locator('.neuron-out b')).toHaveText('85');
  await lab.locator('.neuron-compare-row').last().click();
  await expect(lab.locator('.neuron-out b')).toHaveText('65');
});
test('forward difference and simultaneous update do not corrupt the original weights', async ({
  page,
}) => {
  const lab = await scene(page, 'backprop');
  await lab.locator('.grad-proof summary').click();
  await lab.locator('.bp-ticks button').last().click();
  await expect(lab.locator('.nudge-example b')).toHaveText('64.0064');
  await expect(lab.locator('.grad-loss b')).toHaveText(['16', '0.02359296']);
  await lab.getByRole('button', { name: '0.05', exact: true }).click();
  await expect(lab.locator('.grad-proof p[role=status]')).toContainText('went up');
  await expect(lab.getByLabel('Weight w1')).toHaveValue('3');
  await lab.getByLabel('Weight w1').fill('0');
  await lab.getByLabel('Weight w2').fill('0');
  await expect(lab.locator('.grad-loss b')).toHaveText(['400', '400']);
  await expect(lab.locator('.grad-proof p[role=status]')).toContainText('zero gradient');
});
test('follow one real observation through the hidden units and a replay', async ({ page }) => {
  const lab = await scene(page, 'training-loop');
  await lab.getByRole('button', { name: /largest loss/ }).click();
  await expect(lab.locator('.point-title')).toContainText('21');
  await expect(lab.locator('.point-title')).toContainText('Mistake');
  await expect(lab.locator('.point-ring')).toHaveCount(1);
  await lab.locator('.point-units button').nth(4).click();
  await expect(lab.locator('.point-read')).toContainText('Hidden unit 5');
  const initial = await lab.locator('.point-read').innerText();
  await lab.getByRole('button', { name: 'One step' }).click();
  await expect(lab.locator('.point-read')).not.toHaveText(initial, { useInnerText: true });
  await lab.getByRole('slider').press('Home');
  await expect(lab.locator('.point-read')).toHaveText(initial, { useInnerText: true });
  await lab.locator('.net-choice .check').click();
  await expect(lab.locator('.point-ring')).toHaveCount(0);
  await lab.locator('.net-pick select').selectOption('2');
  await expect(lab.locator('.point-title')).toContainText('Validation');
});
