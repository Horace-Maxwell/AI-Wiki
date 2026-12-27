import { expect, test, type Page } from '@playwright/test';
import { practiceCoach } from '../../src/data/practice-coach';

async function open(page: Page, id: string, locale = 'en') {
  await page.goto(`/${locale}/learn/${id}/#practice`);
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  await expect(page.locator('.lesson fieldset.activity-controls:disabled')).toHaveCount(0);
  const bench = page.locator('.practice-guide');
  await expect(bench).toBeVisible();
  return bench;
}
const saved = (page: Page) =>
  page.evaluate(() => JSON.parse(localStorage.getItem('aiwiki.learning.v1') ?? '{}'));

test('give a partial clue, try a separate program, restore the draft, then check the learner’s output', async ({
  page,
}) => {
  test.slow();
  const panel = await open(page, 'backprop');
  const own =
    'x, target = 2, 20\nw1, w2 = 2, 5\nh = w1*x\nout = w2*h\nprint(h,out,(out-target)**2)';
  const editor = panel.locator('textarea');
  await editor.fill(own);
  await editor.press('Control+Enter');
  await expect(panel.locator('.bench-answer')).toContainText('first 3 values match', {
    timeout: 65000,
  });
  expect((await saved(page)).outputs).toEqual({ backprop: false });
  await panel.getByRole('button', { name: 'Next hint' }).click();
  await expect(panel.locator('.bench-clue p')).toHaveText(practiceCoach.backprop!.en.hints[1]);
  await panel.getByRole('button', { name: 'Try the solution' }).click();
  await expect(editor).toHaveValue(/slope_w1/);
  await editor.press('Meta+Enter');
  await expect(panel.locator('[data-outcome=match]')).toContainText('target from 20 to 19');
  expect((await saved(page)).outputs).toEqual({ backprop: false });
  await editor.fill('print(42)');
  await panel.getByRole('button', { name: 'Back to my code' }).click();
  await expect(editor).toHaveValue(own);
  await page.reload();
  await expect(editor).toHaveValue(own);
  await editor.fill(own + '\ns = 2*(out-target)\nprint(s,s*h,s*w2,s*w2*x)');
  await editor.press('Control+Enter');
  await expect(panel.locator('[data-outcome=match]')).toBeVisible({ timeout: 65000 });
  const results = await saved(page);
  expect(results.outputs).toEqual({ backprop: true });
  expect(results.quizzes).toEqual({});
  expect(results.lessons).toEqual([]);
  await page.goto('/en/learning/');
  await expect(
    page.getByRole('link', { name: /Lesson programs with matching output/ }),
  ).toContainText('1 / 44');
});
test('changed inputs, syntax errors, reset and missing storage still give useful feedback', async ({
  page,
}) => {
  test.slow();
  await page.addInitScript(() => {
    for (const key of ['localStorage', 'sessionStorage'])
      Object.defineProperty(window, key, {
        configurable: true,
        get() {
          throw new Error('blocked');
        },
      });
  });
  const bench = await open(page, 'first-code', 'zh');
  const input = bench.locator('textarea');
  const check = bench.locator('.bench-answer');
  await input.fill('print(5*84)');
  await input.press('Control+Enter');
  await expect(check).toContainText('420', { timeout: 65000 });
  await expect(check).toContainText('504');
  await expect(check).toContainText('无法保存');
  await input.fill('print(');
  await input.press('Control+Enter');
  await expect(check).toHaveAttribute('data-outcome', 'error');
  await expect(bench.locator('.is-error')).toContainText('SyntaxError');
  await bench.getByRole('button', { name: '恢复原来的代码' }).click();
  await expect(bench.locator('.bench-answer[data-outcome]')).toHaveCount(0);
  await input.fill('print(6*84)');
  await input.press('Control+Enter');
  await expect(check).toContainText('本例输出一致');
});
test('the example tab shows the actual program and numpy output while the study record stays empty', async ({
  page,
}) => {
  test.slow();
  const bench = await open(page, 'sampling', 'zh');
  await bench.getByRole('button', { name: '试跑参考解法' }).click();
  await bench.getByRole('button', { name: '运行', exact: true }).click();
  await expect(bench.locator('[data-outcome=match]')).toContainText('因果遮罩', { timeout: 65000 });
  expect((await saved(page)).outputs).toBeUndefined();
});
test('exercise previews are readable in both languages, on both sides of the column breakpoint', async ({
  page,
}) => {
  test.setTimeout(180000);
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  for (const [id, info] of Object.entries(practiceCoach)) {
    const lang = Object.keys(practiceCoach).indexOf(id) % 2 ? 'en' : 'zh';
    const bench = await open(page, id, lang);
    await bench.getByRole('button', { name: lang === 'en' ? 'Next hint' : '再看一条提示' }).click();
    await expect(bench.locator('.bench-clue p')).toHaveText(info[lang].hints[1]);
    await page.evaluate(() => document.fonts.ready);
    for (const width of [320, 768, 1536]) {
      await page.setViewportSize({ width, height: 900 });
      const bad = await bench.evaluate((el) => {
        const found = [];
        if (document.documentElement.scrollWidth > innerWidth) found.push('window');
        for (const node of el.querySelectorAll<HTMLElement>(
          '.bench-clue, .bench-answer,.clue-chain span,.clue-chain b,button,.pycell-bar,.bench-body',
        ))
          if (node.scrollWidth > node.clientWidth + 2) found.push(node.className || node.tagName);
        return found;
      });
      if (bad.length) errors.push([id, width, ...bad].join(' '));
    }
  }
  expect(errors).toEqual([]);
});
