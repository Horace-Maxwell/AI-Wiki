import { test, expect, type Page } from '@playwright/test';
import runnable from '../../src/data/runnable.json' with { type: 'json' };
import { volumes } from '../../src/data/volumes';
import { subjects } from '../../src/lib/subject-families';

async function go(page: Page, path: string, width = 1440) {
  await page.setViewportSize({ width, height: 940 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto(path);
  await expect(page.locator('.atlas-ready')).toBeVisible();
}
async function fits(page: Page) {
  expect(
    await page.evaluate(
      () =>
        innerWidth >= document.documentElement.scrollWidth &&
        [
          ...document.querySelectorAll(
            '.atlas-preview,.atlas-pop,.atlas-actions,.atlas-intro,.atlas-preview .anim-stage,.atlas-row-tools',
          ),
        ].every((el) => el.scrollWidth <= el.clientWidth + 1),
    ),
  ).toBe(true);
}
test('all 24 original volume links, subject filters, exact match and legacy groups', async ({
  page,
}) => {
  await go(page, '/zh/catalogue/?group=0');
  await expect(page.locator('#filter-count')).toHaveText('75 个主题');
  for (const v of volumes) {
    await page.locator('#filter-volume').selectOption(v.id);
    await expect(page.locator('.volume-section:visible')).toHaveCount(1);
    await expect(page.locator('.topic-item:visible')).toHaveCount(v.target);
    await expect(page.locator('.volume-section:visible')).toHaveAttribute('data-volume', v.id);
  }
  for (const s of subjects) {
    await page.locator(`.atlas-rail [data-subject="${s.id}"]`).click();
    const count = volumes.filter((v) => s.volumes.includes(v.id)).reduce((a, v) => a + v.target, 0);
    await expect(page.locator('#filter-count')).toHaveText(count + ' 个主题');
  }
  await page.locator('.atlas-home').click();
  await page.locator('#filter-query').fill('backpropagation');
  await expect(page.locator('.atlas-preview h2')).toHaveText('反向传播');
  await page.locator('#atlas-kind').selectOption('concept');
  await expect(page.locator('.topic-item#backpropagation')).toBeVisible();
  await page.locator('#atlas-level').selectOption('intermediate');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('#filter-query')).toHaveValue('backpropagation');
  await expect(page.locator('#atlas-level')).toHaveValue('intermediate');
  await expect(page.locator('#atlas-kind')).toHaveValue('concept');
  await page.locator('#filter-query').fill('no-such-topic-999');
  await expect(page.locator('#filter-empty')).toBeVisible();
  await expect(page.locator('.atlas-preview')).toBeHidden();
  await page.locator('#filter-empty button').click();
  await expect(page.locator('#filter-count')).toHaveText('1,000 topics');
  await expect(page.locator('#filter-query')).toBeFocused();
  await page.locator('[data-shelf=code]').click();
  const ids = Object.keys(runnable).sort();
  await expect(page.locator('#filter-count')).toHaveText(`${ids.length} topics`);
  const shown = await page.locator('.topic-item:not([hidden])').evaluateAll((rows) =>
    rows.map((row) => row.id).sort(),
  );
  expect(shown).toEqual(ids);
  await fits(page);
});
test('save without marking read and keep saved articles synced with a second tab', async ({
  page,
  context,
}) => {
  await go(page, '/en/catalogue/?volume=math');
  const other = await context.newPage();
  await go(other, '/zh/catalogue/?shelf=saved');
  const button = page.locator('#svd .atlas-save');
  await button.click();
  await expect(button).toHaveAttribute('aria-pressed', 'true');
  await expect(other.locator('.topic-item:visible')).toHaveCount(1);
  await expect(other.locator('#svd')).toBeVisible();
  const result = await page.evaluate(() => JSON.parse(localStorage.getItem('aiwiki.learning.v1')!));
  expect(result.bookmarks).toEqual(['svd']);
  expect(result.read).toEqual([]);
  await other.locator('#svd .atlas-save').click();
  await expect(other.locator('#filter-empty')).toBeVisible();
  await expect(button).toHaveAttribute('aria-pressed', 'false');
  await other.close();
  await page.locator('#svd h3 a').click();
  await page.locator('.article-actions button').nth(2).click();
  await page.goto('/en/catalogue/?shelf=read');
  await expect(page.locator('.topic-item:visible')).toHaveCount(1);
  await expect(page.locator('#svd .atlas-seen')).toBeVisible();
  await page.locator('[data-shelf=unread]').click();
  await expect(page.locator('#svd')).toBeHidden();
});
test('play a branch, carry an intervention to the translation, and reopen it in the lab', async ({
  page,
}) => {
  await go(page, '/en/catalogue/?q=backpropagation');
  await expect(page.locator('.atlas-preview .anim-play')).toHaveAttribute('aria-label', 'Play');
  await page.locator('#backpropagation .atlas-open').click();
  await expect(page.locator('.atlas-preview .anim-play')).toHaveAttribute('aria-label', 'Pause');
  await page.locator('.atlas-preview .anim-play').click();
  await page.locator('.atlas-preview .anim-dot').nth(2).click();
  await page.locator('.atlas-preview .fork-try').click();
  await page.getByRole('button', { name: 'Make the paths cancel' }).click();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.atlas-preview .anim-count')).toHaveText('3 / 4');
  await expect(page.locator('.atlas-preview .fork-inputs output')).toContainText('两路刚好抵消');
  await page.locator('.atlas-read [data-scene]').click();
  await expect(page.locator('.visual-focus .fork-inputs output')).toContainText('两路刚好抵消');
  await page.locator('.visual-focus .fork-try').click();
  await expect(page.locator('.fork-math')).toContainText('14');
});
test('on a phone a static deep link scrolls to its title, nested dialogs restore focus', async ({
  page,
}) => {
  for (const w of [320, 390, 768, 1024]) {
    await go(page, '/en/catalogue/?volume=math#matrix-multiplication', w);
    await expect(page.locator('.atlas-pop')).not.toBeVisible();
    const btn = page.locator('#matrix-multiplication .atlas-show');
    await btn.click();
    const modal = page.locator('.atlas-pop[open]');
    await expect(modal.locator('.anim-count')).toHaveText('1 / 6');
    await modal.locator('.anim-expand').click();
    await expect(page.locator('.anim-modal')).toBeVisible();
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Escape');
    await expect(modal.locator('.anim-expand')).toBeFocused();
    await expect(modal.locator('.anim-count')).toHaveText('2 / 6');
    await fits(page);
    await page.keyboard.press('Escape');
    await expect(btn).toBeFocused();
    await expect(page.locator('.anim-modal')).toHaveCount(0);
  }
});
test('catalogue works without local storage or a volume JSON, and a failed scene can retry', async ({
  page,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get: () => {
        throw new Error('storage unavailable');
      },
    });
  });
  await page.route('**/catalogue/neural.json', (r) => r.abort());
  const scene = '**/anim/backpropagation/*.json';
  await page.route(scene, (r) => r.abort());
  await go(page, '/en/catalogue/?q=backpropagation');
  await expect(page.locator('.atlas-preview img')).toBeVisible();
  await expect(page.locator('.atlas-copy')).toContainText('Backpropagation');
  await page.locator('#backpropagation .atlas-save').click();
  await expect(page.locator('.atlas-alert')).toContainText('could not save');
  await expect(page.locator('#backpropagation .atlas-save')).toHaveAttribute(
    'aria-pressed',
    'false',
  );
  await page.unroute(scene);
  await page.getByRole('button', { name: 'Retry loading steps' }).click();
  await expect(page.locator('.atlas-preview .fork-demo')).toBeVisible();
  await expect(page.locator('.atlas-read [data-article]')).toHaveAttribute(
    'href',
    /wiki\/backpropagation\/$/,
  );
  await fits(page);
});
test('the complete static reading list survives with scripts disabled', async ({ browser }) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 340, height: 800 },
  });
  const page = await context.newPage();
  await page.goto('/en/catalogue/');
  await expect(page.locator('.topic-item h3 a')).toHaveCount(1000);
  await expect(page.locator('#transformer p')).not.toBeEmpty();
  await expect(page.locator('.atlas-show').first()).not.toBeVisible();
  await page.locator('#transformer h3 a').click();
  await expect(page.locator('#diagram img')).toBeVisible();
  await context.close();
});
test('keyboard users can collapse volumes and restore focus after browsing', async ({ page }) => {
  await go(page, '/en/catalogue/?volume=neural');
  const row = page.locator('#artificial-neuron .atlas-show');
  const toggle = page.locator('.volume-section:visible .atlas-collapse');
  await toggle.press('Enter');
  await expect(row).not.toBeVisible();
  await toggle.press('Space');
  await row.press('Enter');
  await expect(page.locator('.atlas-preview .anim-box')).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(row).toBeFocused();
  await expect(page.locator('.atlas-preview')).not.toBeVisible();
  await page.locator('#perceptron .atlas-show').click();
  await expect(page.locator('.atlas-preview h2')).toHaveText('The perceptron algorithm');
  await expect(page.locator('.atlas-sample')).toHaveText('For example');
  await expect(page.locator('.atlas-related a[href*="graph"]')).toHaveAttribute(
    'href',
    '/en/graph/?topic=perceptron',
  );
});
