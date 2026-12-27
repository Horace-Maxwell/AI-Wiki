import { expect, test } from '@playwright/test';
test('All 25 parameters have a selectable gradient, update estimate and Python snapshot', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/en/explainers/backpropagation/?step=dh');
  await expect(page.locator('.ex-slope')).toHaveCount(7);
  const pick = page.getByLabel('Look inside');
  const ids = await pick
    .locator('option')
    .evaluateAll((els) =>
      els.map((el) => (el as HTMLOptionElement).value).filter((s) => /^[wb]-/.test(s)),
    );
  expect(ids.length).toBe(25);
  for (const id of ids) {
    await pick.selectOption(id);
    await expect(page.locator('.bp-central b')).toHaveText(/[\d.]+/);
    await expect(page.locator('.ex-sums b').last()).toHaveText(/[\d.]+/);
  }
  await pick.selectOption('w-0-1-0');
  const number = page.locator('.bp-compare .bp-pair b').first();
  await expect(number).toHaveText('0.0915916');
  await page.getByRole('button', { name: 'Increase', exact: true }).click();
  await expect(page.locator('.bp-explain')).toHaveAttribute('data-match', 'false');
  await page.getByRole('button', { name: 'Decrease', exact: true }).click();
  await expect(page.locator('.bp-explain')).toHaveAttribute('data-match', 'true');
  await expect(page.locator('.bp-explain')).toContainText('0.495658');
  await page.getByRole('button', { name: 'Reproduce in Python' }).click();
  await page.locator('.bp-code').getByRole('button', { name: 'Run', exact: true }).click();
  await expect(page.locator('.bp-code .pycell-out')).toContainText('backprop = 0.09159157', {
    timeout: 30000,
  });
  await page.locator('.bp-code textarea').fill('print(123)');
  await page.getByRole('button', { name: 'One step on all 60 dots' }).click();
  await expect(number).not.toHaveText('0.0915916');
  const current = await number.innerText();
  await page.locator('.bp-scrub input').press('Home');
  await expect(page.locator('.bp-scrub')).toContainText('Read step 0 / 1');
  await expect(number).toHaveText(current);
  await expect(page.locator('.bp-code textarea')).toHaveValue('print(123)');
  await page.getByRole('button', { name: 'Undo training' }).click();
  await expect(number).toHaveText('0.0915916');
  await page.getByRole('button', { name: 'Bias h₂', exact: true }).click();
  await expect(pick).toHaveValue('b-0-1');
  await page.getByRole('button', { name: 'Replace with current values' }).click();
  await expect(page.locator('.bp-code textarea')).toHaveValue(/parameter = \(0, 1, -1\)/);
  expect(errors).toEqual([]);
});
test('The vertical circuit keeps all layers and restores the selected parameter in Chinese', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 950 });
  await page.goto('/en/explainers/backpropagation/');
  const svg = page.locator('.bp-glass');
  await expect(svg).toHaveAttribute('data-vertical', 'true');
  await expect(svg.locator('.bp-edge[data-signal=false]')).toHaveCount(18);
  await expect(page.locator('.lab-phases button[aria-pressed=true]')).toBeEnabled();
  await page.locator('.lab-phases button[aria-pressed=true]').press('End');
  await expect(svg.locator('.ex-slope')).toHaveCount(7);
  await page.locator('#ex-part').selectOption('b-1-1');
  await page.getByRole('button', { name: 'One step on this dot' }).click();
  const mean = await page.locator('.bp-central b').innerText();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('#ex-part')).toHaveValue('b-1-1');
  await expect(svg.locator('.ex-slope')).toHaveCount(7);
  await expect(page.locator('.ex-tally')).toContainText('1 步');
  await expect(page.locator('.bp-central b')).toHaveText(mean);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await page.setViewportSize({ width: 1490, height: 936 });
  await expect(svg).toHaveAttribute('data-vertical', 'false');
  await page.locator('.lab-play').click();
  await expect(svg.locator('.ex-slope')).toHaveCount(0);
  await expect(page.locator('.lab-transport strong')).toHaveText('2 / 7', { timeout: 9000 });
  await page.locator('.lab-play').click();
  await expect(page.locator('.lab-play')).toHaveAccessibleName('播放讲解');
});

test('finite difference errors, the localized check and the exported experiment use the same h', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 890 });
  await page.goto('/en/explainers/backpropagation/?step=dh');
  await page.locator('#ex-part').selectOption('b-2-0');
  await page.locator('.bp-sweep summary').click();
  const rows = page.locator('.bp-h-list button');
  await expect(rows).toHaveCount(8);
  const errors = await rows.evaluateAll((els) =>
    els.map((el) => Number(el.lastElementChild!.textContent!.replace('−', '-'))),
  );
  expect(errors[1]!).toBeLessThan(errors[0]!);
  expect(errors[7]!).toBeGreaterThan(errors[4]!);
  await rows.last().click();
  const current = await page.locator('.bp-central b').innerText();
  const step = page.locator('.bp-delta b annotation');
  await expect(step).toContainText('10^{-10}');
  await page.locator('[data-language-switch]').click();
  await expect(step).toContainText('10^{-10}');
  await expect(page.locator('.bp-central b')).toHaveText(current);
  await page.getByRole('button', { name: '用 Python 复算' }).click();
  await expect(page.locator('.bp-code textarea')).toHaveValue(/h, rate = 1e-10, 0\.5/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
