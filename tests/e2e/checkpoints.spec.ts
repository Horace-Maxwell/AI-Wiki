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
  await page.locator('.gpt-hardest button').click();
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
    /^\[1, 4\]/,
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
