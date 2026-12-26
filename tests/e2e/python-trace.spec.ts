import { test, expect } from '@playwright/test';
test('each assignment arrives before print and survives keyboard seek, replay, zoom and close', async ({
  page,
}) => {
  await page.goto('/en/learn/variables/');
  const cell = page.locator('.pycell').first();
  const screen = cell.locator('.step-screen');
  const control = cell.getByRole('button', { name: 'Watch line by line' });
  await expect(control).toHaveAttribute('aria-expanded', 'true');
  await control.click();
  await expect(cell.locator('.step')).toBeFocused();
  await page.keyboard.press('ArrowRight');
  await expect(cell.locator('[data-assigned=knob] b')).toHaveText('3');
  await cell.getByRole('button', { name: 'Step 3 of 4, line 3' }).click();
  await expect(cell.locator('.step-box b')).toHaveText(['3', '28', '84']);
  await expect(screen).toContainText('Nothing printed yet');
  await cell.getByRole('button', { name: 'Enlarge debugger' }).click();
  await expect(cell.locator('dialog')).toBeVisible();
  await expect(cell.locator('dialog .step-wires g')).toHaveCount(3);
  const range = cell.getByRole('slider', { name: 'Go to a step' });
  await range.focus();
  await page.keyboard.press('End');
  await expect(screen.locator('mark')).toHaveText('84');
  await page.keyboard.press('Escape');
  await expect(cell.getByRole('button', { name: 'Enlarge debugger' })).toBeFocused();
  await cell.getByRole('button', { name: 'Reset steps' }).click();
  await cell.getByRole('combobox').selectOption('2');
  await cell.getByRole('button', { name: 'Play', exact: true }).click();
  await expect(cell.locator('[data-assigned=knob]')).toBeVisible();
  await cell.getByRole('button', { name: 'Pause', exact: true }).click();
  await cell.getByRole('button', { name: 'Close', exact: true }).click();
  await expect(control).toHaveAttribute('aria-expanded', 'false');
  await expect(control).toBeFocused();
});
test('a missing optional recording runs in Python on demand, including emoji and late lines', async ({
  page,
}) => {
  test.slow();
  await page.route('**/steps/*.json', (r) => r.fulfill({ status: 404 }));
  await page.goto('/en/learn/variables/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const cell = page.locator('.pycell').first();
  const watch = cell.getByRole('button', { name: 'Watch line by line' });
  await watch.click();
  await expect(cell.locator('.step')).toBeVisible({ timeout: 60000 });
  await cell
    .getByRole('textbox')
    .fill(
      'print("🌱")\n' +
        Array.from({ length: 28 }, (_, i) => 'answer = ' + i).join('\n') +
        '\nprint(answer)',
    );
  await watch.click();
  const seek = cell.getByRole('slider');
  await expect(seek).toHaveAttribute('max', '30');
  await seek.press('End');
  await expect(cell.locator('.step-screen mark')).toHaveText('27');
  await expect(cell.locator('.step-screen pre')).toHaveText('🌱\n27');
  const visible = () =>
    cell.locator('.step-code .is-on').evaluate((el) => {
      const clip = el.parentElement!.getBoundingClientRect(),
        row = el.getBoundingClientRect();
      return row.bottom <= clip.bottom && row.top >= clip.top;
    });
  await expect.poll(visible).toBe(true);
  await seek.press('Home');
  await seek.press('ArrowRight');
  await expect.poll(visible).toBe(true);
  await expect(cell.locator('.step-screen mark')).toHaveText('🌱');
});
test('a phone can read changed array elements and reach the last turn in Chinese', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 740 });
  await page.goto('/zh/learn/loops/');
  const cell = page.locator('.pycell').first();
  await cell.getByRole('button', { name: '下一步' }).click();
  await expect(cell.locator('.step-row b')).toHaveText(['10', '15', '20', '25', '30']);
  await cell.getByRole('button', { name: '下一步' }).press('End');
  await expect(cell.locator('.step-screen pre')).toHaveText('30\n45\n60\n75\n90');
  await expect(cell.locator('.step-wires g')).toHaveCount(0);
  expect(await cell.locator('.step').evaluate((e) => e.scrollWidth - e.clientWidth)).toBe(0);
});
