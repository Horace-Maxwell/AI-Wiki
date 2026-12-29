import { test, expect } from '@playwright/test';
import { evidenceChecks } from '../../src/data/paper-evidence';
import { claimFor } from '../../src/lib/paper-claim';
import { progressKey } from '../../src/lib/progress';

for (const [locale, id, width] of [
  ['en', 'attention-all-you-need', 1360],
  ['zh', 'efficient-memory-management-large-language', 390],
  ['en', 'outrageously-large-neural-networks', 320],
  ['zh', 'computable-numbers-application-entscheidungsproblem', 768],
] as const) {
  test(`${locale} · ${id} · judging evidence is independent of prediction and reading`, async ({
    page,
  }) => {
    const q = claimFor(id, evidenceChecks[id]!, locale);
    await page.setViewportSize({ width, height: 920 });
    await page.goto(`/${locale}/papers/${id}/#claim-check`);
    const box = page.locator('#claim-check');
    const choices = box.getByRole('radio');
    const prior = await page.evaluate((k) => localStorage.getItem(k), progressKey);
    await expect(choices).toHaveCount(2);
    for (let i = 0; i < 2; i++)
      await expect(choices.nth(i)).toHaveAccessibleName((i ? 'B ' : 'A ') + q.choices[i]);
    await choices.nth(1 - q.target).press('Space');
    await expect(box.locator('[data-verdict]')).toHaveText(q.miss);
    await expect(box.locator('details div')).toContainText(q.reason);
    await page.keyboard.press(q.target ? 'ArrowRight' : 'ArrowLeft');
    await expect(box.locator('[data-verdict]')).toHaveText(q.correct);
    await expect(choices.nth(q.target)).toBeChecked();
    expect(await box.evaluate((e) => e.scrollWidth - e.clientWidth)).toBeLessThanOrEqual(1);
    await page.keyboard.press('Escape');
    await expect(box.locator('summary')).toBeFocused();
    await box.locator('[data-rethink]').press('Enter');
    await expect(choices.nth(0)).toBeFocused();
    await expect(box.locator('input:checked')).toHaveCount(0);
    await expect(box.locator('[data-verdict]')).toBeEmpty();
    await box.locator('summary').press('Enter');
    await expect(box.locator('details div')).toContainText(q.reason);
    expect(await page.evaluate((k) => localStorage.getItem(k), progressKey)).toBe(prior);
    await page.locator('[data-language-switch]').click();
    const other = locale === 'en' ? 'zh' : 'en';
    await expect(page).toHaveURL(`/${other}/papers/${id}/#claim-check`);
    await expect(box.locator('label span')).toHaveText(
      claimFor(id, evidenceChecks[id]!, other).choices.map((s, i) => (i ? 'B ' : 'A ') + s),
    );
  });
}
test('claim and reasoning can be read without client scripts', async ({ browser, baseURL }) => {
  const p = await browser.newPage({ javaScriptEnabled: false, baseURL });
  try {
    await p.goto('/en/papers/switch-transformers/#claim-check');
    const box = p.locator('#claim-check');
    await expect(box.locator('label')).toHaveCount(2);
    await box.locator('summary').press('Enter');
    await expect(box.locator('details div')).toContainText(
      evidenceChecks['switch-transformers']!.why.en,
    );
    await expect(box.locator('button')).toBeHidden();
  } finally {
    await p.close();
  }
});
