import { test, expect, type Page } from '@playwright/test';
const open = async (page: Page, id: string, lang = 'en') => {
  await page.goto('/' + lang + '/learn/' + id + '/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  await page.evaluate(() => document.fonts.ready);
  return page.locator('.lesson-frame').first();
};
test('Learners can compare coarse and fine steps against all five sales records', async ({
  page,
}) => {
  const board = await open(page, 'what-ai-does');
  const dial = board.getByRole('slider').first();
  await board.getByRole('button', { name: 'Let the computer turn it' }).click();
  await expect(dial).toHaveValue('3', { timeout: 12000 });
  await expect(board.locator('.knob-score')).toContainText('1.6');
  await board.getByRole('button', { name: '0.01', exact: true }).press('Enter');
  await board.getByRole('button', { name: 'Step', exact: true }).press('Enter');
  await expect(dial).toHaveValue('3.01');
  await board.getByRole('button', { name: 'Let the computer turn it' }).click();
  await expect(dial).toHaveValue('3.03');
  await expect(board.locator('.knob-score')).toContainText('1.48');
  await expect(board.locator('.dial-sum b')).toHaveText(['1.7', '2.45', '1.4', '1.75', '0.1']);
  await expect(board.locator('.dial-paper annotation')).toContainText(
    String.raw`\frac{7.4}{5}=1.48`,
  );
  await page.locator('[data-language-switch]').click();
  await expect(dial).toHaveValue('3.03');
  await board.getByRole('button', { name: '退一步' }).click();
  await expect(dial).toHaveValue('3.02');
  await board.getByRole('button', { name: '重新开始' }).click();
  await expect(dial).toHaveValue('2');
  await expect(dial).toHaveAttribute('step', '0.1');
});
test('Live chain rule keeps height and derivative separate and restores the same formula in Chinese', async ({
  page,
}) => {
  const board = await open(page, 'chain-rule');
  await board.getByRole('button', { name: 'y = (3x)²' }).click();
  await board.getByRole('button', { name: 'x = 3', exact: true }).click();
  const eq = board.locator('.chain-read annotation');
  await expect(eq).toContainText('=54');
  await expect(board.locator('.knob-box b')).toHaveText(['3', '9', '81']);
  await board.getByRole('button', { name: 'x = -1', exact: true }).click();
  await expect(eq).toContainText('=-18');
  await board.getByRole('button', { name: '0.01', exact: true }).click();
  const prior = await eq.textContent();
  await page.locator('[data-language-switch]').click();
  await expect(board.locator('.knob-box b')).toHaveText(['−1', '−3', '9']);
  await expect(eq).toHaveText(prior!);
  await expect(board.locator('.probe-results b').last()).toHaveText('0.09');
  await expect(board.locator('.chain-compare p')).toContainText('高度 9，斜率 −18');
});
test('Show, copy, and dismiss an authored derivation without copying the rendered MathML text', async ({
  page,
  context,
}) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await open(page, 'chain-rule');
  const sheet = page.locator('.equation-paper').nth(3);
  const tex = await sheet.locator('annotation').textContent();
  expect(tex).toContain(String.raw`\frac{dy}{du}`);
  const btn = sheet.getByRole('button', { name: /Show LaTeX/ });
  await btn.press('Enter');
  await expect(sheet.locator('.equation-source code')).toHaveText(tex!);
  await sheet.getByRole('button', { name: 'Copy LaTeX' }).click();
  await expect(sheet.locator('.equation-copy')).toHaveText('Copied');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(tex);
  await page.keyboard.press('Escape');
  await expect(sheet.locator('.equation-source')).toBeHidden();
  await expect(btn).toBeFocused();
});
test('Narrow answer code and long formulas stay inside the lesson when all details are open', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 830 });
  await open(page, 'many-knobs', 'zh');
  await page
    .locator('.lesson details')
    .evaluateAll((els) => els.forEach((el) => ((el as HTMLDetailsElement).open = true)));
  await page.locator('.equation-toggle').first().click();
  await expect(page.locator('.equation-source:visible code')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await expect(page.locator('pre.astro-code').first()).toHaveCSS('overflow-x', 'auto');
});
test('An edited matrix produces a real row, column and updated equation', async ({ page }) => {
  const board = await open(page, 'matrices');
  const source = board.locator('.lesson-math-read annotation');
  await expect(source).toContainText(String.raw`\begin{bmatrix}5&1\end{bmatrix}`);
  await expect(source).toContainText('=13');
  await board.locator('input[type=number]').first().fill('-9');
  await expect(source).toContainText('=-15');
  await expect(board.locator('.katex-error')).toHaveCount(0);
});
test('Prerendered formulas survive without JavaScript and controls are added only when they work', async ({
  browser,
  baseURL,
}) => {
  const context = await browser.newContext({ javaScriptEnabled: false, baseURL });
  try {
    const page = await context.newPage();
    await page.goto('/en/learn/chain-rule/');
    await expect(page.locator('.lesson > .katex-display')).toHaveCount(7);
    await expect(page.locator('.lesson > .katex-display math annotation').nth(3)).toContainText(
      String.raw`\frac{dy}{dx}`,
    );
    await expect(page.locator('.equation-toggle')).toHaveCount(0);
  } finally {
    await context.close();
  }
});

test('Every reverse arrow has its own local factor, even across a sign change', async ({
  page,
}) => {
  const board = await open(page, 'backprop');
  const tick = board.locator('.bp-ticks button');
  const proof = board.locator('.bp-math annotation');
  for (const [i, answer] of [
    String.raw`L=(24-20)^2=16`,
    '2(24-20)=8',
    String.raw`8\cdot6=48`,
    String.raw`8\cdot4=32`,
    String.raw`32\cdot2=64`,
  ].entries()) {
    await tick.nth(i).click();
    await expect(proof.last()).toHaveText(answer);
  }
  await board.getByLabel('Weight w1').fill('1');
  await expect(proof.first()).toHaveText(
    String.raw`\dfrac{\partial L}{\partial w_1}=\dfrac{\partial L}{\partial h}\,x`,
  );
  await expect(proof.last()).toHaveText(String.raw`-96\cdot2=-192`);
  await board.getByLabel('Weight w2').fill('0');
  await expect(proof.last()).toHaveText(String.raw`0\cdot2=0`);
});
test('Each selected dot uses the logarithm of the probability of its own label', async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 860 });
  const board = await open(page, 'training-loop', 'zh');
  const observed = new Set<string>();
  const picker = board.locator('.net-pick select');
  for (let i = 0; i < 120 && observed.size < 2; i++) {
    await picker.selectOption(String(i));
    const y = await board.locator('.point-title span b').first().innerText();
    const formula = board.locator('.point-read annotation').last();
    await expect(formula).toHaveText(
      y === '0' ? String.raw`\ell=-\ln(1-p)` : String.raw`\ell=-\ln p`,
    );
    observed.add(y);
    const overflow = await board
      .locator('.point-read')
      .evaluate((el) => el.scrollWidth - el.clientWidth);
    expect(overflow).toBeLessThan(3);
  }
  expect([...observed].sort()).toEqual(['0', '1']);
});
test('Nine image products collapse to the selected three row totals', async ({ page }) => {
  const demo = await open(page, 'images');
  const paper = demo.locator('.conv-demo .knob-score annotation');
  await expect(paper).toHaveText('Y_{0,1}=1+1+1');
  await demo.locator('.conv-demo figure:nth-child(3) button').nth(15).press('Enter');
  await expect(paper).toHaveText('Y_{3,3}=0+0+0');
  await demo.getByRole('button', { name: 'Count bright squares' }).press('Enter');
  await expect(paper).toHaveText('Y_{3,3}=3+3+3');
});
