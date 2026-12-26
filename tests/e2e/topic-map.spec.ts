import { test, expect, type Page } from '@playwright/test';

const open = async (page: Page, locale = 'en', id = 'transformer') => {
  await page.goto(`/${locale}/graph/?topic=${id}`);
  await expect(page.locator('#graph-topic')).toBeEnabled();
  await expect(page.locator('#graph-topic')).toHaveValue(id);
  await page.evaluate(() => document.fonts.ready);
};
test('map pages, restores navigation, and explains the historical source separately', async ({
  page,
}) => {
  await open(page);
  const nodes = page.locator('.map-node');
  const next = page.locator('[data-side=after]');
  await expect(nodes).toHaveCount(9);
  await expect(page.locator('.map-node[data-topic=attention]')).toHaveCount(1);
  await expect(page.locator('.map-history a')).toHaveAttribute(
    'href',
    'https://arxiv.org/abs/1706.03762',
  );
  const collected = new Set<string>();
  for (let i = 0; i < 3; i++) {
    for (const id of await next
      .locator('.map-node')
      .evaluateAll((rows) => rows.map((r) => r.getAttribute('data-topic')!)))
      collected.add(id);
    await next.locator('.map-pages button').last().click();
  }
  expect(collected.size).toBe(9);
  await page.locator('[data-topic=softmax]').click();
  await expect(page.locator('#graph-topic')).toHaveValue('softmax');
  await expect(page.locator('#picked-title')).toBeFocused();
  await expect(page.locator('.map-history')).toHaveCount(0);
  await page.locator('[data-topic=chain-rule]').click();
  await expect(page).toHaveURL(/topic=chain-rule$/);
  await page.getByRole('button', { name: 'Back', exact: true }).click();
  await expect(page).toHaveURL(/topic=softmax$/);
  await page.getByRole('button', { name: 'Forward', exact: true }).click();
  await expect(page).toHaveURL(/topic=chain-rule$/);
  await page.goBack();
  await expect(page.locator('#graph-topic')).toHaveValue('softmax');
  await page.goForward();
  await expect(page.locator('#graph-topic')).toHaveValue('chain-rule');
  await expect(page.locator('.map-example a').first()).toHaveAttribute(
    'href',
    '/en/visuals/?scene=chain-rule-1',
  );
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('#graph-topic')).toHaveValue('chain-rule');
  await expect(page.locator('#picked-title')).toHaveText(/链式/);
});
for (const lang of ['en', 'zh']) {
  test('map search and article math stay in context, ' + lang, async ({ page }) => {
    await page.emulateMedia({
      colorScheme: lang === 'zh' ? 'dark' : 'light',
      reducedMotion: 'reduce',
    });
    await page.setViewportSize({ width: 390, height: 880 });
    await open(page, lang, 'ai-origins');
    await expect(page.locator('.map-equation')).toHaveCount(0);
    const input = page.locator('.map-search input');
    await input.fill('does_not_exist_7342');
    await expect(page.locator('.map-matches [role=status]')).toBeVisible();
    await input.press('Escape');
    await expect(page.locator('.map-matches')).toBeHidden();
    await input.fill('ＧＱＡ');
    await input.press('Enter');
    await expect(page.locator('#graph-topic')).toHaveValue('grouped-query-attention');
    await input.fill('矩阵乘法');
    await page.locator('.map-matches [role=option]').first().click();
    await expect(page.locator('#graph-topic')).toHaveValue('matrix-multiplication');
    await page.locator('#graph-topic').selectOption('transformer');
    await expect(page.locator('.map-equation')).toBeVisible();
    const tex = await page.locator('.map-equation annotation').textContent();
    await page.locator('.map-actions a').last().click();
    await expect(page).toHaveURL(/wiki\/transformer\/#equation-1$/);
    await expect(page.locator('#equation-1')).toBeInViewport();
    await expect(page.locator('#equation-1 annotation')).toHaveText(tex!);
  });
}
test('large neighborhoods and a narrow viewport keep the whole formula accessible', async ({
  page,
}) => {
  await open(page, 'en', 'expectation-variance');
  await expect(page.locator('.branch-after .map-pages span')).toContainText('/ 18');
  for (const id of [
    'expectation-variance',
    'transformer',
    'reinforcement-learning',
    'multihead-attention',
    'ai-origins',
    'attention',
  ]) {
    await page.locator('#graph-topic').selectOption(id);
    for (const width of [1500, 1060, 870, 800, 590, 390, 320]) {
      await page.setViewportSize({ width, height: 870 });
      expect(
        await page.evaluate(() => {
          const container = document.querySelector('.map-board')!;
          const root = container.getBoundingClientRect();
          return (
            document.documentElement.scrollWidth <= innerWidth &&
            // The junction dots deliberately bridge the edge of the center. Check
            // the board and all content boxes, including the math viewport.
            container.scrollWidth <= container.clientWidth + 1 &&
            [...container.querySelectorAll('.map-node,.map-center > *')].every((n) => {
              const b = n.getBoundingClientRect();
              return (
                b.left >= root.left &&
                b.right <= root.right + 1 &&
                (n.classList.contains('map-equation') || n.scrollWidth <= n.clientWidth + 2)
              );
            })
          );
        }),
        id + ' at ' + width,
      ).toBe(true);
    }
  }
  await page.locator('#graph-topic').selectOption('transformer');
  await expect(page.locator('.map-equation')).toHaveAttribute('tabindex', '0');
  await page.locator('.map-equation').press('ArrowRight');
  await expect
    .poll(() => page.locator('.map-equation').evaluate((n) => n.scrollLeft))
    .toBeGreaterThan(0);
});
