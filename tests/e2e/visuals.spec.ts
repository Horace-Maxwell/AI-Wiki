import { expect, test, type Page } from '@playwright/test';
const view = async (page: Page, route: string, width = 1280) => {
  await page.setViewportSize({ width, height: 920 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto(route);
  await expect(page.locator('.anim-box').first()).toBeVisible();
};
async function aligned(page: Page) {
  await expect
    .poll(() =>
      page.locator('.mask-demo').evaluate((graph) => {
        const cards = [...graph.querySelectorAll('.mask-words>div')].map((n) =>
          n.getBoundingClientRect(),
        );
        const bars = [...graph.querySelectorAll('.mask-bars>div')].map((n) =>
          n.getBoundingClientRect(),
        );
        const labels = [...graph.querySelectorAll('.mask-axis span')].map((n) =>
          n.getBoundingClientRect(),
        );
        return (
          cards.length === 3 &&
          cards.every(
            (r, i) =>
              Math.abs(r.left + r.width / 2 - (bars[i].left + bars[i].width / 2)) < 1 &&
              r.bottom < bars[i].top,
          ) &&
          labels.every((r) => r.height < 24 && r.left >= 0)
        );
      }),
    )
    .toBe(true);
}
test('visual library identifies a step by topic, opens specific frames and shares the same experiment in Chinese', async ({
  page,
}) => {
  await view(page, '/en/visuals/?scene=backpropagation&step=3');
  const nth = (n: number) => page.locator('.visual-script button').nth(n - 1);
  await expect(nth(3)).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('.fork-math')).toContainText('14');
  await expect(nth(3)).toBeEnabled();
  await nth(3).press('ArrowDown');
  await expect(nth(4)).toBeFocused();
  await expect(page).toHaveURL(/step=4/);
  await expect(page.locator('.fork-quotient')).toContainText('10.1404');
  await page.getByRole('button', { name: 'Change w and x' }).click();
  await page.getByRole('button', { name: 'Make the paths cancel' }).click();
  await expect(page.locator('.fork-inputs output')).toContainText('cancel exactly');
  await expect(page.locator('.fork-inputs output')).toContainText('−9');
  await expect(page).toHaveURL(/try=-0.5%2C3/);
  await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', { value: undefined }));
  await page.getByRole('button', { name: 'Share settings' }).click();
  await expect(page.locator('.manual-link')).toHaveValue(
    /scene=backpropagation-1&step=4&try=-0.5%2C3$/,
  );
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.fork-inputs output')).toContainText('两路刚好抵消');
  await expect(page.locator('.fork-inputs input').first()).toHaveValue('-0.5');
  await nth(1).click();
  await expect(page).not.toHaveURL(/try=/);
  await expect(page.locator('.fork-inputs')).toBeHidden();
  await expect(page.locator('.anim-count')).toHaveText('1 / 4');
  await page.getByRole('button', { name: '下一个图解' }).click();
  await expect(page.locator('.mask-demo')).toBeVisible();
  await page.goBack();
  await expect(page.locator('.fork-demo')).toBeVisible();
});
test('the attention cards stay over their own bars across the library, reader and enlarged player', async ({
  page,
}) => {
  for (const [route, width] of [
    ['/zh/visuals/?scene=transformer&step=3', 1152],
    ['/en/wiki/transformer/', 320],
  ] as const) {
    await view(page, route, width);
    await aligned(page);
    await page.locator('.anim-expand').first().click();
    await aligned(page);
    await page.keyboard.press('Escape');
    await aligned(page);
  }
});
test('mask settings survive sharing and the guide can be resumed without a stale label', async ({
  page,
}) => {
  await view(page, '/en/visuals/?scene=transformer&step=5&try=2,-3,0', 390);
  await expect(page.locator('.mask-equation strong')).toHaveText('[1.436, −1.588]');
  await page.locator('.mask-inputs input[type=checkbox]').check();
  await expect(page).toHaveURL(/try=2%2C-3%2C1/);
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.mask-equation strong')).toHaveText('[1.000, 0.000]');
  await page.locator('.mask-try').click();
  await expect(page).not.toHaveURL(/try=/);
  await expect(page.locator('.mask-equation strong')).toHaveText('[1.00, 0.00]');
  await expect(page.locator('.visual-script button').nth(4)).toHaveAttribute(
    'aria-pressed',
    'true',
  );
});
test('four-way camera, drag, caption steps and fit on a narrow screen', async ({ page }) => {
  await view(page, '/en/visuals/?scene=matrix-multiplication-1&step=4', 320);
  const stage = page.locator('.anim-stage>.anim-svg');
  const camera = () =>
    stage.evaluate((el) => {
      const { x, y, width, height } = (el as SVGSVGElement).viewBox.baseVal;
      return { x, y, width, height };
    });
  const full = await camera();
  await page.locator('.anim-expand').click();
  const panel = page.locator('.anim-modal[open]');
  const plus = panel.getByRole('button', { name: 'Zoom in' });
  await plus.click();
  await plus.click();
  expect((await camera()).width).toBeCloseTo(full.width / 2, 6);
  const centered = await camera();
  await panel.getByRole('button', { name: 'Pan left' }).click();
  expect((await camera()).x).toBeLessThan(centered.x);
  await panel.getByRole('button', { name: 'Pan left' }).press('ArrowDown');
  const below = await camera();
  expect(below.y).toBeGreaterThan(centered.y);
  await expect(panel.locator('.anim-count')).toHaveText('4 / 6');
  const r = (await stage.boundingBox())!;
  const left = r.x + r.width / 2,
    top = r.y + r.height / 2;
  await page.mouse.move(left, top);
  await page.mouse.down();
  await page.mouse.move(left - 30, top + 25, { steps: 6 });
  await page.mouse.up();
  expect((await camera()).x).toBeGreaterThan(below.x);
  expect((await camera()).y).toBeLessThan(below.y);
  const after = await camera();
  await panel.locator('.anim-box').press('ArrowRight');
  await expect(panel.locator('.anim-count')).toHaveText('5 / 6');
  expect(await camera()).toEqual(after);
  await panel.getByRole('button', { name: /Fit diagram/ }).click();
  expect(await camera()).toEqual(full);
  expect(await panel.evaluate((el) => el.scrollWidth <= el.clientWidth + 1)).toBe(true);
  await plus.click();
  await page.keyboard.press('Escape');
  await expect(page.locator('.anim-expand')).toBeFocused();
  expect(await camera()).toEqual(full);
});
test('library stays usable if the index fails or a diagram has to be retried', async ({ page }) => {
  const src = '**/en/visual-index.json',
    scene = '**/anim/backpropagation/*.json';
  await page.route(src, (r) => r.abort());
  await page.goto('/en/visuals/');
  await expect(page.locator('.visual-message')).toContainText('Index unavailable');
  await expect(page.locator('.visual-focus img')).toBeVisible();
  await expect(page.locator('.visual-buttons a')).toHaveAttribute(
    'href',
    '/en/wiki/backpropagation/#diagram',
  );
  await page.unroute(src);
  await page.route(scene, (r) => r.abort());
  await page.locator('.visual-message button').click();
  await expect(page.getByRole('button', { name: 'Retry loading steps' })).toBeVisible();
  await page.unroute(scene);
  await page.getByRole('button', { name: 'Retry loading steps' }).click();
  await expect(page.locator('.visual-script li')).toHaveCount(4);
  await page.getByRole('button', { name: 'Close preview' }).click();
  await expect(page.locator('.anim-modal')).toHaveCount(0);
  await page.reload();
  await expect(page.locator('.visual-filters input').first()).toBeEnabled();
  await expect(page.locator('.visual-focus')).toHaveCount(0);
});
test('untrusted frame and manual parameters fall back to an ordinary lesson', async ({ page }) => {
  await view(page, '/en/visuals/?scene=backpropagation&step=300&try=500,6', 380);
  await expect(page.locator('.anim-count')).toHaveText('1 / 4');
  await expect(page.locator('.fork-inputs')).toBeHidden();
  await expect(page.locator('.fork-mobile')).toBeVisible();
  await page.locator('.visual-script button').nth(2).click();
  await page.locator('.fork-try').click();
  for (const [i, v] of [
    [0, '-1.5'],
    [1, '-2.5'],
  ] as const)
    await page.locator('.fork-inputs input').nth(i).fill(v);
  await expect(page.locator('.fork-inputs output')).toContainText('−26.25');
  await page.locator('.fork-inputs input').nth(1).fill('0');
  await expect(page.locator('.fork-inputs output')).toContainText('no effect');
});

test('article and visual library carry a guided stop and active experiment both ways', async ({
  page,
}) => {
  await view(page, '/en/visuals/?scene=backpropagation&step=2&try=-0.5,3');
  await page.getByRole('link', { name: 'Read article' }).click();
  await expect(page.locator('#diagram .anim-count')).toHaveText('2 / 4');
  await expect(page.locator('#diagram .fork-inputs output')).toContainText('cancel exactly');
  await page.locator('#diagram .fork-inputs input').last().fill('1');
  await page.locator('.reading-tools .library-route').click();
  await expect(page.locator('.anim-count')).toHaveText('2 / 4');
  await expect(page.locator('.fork-inputs input').last()).toHaveValue('1');
  await expect(page.locator('.fork-inputs output')).toContainText('Together they give 2');
  await page.goto('/en/visuals/?scene=matrix-multiplication-2&step=3');
  await page.getByRole('link', { name: 'Read article' }).click();
  await expect(page.locator('#diagram-2 .anim-count')).toHaveText(/^3 /);
  await expect(page.locator('#diagram .anim-count')).toHaveText(/^1 /);
});
test('motion starts once when visible, responds to speed, and stops on reduced motion', async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.goto('/en/visuals/');
  const play = page.locator('.anim-play');
  await expect(play).toHaveAttribute('aria-label', 'Pause');
  await page.locator('.anim-speed').selectOption('2');
  await expect(page.locator('.anim-count')).toHaveText('2 / 4', { timeout: 6500 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await expect(play).toHaveAttribute('aria-label', 'Play');
  await page.locator('.anim-box').press('ArrowRight');
  await expect(page.locator('.anim-count')).toHaveText('3 / 4');
  expect(
    await page
      .locator('.fork-demo')
      .evaluate(
        (el) => el.getAnimations({ subtree: true }).filter((a) => a.playState === 'running').length,
      ),
  ).toBe(0);
});
