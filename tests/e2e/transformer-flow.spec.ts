import { expect, test } from '@playwright/test';
test('Inspect a Transformer head from dot products through the projection and mute', async ({
  page,
}) => {
  await page.goto('/en/explainers/transformer/');
  const tokens = page.locator('.tx-token'),
    rows = page.locator('.tx-math tbody tr');
  await expect(tokens).toHaveCount(6);
  await expect(tokens.last()).toBeEnabled();
  await tokens.last().press('Home');
  await expect(tokens.first()).toBeFocused();
  await expect(rows).toHaveCount(1);
  await expect(page.locator('.flow-layer[data-chosen=true] .flow-link')).toHaveCount(1);
  await expect(page.locator('.flow-layer[data-chosen=true] [data-mask=true]')).toHaveCount(5);
  await expect(page.locator('.value-ledger tbody tr').first().locator('td').nth(1)).toHaveText(
    '1.0000',
  );
  await tokens.first().press('ArrowRight');
  await expect(tokens.nth(1)).toBeFocused();
  await expect(rows).toHaveCount(2);
  await page.locator('.flow-switch').getByLabel('Layer 2').click();
  await page.locator('.flow-switch').getByLabel('Head 3').click();
  await page.locator('.flow-extra').click();
  await expect(page.locator('.flow-bgpath').first()).toBeVisible();
  await page.getByRole('button', { name: 'Next step', exact: true }).click();
  await expect(page.locator('.flow-total')).toHaveText('4 / 6');
  await expect(page.locator('.flow-caption')).toContainText('384');
  await expect(page.locator('.flow-bgpath')).toHaveCount(0);
  await page.locator('.value-ledger select').selectOption('23');
  await rows.first().getByRole('button').click();
  const a = page.locator('.value-actual');
  await expect(a).not.toHaveText('0.0000');
  const v = await a.textContent();
  await page.getByLabel('Switch this head off').check();
  await expect(a).toHaveText('0.0000');
  await expect(page.locator('.tx-next em')).toHaveCount(10);
  await page.getByLabel('Switch this head off').uncheck();
  await expect(a).toHaveText(v!);
  await page.getByRole('button', { name: 'Full screen', exact: true }).click();
  await expect(page.locator('.full-zoom[aria-modal=true]')).toBeVisible();
  await page.locator('.full-actions a').click();
  await expect
    .poll(() =>
      page.evaluate(
        () =>
          document.querySelector('#attention-math')!.getBoundingClientRect().top -
          document.querySelector('.full-upper')!.getBoundingClientRect().bottom,
      ),
    )
    .toBeGreaterThanOrEqual(-1);
  await page.keyboard.press('Escape');
  await expect(page.locator('.full-zoom')).toHaveCount(0);
  await expect(a).toHaveText(v!);
});
test('Language switch keeps exact token IDs and undo private in the same tab', async ({ page }) => {
  await page.goto('/en/explainers/transformer/?k=15&temperature=0&layer=3&head=4');
  const p = 'A   Neural NETWORK!  🐝';
  await page.locator('.tx-text input').fill(p);
  await expect(page.locator('.tx-controls [role=status]')).toContainText('a neural network!');
  await page.locator('.tx-add').click();
  await page.locator('.tx-show').click();
  await expect(page.locator('.tx-next li')).toHaveCount(15);
  const values = () =>
    page.locator('.tx-token').evaluateAll((els) => els.map((e) => e.getAttribute('data-id')));
  const before = await values();
  await page.locator('.value-ledger select').selectOption('10');
  await page.locator('.value-ledger tbody button').first().click();
  await page.locator('.tx-check input').check();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.tx-check input')).toBeChecked();
  expect(page.url()).toContain('/zh/explainers/transformer/');
  expect(page.url()).not.toMatch(/ids=|network|resume|neural/i);
  expect(await values()).toEqual(before);
  await expect(page.locator('.value-ledger select')).toHaveValue('10');
  await expect(page.locator('.value-ledger tbody button').first()).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  await expect(page.locator('.tx-next li')).toHaveCount(15);
  await expect(page.locator('.flow-switch button[aria-pressed=true]')).toHaveText(['3', '4']);
  await page.locator('.tx-undo').click();
  await expect(page.locator('.tx-text input')).toHaveValue(p);
  await expect(page.locator('.tx-token')).toHaveCount(before.length - 1);
});
test('Transformer walkthrough plays, pauses on an edit and steps through 48 positions at 320 px', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 860 });
  await page.goto('/en/explainers/transformer/');
  await page.locator('.flow-play').click();
  await expect(page.locator('.flow-total')).toHaveText('2 / 6', { timeout: 8000 });
  await page.locator('.tx-text input').fill(' optimization'.repeat(52));
  await expect(page.locator('.tx-token')).toHaveCount(48);
  await expect(page.locator('.flow-play')).toHaveAccessibleName('Play walkthrough');
  await page.getByRole('button', { name: 'Previous token' }).click();
  await expect(page.locator('.tx-token[aria-pressed=true]')).toHaveCount(1);
  await expect(page.locator('.tx-token').nth(46)).toBeInViewport({ ratio: 0.98 });
  await page.locator('.tx-token').nth(46).press('Home');
  await expect(page.locator('.tx-token').first()).toBeInViewport({ ratio: 0.98 });
  await expect(page.locator('.flow [tabindex="0"]')).toHaveCount(2);
  await expect(page.locator('.tx-controls')).toContainText('last 48');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});
test('Attention math remains a valid anchor without the model', async ({ page, request }) => {
  for (const locale of ['zh', 'en']) {
    const path = '/' + locale + '/explainers/transformer/';
    const markup = await (await request.get(path)).text();
    expect(markup.match(/id="attention-math"/g)).toHaveLength(1);
    await page.route('**/models/mini/weights.bin', (route) => route.abort());
    await page.goto(path + '#attention-math');
    const equation = page.locator('#attention-math .tx-equation');
    await expect(equation.locator('math msqrt')).toHaveText('24');
    await expect(equation.locator('.sqrt svg')).toBeVisible();
    await expect(equation.locator('annotation')).toContainText(
      String.raw`\dfrac{q_iK^\top}{\sqrt{24}}`,
    );
    await equation.locator('.worked-head button').click();
    await expect(equation.locator('.worked-source code')).toContainText(String.raw`\sqrt{24}`);
    await expect(page.locator('#attention-math')).toHaveCount(1);
  }
});

test('edit a shared query feature, see every weight shift without changing the model, then recover it in Chinese', async ({
  page,
}) => {
  await page.goto('/en/explainers/transformer/#query-experiment');
  const probe = page.locator('.head-probe'),
    rows = probe.locator('button.probe-col');
  const compare = () =>
    rows.evaluateAll((nodes) =>
      nodes.map((n) =>
        Array.from(n.children)
          .slice(-2)
          .map((el) => el.textContent),
      ),
    );
  await expect(rows).toHaveCount(6);
  await expect(probe.getByRole('slider')).toBeInViewport();
  const result = await page.locator('.tx-next li').allTextContents();
  expect((await compare()).every(([a, b]) => a === b)).toBe(true);
  await rows.first().click();
  await probe.locator('select').selectOption({ value: '23' });
  await probe.locator('.worked-head button').first().click();
  const source = probe.locator('.worked-source code');
  const before = await source.textContent();
  await probe.getByRole('slider').press('End');
  await expect(source).not.toHaveText(before!);
  const shifted = await compare();
  expect(shifted.every(([a, b]) => a !== b)).toBe(true);
  expect(await page.locator('.tx-next li').allTextContents()).toEqual(result);
  await page.locator('[data-language-switch]').click();
  await expect(probe.getByRole('slider')).toHaveValue('4');
  await expect(probe.locator('select')).toHaveValue('23');
  await expect(rows.first()).toHaveAttribute('aria-pressed', 'true');
  expect(await compare()).toEqual(shifted);
  await probe.getByRole('button', { name: '偏移归零' }).click();
  expect((await compare()).every(([a, b]) => a === b)).toBe(true);
  await page.locator('.tx-token').first().click();
  await probe.getByRole('slider').press('Home');
  await expect(rows).toHaveCount(1);
  expect(await compare()).toEqual([['100%', '100%']]);
  await expect(probe).toContainText('这里只有一个可见的键');
});
