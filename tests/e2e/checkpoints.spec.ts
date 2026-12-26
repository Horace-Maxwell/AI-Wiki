import { expect, test, type Page } from '@playwright/test';
const route = async (page: Page, url: string) => {
  await page.goto(url);
  await expect(
    page.locator('astro-island[client="load"][ssr],astro-error-overlay,vite-error-overlay'),
  ).toHaveCount(0);
};
test('a held-out low point plays the prediction at that step without overwriting the live model', async ({
  page,
}) => {
  await route(page, '/en/explainers/train-gpt/');
  await expect(page.locator('.gpt-plot')).toHaveAttribute('data-guide', 'true');
  await page.locator('.guide-switch').click();
  await expect(page.locator('.gpt-plot')).toHaveAttribute('data-guide', 'false');
  await page.locator('.guide-switch').click();
  await page.locator('[data-train]').click();
  await expect(page.locator('[data-best]')).toHaveAttribute('data-best', '20', { timeout: 16000 });
  const target = page.locator('.gpt-training .gpt-words li').first();
  await expect(target).toContainText('96.3%');
  await page.locator('[data-best]').click();
  await expect(target).toContainText('74.4%');
  await expect(page.locator('[data-test-loss]')).toHaveText('0.748');
  await page.getByRole('button', { name: 'Next recorded step' }).click();
  await expect(page.locator('[data-inspected-step]')).toHaveAttribute('data-inspected-step', '21');
  await page.getByRole('button', { name: 'Previous recorded step' }).click();
  await expect(target).toContainText('74.4%');
  await page.getByRole('button', { name: 'First step' }).click();
  await expect(target).toContainText('12.1%');
  await page.getByRole('button', { name: 'Replay training' }).click();
  await expect(page.locator('[data-inspected-step]')).not.toHaveAttribute(
    'data-inspected-step',
    '0',
  );
  await page.getByRole('button', { name: 'Pause replay' }).click();
  await page.getByRole('button', { name: 'Jump to last step' }).click();
  await page.locator('.gpt-hardest summary').click();
  await expect(page.locator('.gpt-hardest')).toContainText('4.057');
  await page.getByRole('button', { name: 'Trace this token in Loss' }).click();
  await expect(page.locator('.gpt-cost [aria-pressed=true]')).toContainText('bus');
  await expect(page.locator('.gpt-cost [aria-pressed=true]')).toContainText('4.057');
  await page.locator('[data-step="train"]').click();
  await expect(page.locator('.gpt-player input')).toHaveValue('40');
  await page.getByRole('button', { name: 'Reset', exact: true }).first().click();
  await expect(page.locator('.gpt-player input')).toBeDisabled();
  await page.locator('.studio-rate select').selectOption('0.1');
  await expect(page.locator('.gpt-plot')).toHaveAttribute('data-guide', 'false');
});
test('one prediction can be followed through data, attention, the output gradient and a draw', async ({
  page,
}) => {
  await route(page, '/en/explainers/train-gpt/?step=data');
  await expect(page.locator('.pair-study p')).toContainText('3 times in training and 1');
  await page.locator('[data-step=tokens]').click();
  await page.locator('.gpt-pairs button').nth(2).click();
  await page.locator('[data-step=attention]').click();
  await expect(page.locator('.weight-words button')).toHaveCount(3);
  await page.locator('.weight-words button').nth(2).click();
  await expect(page.locator('.gpt-heatrow button[aria-pressed=true]')).toHaveAccessibleName(
    /^ball.*ball/,
  );
  await page.locator('[data-step=backprop]').click();
  await page.locator('.credit-detail summary').click();
  await expect(page.locator('.credit-bars button')).toHaveCount(30);
  const sums = page.locator('.credit-sum b');
  await expect(sums.first()).toHaveText((await sums.nth(1).textContent())!);
  await page.locator('.gpt-gradients button[aria-pressed=true]').press('ArrowDown');
  await expect(page.locator('.gpt-gradients button[aria-pressed=true]')).toHaveAccessibleName(
    /^\[1, 3\]/, // This position predicts “rolls”, vocabulary ID 3.
  );
  await page.getByRole('button', { name: /largest absolute/ }).click();
  await expect(sums.first()).toHaveText((await sums.nth(1).textContent())!);
  await page.locator('[data-step=generate]').click();
  await page.locator('.draw-station input').fill('0.5');
  const word = await page.locator('.draw-choice b').innerText();
  await page.locator('.draw-station .main').click();
  await expect(page.locator('.gpt-sentence strong')).toHaveText(word);
});
test('queries, page inspection and copy on write keep the two branches separate', async ({
  page,
}) => {
  await route(page, '/en/explainers/kv-cache/');
  await page.getByRole('button', { name: 'Q8', exact: true }).click();
  await expect(page.locator('.kv-caption')).toContainText('Q8 → K2, V2');
  await expect(page.locator('.kv-schematic [data-chosen=true]')).toHaveAttribute('data-group', '2');
  await page.locator('.kv-slider input').nth(1).fill('2');
  await expect(page.locator('.kv-caption')).toContainText('Q8 → K4, V4');
  await page.locator('[data-step=pages]').click();
  await page.getByRole('button', { name: 'Fork B' }).click();
  await page.getByRole('button', { name: 'B block 2, physical page P9' }).click();
  await expect(page.locator('.page-links')).toContainText('A · block 2');
  await expect(page.locator('.page-links')).toContainText('B · block 2');
  await page.getByRole('button', { name: 'Append to B' }).click();
  await expect(page.locator('.kv-page[data-hot=true]')).toContainText('B7');
  await expect(page.locator('.kv-page[data-shared=true]')).toHaveCount(1);
  await page.getByRole('button', { name: 'Undo page operation' }).click();
  await expect(page.locator('.kv-page[data-shared=true]')).toHaveCount(2);
  await page.getByRole('button', { name: 'Redo page operation' }).click();
  await expect(page.locator('.kv-page[data-hot=true]')).toContainText('B7');
  await page.locator('.page-history input').fill('1');
  await page.getByRole('button', { name: 'Append to A' }).click();
  await expect(page.locator('.kv-page[data-hot=true]')).toContainText('A7');
  await expect(page.locator('.kv-pages')).not.toContainText('B7');
  await expect(page.getByRole('button', { name: 'Redo page operation' })).toBeDisabled();
});
for (const [lang, width, theme] of [
  ['en', 320, 'light'],
  ['zh', 390, 'dark'],
  ['en', 768, 'dark'],
  ['zh', 997, 'light'],
] as const) {
  test(`${lang} · ${width}px · all twelve training and inference steps stay in reach`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 875 });
    await page.emulateMedia({ colorScheme: theme, reducedMotion: 'reduce' });
    for (const [lab, steps] of [
      ['train-gpt', ['data', 'tokens', 'attention', 'loss', 'backprop', 'train', 'generate']],
      ['kv-cache', ['reuse', 'heads', 'pages', 'compress', 'long']],
    ] as const) {
      await route(page, `/${lang}/explainers/${lab}/`);
      for (const id of steps) {
        await page.locator(`[data-step=${id}]`).click();
        if (id === 'backprop') await page.locator('.credit-detail summary').click();
        await expect(page.locator(`[data-step=${id}]`)).toHaveAttribute('aria-pressed', 'true');
        const problems = await page.evaluate(() => {
          const bad = [
            ...document.querySelectorAll<HTMLElement>(
              '.studio-steps button, .studio-tools button, .studio-title h1,.gpt-player,.gpt-legend,.studio-split>aside,.kv-total,.studio-values dd',
            ),
          ]
            .filter((e) => e.offsetWidth > 4 && e.scrollWidth - e.clientWidth > 3)
            .map((e) => e.dataset.step || e.className || e.innerText.slice(0, 25));
          if (document.documentElement.scrollWidth > innerWidth) bad.push('document');
          return bad;
        });
        expect(problems, id).toEqual([]);
      }
    }
  });
}

test('a chosen target keeps the same batch offset through both languages and Adam', async ({
  page,
}) => {
  await route(page, '/en/explainers/train-gpt/?step=data');
  await page.locator('.pair-controls select').selectOption('2');
  const step = (id: string) => page.locator('[data-step=' + id + ']').click();
  const trail = page.locator('.train-chain');
  await step('tokens');
  await expect(trail).toContainText('Train 3');
  await expect(trail).toContainText('Prediction 14 in the batch');
  await page.locator('.gpt-vectors button').nth(1).click();
  await step('attention');
  await page.getByRole('button', { name: 'Head 2' }).click();
  await page.locator('.gpt-heatrow').nth(2).getByRole('button').nth(1).click();
  await expect(trail.locator('.chain-target b')).toHaveText('rolls');
  await expect(page.locator('.gpt-summands button')).toHaveCount(3);
  await expect(page.locator('.gpt-summands [aria-pressed=true] span')).toHaveText('red');
  const alpha = page.locator('.weighted-row annotation').last();
  const chosen = await alpha.textContent();
  await step('loss');
  await expect(page.locator('.gpt-cost [aria-pressed=true]')).toContainText('wheel');
  await page.getByRole('button', { name: 'Follow this token’s gradient' }).click();
  const bar = page.locator('.credit-bars [aria-pressed=true]');
  const cell = page.locator('.gpt-gradients [aria-pressed=true]');
  await expect(page.locator('.credit-detail')).toHaveAttribute('open', '');
  await expect(bar).toHaveAccessibleName(/^13 · rolls · /);
  await expect(cell).toHaveAccessibleName(/^\[1, 3\]/);
  await expect(page.locator('.credit-math annotation').first()).toHaveText(
    String.raw`g_{13}=\dfrac{h(p-y)}{30}`,
  );
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('[data-step=backprop]')).toHaveAttribute('aria-pressed', 'true');
  await expect(trail.locator('.chain-target b')).toHaveText('rolls');
  await expect(cell).toHaveAccessibleName(/^\[1, 3\]/);
  await expect(bar).toHaveAccessibleName(/^13 · rolls · /);
  await step('attention');
  await expect(alpha).toHaveText(chosen!);
  await step('backprop');
  const w = page.locator('.studio-values dd');
  const next = await w.last().textContent();
  await page.locator('[data-single]').click();
  await expect(w.first()).toHaveText(next!);
  await expect(bar).toHaveAccessibleName(/^13 · rolls · /);
});
test('held-out targets stay outside the batch and the zero-temperature draw never divides by zero', async ({
  page,
}) => {
  await route(page, '/en/explainers/train-gpt/?step=loss');
  await page.locator('.gpt-query select').selectOption('6');
  await expect(page.locator('.train-chain')).toHaveAttribute('data-held', 'true');
  await expect(page.getByRole('button', { name: 'Follow this token’s gradient' })).toHaveCount(0);
  await page.locator('[data-step=backprop]').click();
  await expect(page.locator('.gradient-context')).toContainText('nothing to the update');
  await page.getByRole('button', { name: 'Use a training line' }).click();
  await expect(page.locator('.train-chain')).toHaveAttribute('data-held', 'false');
  await page.locator('[data-step=generate]').click();
  await page.locator('.draw-equation summary').click();
  const source = page.locator('.draw-equation annotation');
  await expect(source.first()).toContainText('p_i');
  await page.locator('.studio-slider input').press('Home');
  await expect(source.first()).toContainText(String.raw`\arg\max`);
  await expect(source.last()).toContainText('p_i=1');
  await expect(page.locator('.katex-error')).toHaveCount(0);
});
test('a live TeX source updates, copies and closes with the keyboard', async ({
  page,
  context,
}) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await route(page, '/en/explainers/train-gpt/?step=tokens');
  // The URL selects the tokens stage after the default training view has hydrated.
  const calc = page.locator('.gpt-workspace[data-stage="tokens"] .worked-math').first();
  const reveal = calc.locator('.worked-head button');
  await reveal.press('Enter');
  const current = calc.locator('.worked-source code');
  const a = await current.textContent();
  await page.locator('.gpt-vectors button').nth(3).click();
  await expect(current).not.toHaveText(a!);
  await expect(current).toContainText(String.raw`x_{3,3}=E_{3,3}+P_{3,3}`);
  await calc.getByRole('button', { name: 'Copy LaTeX' }).click();
  await expect
    .poll(() => page.evaluate(() => navigator.clipboard.readText()))
    .toBe(await current.textContent());
  await page.keyboard.press('Escape');
  await expect(reveal).toBeFocused();
  await expect(reveal).toHaveAttribute('aria-expanded', 'false');
});

test('one cached entry survives appending and language handoff without re-tokenizing the sentence', async ({
  page,
}) => {
  await route(page, '/en/explainers/kv-cache/?step=reuse');
  const coords = page.locator('.cache-coordinate select');
  await coords.first().selectOption({ value: '2' });
  await coords.nth(1).selectOption({ value: '3' });
  await coords.last().selectOption({ value: '23' });
  await page.getByRole('button', { name: /Inspect K at position 2,/ }).click();
  const values = page.locator('.kv-proof td');
  const initial = await values.allTextContents();
  expect(initial[0]).toEqual(initial[1]);
  expect(initial[2]).toEqual(initial[3]);
  await page.getByRole('button', { name: 'Append top token' }).click();
  await expect(values).toHaveText(initial);
  await expect(page.locator('[data-gap]')).toHaveText('0');
  const words = await page.locator('.kv-sentence').innerText();
  await page.locator('[data-language-switch]').click();
  await expect(coords.nth(1)).toHaveValue('3');
  await expect(values).toHaveText(initial);
  await expect(page.locator('.kv-sentence')).toHaveText(words);
  await expect(page.locator('.kv-stream button[aria-pressed=true]')).toHaveText(['K2', 'V2']);
  await expect(page.locator('[data-gap]')).toHaveText('0');
  await page.locator('.kv-lab .studio-tools .quiet').click();
  await expect(coords.first()).toHaveValue('0');
});
test('trace a shared token to a physical address, switch language, undo and redo after copying', async ({
  page,
}) => {
  await route(page, '/en/explainers/kv-cache/?step=pages');
  const address = page.locator('.page-address'),
    hot = page.locator('.kv-page [data-located=true]');
  await page.getByRole('button', { name: 'Fork B' }).click();
  await address.getByRole('button', { name: 'B', exact: true }).click();
  await address.getByRole('slider').fill('5');
  await expect(hot).toHaveText('A5');
  await expect(address).toContainText('P9');
  await page.getByRole('button', { name: 'Append to B' }).click();
  await expect(hot).toHaveText('B7');
  await expect(address).toContainText('P16');
  await address.getByRole('slider').fill('5');
  await expect(address).toContainText('P16');
  await expect(hot).toHaveText('A5');
  await page.locator('[data-language-switch]').click();
  await expect(address.getByRole('slider')).toHaveValue('5');
  await expect(hot).toHaveText('A5');
  await expect(address).toContainText('P16');
  await page.locator('.page-history button').first().click();
  await expect(page.locator('.kv-page[data-shared=true]')).toHaveCount(2);
  await page.locator('.page-history button').last().click();
  await expect(hot).toHaveText('B7');
});
test('quantization readout follows the selected scalar, outlier and bit depth', async ({
  page,
}) => {
  await route(page, '/en/explainers/kv-cache/?step=compress');
  const group = page.getByRole('group', { name: 'Compression method' });
  await group.getByRole('button').last().click();
  await page.getByRole('slider', { name: /Inspect row/ }).press('End');
  await page.getByRole('slider', { name: /Largest value/ }).press('End');
  await page.getByRole('button', { name: '8 bit' }).click();
  const rule = page.locator('.kv-lab aside .worked-lines annotation').nth(1);
  await expect(rule).toHaveText(String.raw`x=10,\quad i=255`);
  await page.locator('[data-language-switch]').click();
  await expect(rule).toHaveText(String.raw`x=10,\quad i=255`);
  await expect(page.locator('.quantize-row[data-current=true]')).toHaveAttribute(
    'transform',
    'translate(0 250)',
  );
});
