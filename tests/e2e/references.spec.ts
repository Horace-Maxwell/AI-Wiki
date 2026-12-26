import { test, expect, type Page } from '@playwright/test';
import { timeline } from '../../src/data/timeline';

async function checkPermalink(page: Page, id: string) {
  const button = page.locator(`[data-permalink="${id}"]`);
  const path = await page.evaluate(() => location.origin + location.pathname);
  await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
  await button.click();
  await expect(button).toHaveAttribute('data-copied', '');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(path + '#' + id);
  await page.context().clearPermissions();
  await page.evaluate(() =>
    Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true }),
  );
  await button.click();
  await expect(page.locator('[data-manual-link]')).toHaveValue(path + '#' + id);
  await page.keyboard.press('Escape');
  await expect(button).toBeFocused();
}

for (const lang of ['en', 'zh'] as const) {
  test('timeline retains the evidence and exact order in ' + lang, async ({ page }) => {
    await page.goto(`/${lang}/history/`);
    await expect(page.locator('[data-result]')).toHaveCount(timeline.length);
    const shown = await page
      .locator('.history-entry')
      .evaluateAll((rows) =>
        rows.map((e) => [
          e.id,
          e.querySelector<HTMLElement>('[data-date-precision]')!.dataset.datePrecision,
          e.querySelectorAll('.event-details a').length,
        ]),
      );
    expect(shown).toEqual(timeline.map((e) => [e.id, e.precision, e.sources.length]));
    await page.locator('[name=era]').selectOption('bce');
    const visible = page.locator('.history-entry:visible');
    await expect(visible).toHaveCount(2);
    await page.locator('[data-milestone="transformer"]').click();
    await expect(page).toHaveURL(/\/history\/#transformer$/);
    await expect(page.locator('#transformer')).toBeInViewport();
    await expect(page.locator('.time-step strong')).toHaveText(
      timeline.findIndex((e) => e.id === 'transformer') + 1 + ' / ' + timeline.length,
    );
    await page.goBack();
    await expect(visible).toHaveCount(2);
    await expect(page.locator('[name=era]')).toHaveValue('bce');
    await visible.first().locator('h2 a').click();
    await expect(page.locator('.time-prev')).toHaveAttribute('aria-disabled', 'true');
    await page.locator('.time-next').click();
    await expect(page).toHaveURL(/\?era=bce#aristotle-syllogistic$/);
    await expect(page.locator('.time-next')).toHaveAttribute('aria-disabled', 'true');
    await page.locator('#aristotle-syllogistic summary').click();
    await expect(
      page.locator('#aristotle-syllogistic [data-date-precision="range"]'),
    ).toBeVisible();
    await checkPermalink(page, 'aristotle-syllogistic');
    await page.locator('[data-language-switch]').click();
    await expect(page).toHaveURL(
      new RegExp(
        '/' + (lang === 'zh' ? 'en' : 'zh') + '/history/\\?era=bce#aristotle-syllogistic$',
      ),
    );
    await expect(visible).toHaveCount(2);
    await page.locator('[name=q]').fill('Mamba-3');
    await expect(page.locator('[data-empty]')).toBeVisible();
    await expect(page.locator('.time-step')).toBeHidden();
    await page.locator('[data-empty-reset]').click();
    await expect(page.locator('[name=q]')).toBeFocused();
    await page.locator('[name=q]').fill('MAMBA–3 首版');
    await expect(page.locator('#mamba3-preprint-2026')).toBeVisible();
    await page.reload();
    await expect(page.locator('[name=q]')).toHaveValue('MAMBA–3 首版');
    await page.locator('[name=q]').press('Enter');
    await expect(visible.first().locator('h2 a')).toBeFocused();
    await page.locator('[data-reset]').click();
    await expect(page).toHaveURL(/\/history\/$/);
    await expect(visible).toHaveCount(timeline.length);
  });
}

test('timeline fits between laptop widths and touch controls reach the last stop', async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/en/history/');
  await page.evaluate(() => document.fonts.ready);
  for (const width of [1640, 1410, 1121, 1120, 768, 600, 480, 390, 320]) {
    await page.setViewportSize({ width, height: 960 });
    expect(
      await page.evaluate(() => {
        const first = document.querySelector('.history-entry')!;
        const p = first.querySelector('p')!.getBoundingClientRect();
        const summary = first.querySelector('summary')!.getBoundingClientRect();
        return (
          document.documentElement.scrollWidth <= innerWidth &&
          (p.bottom <= summary.top || p.right <= summary.left - 8)
        );
      }),
      String(width),
    ).toBe(true);
  }
  const last = page.locator('[data-milestone]').last();
  const later = page.getByRole('button', { name: 'Later milestones' });
  for (let i = 0; i < 3; i++) await later.click();
  await expect(later).toBeDisabled();
  await expect(last).toBeInViewport({ ratio: 0.9 });
  await last.click();
  await expect(page.locator('#chatgpt-research-preview-2022')).toBeInViewport();
  await page.locator('.time-up').click();
  await expect(page.locator('.time-step')).toBeHidden();
});
