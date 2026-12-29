import { test, expect, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { progressKey, type Progress } from '../../src/lib/progress';
import papers from '../../src/data/papers.json' with { type: 'json' };
import { predictions } from '../../src/data/paper-predictions';
import { reviewFor } from '../../src/data/research';
import { demoFor } from '../../src/data/paper-experiments';
import { preparePrediction } from '../../src/lib/paper-prediction';
import { paperSolution } from '../../src/lib/paper-equations';
import { traceMath, readTrace } from '../../src/lib/paper-trace';
import { readStudio } from '../../src/lib/paper-lab-url';

const state = (p: Page) =>
  p.evaluate((key) => JSON.parse(localStorage.getItem(key) ?? '{}'), progressKey) as Promise<
    Partial<Progress>
  >;
const start = async (page: Page, path: string) => {
  await page.goto(path, { waitUntil: 'domcontentloaded' });
  await page.locator('[data-guess=up]:visible').waitFor();
};
const demo = 'attention-all-you-need',
  trace = 'switch-transformers';
const ready = (page: Page) => page.locator('.desk[data-ready=true]').waitFor();

test('the first guess counts once, revealing a solution never changes the record', async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await start(page, '/en/papers/' + demo + '/');
  const result = page.locator('#predict-result');
  await expect(result).not.toHaveAttribute('open');
  await expect(result.locator('summary b')).toBeHidden();
  await page.locator('#predict-result > summary').press('Enter');
  await expect(page.locator('[data-guess=same]')).toHaveAttribute('aria-disabled', 'true');
  expect((await state(page)).paperChecks).toBeUndefined();
  await page.locator('[data-again]').press('Space');
  await expect(page.locator('[data-guess=up]')).toBeFocused();
  await page.keyboard.press('Space');
  await expect(page).toHaveURL(/#predict$/);
  await expect(page.locator('.predict-status')).toContainText('You picked higher');
  expect((await state(page)).paperChecks).toEqual({ [demo]: false });
  await page.locator('.predict-steps summary').press('Space');
  await page.locator('[data-pair-stage="1"]').press('Enter');
  await page.locator('[data-pair-run="0"]').press('Enter');
  await expect(page.locator('[data-frame="1-0"]')).toBeVisible();
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('[data-frame="1-0"]')).toBeVisible();
  await expect(page).toHaveURL(/\/zh\/papers\/attention-all-you-need\/#predict/);
  await expect(page.locator('.predict-steps table')).toBeVisible();
  await expect(page.locator('.predict-status')).toContainText('你选了“升高”');
  await page.locator('[data-again]').click();
  await page.locator('[data-guess=same]').click();
  await expect(page.locator('.predict-status')).toContainText('答对了');
  await page.reload();
  await expect(page.locator('#predict-result > summary span')).toBeVisible();
  const p = await state(page);
  expect(p.paperChecks).toEqual({ [demo]: true });
  expect(p.paperRead).toBeUndefined();
  expect(p.read).toEqual([]);
  expect(p.quizzes).toEqual({});
});

test('step links preserve code, chart state and keyboard focus', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await start(page, '/en/papers/' + trace + '/?rows=2-1#model');
  await page.locator('.trace-dial input:enabled').waitFor();
  await page.locator('.trace-program summary').click();
  const code = page.locator('.trace-program textarea');
  await code.fill('print("keep this")');
  await page.locator('[data-guess=up]').press('Enter');
  await page.locator('.predict-steps summary').press('Enter');
  const jump = page.locator('a[data-inspect]').nth(3);
  await jump.press('Enter');
  const address = new URL(page.url());
  expect(address.searchParams.get('rows')).toBe('2-1');
  expect(address.searchParams.get('part')).toBe('2');
  await expect(page.locator('#model')).toBeFocused();
  await expect(page.locator('.trace-steps [aria-pressed=true] strong')).toHaveText('5');
  await expect(page.locator('.trace-dial strong')).toHaveText('11');
  await expect(code).toHaveValue('print("keep this")');
  await page.goBack();
  await expect(page).toHaveURL(/#predict$/);
  await page.locator('[data-run=A]').press('Enter');
  await expect(page.locator('.trace-chart figcaption strong')).toHaveText('0');
  await expect(code).toHaveValue('print("keep this")');
});

test('a Studio setting survives a language change, history navigation and reset', async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 812 });
  await start(page, '/en/papers/' + demo + '/?rows=5-1#predict');
  await page.locator('.read-demo[data-ready=true]').waitFor();
  await page.locator('[data-guess=same]').press('Enter');
  await page.locator('[data-run=B]').press('Enter');
  await expect(page.locator('#try')).toBeFocused();
  const input = page.locator('.read-knob input');
  await expect(input).toHaveValue('6');
  await page.locator('.read-computation .studio-switch button').last().click();
  await expect(page).toHaveURL(/rows=5-1&sample=41&mode=2#try/);
  const exposed = await page.locator('.cc-y strong').innerText();
  expect(Number(exposed)).toBeGreaterThan(7);
  await page.locator('[data-language-switch]').click();
  await expect(input).toHaveValue('6');
  await expect(page.locator('.cc-y strong')).toHaveText(exposed);
  await page.locator('.read-heading button').click();
  await expect(input).toHaveValue('2');
  await expect(page).toHaveURL(/rows=5-1#try$/);
  await page.locator('[data-guess=up]').click();
  await page.locator('[data-run=A]').click();
  await expect(input).toHaveValue('-4');
  await page.goBack();
  await expect(input).toHaveValue('2');
  await page.goForward();
  await expect(input).toHaveValue('-4');
});

test('a value opens its exact studio frame, survives translation and keeps edits', async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 880 });
  await start(page, '/en/papers/' + demo + '/?rows=5-1#predict');
  const deck = page.locator('#studio-steps');
  await page.locator('.read-demo[data-ready=true]').waitFor();
  await page.locator('[data-guess=same]').press('Space');
  await page.locator('.predict-steps summary').press('Enter');
  const link = page.locator('[data-inspect]').nth(3);
  const number = await link.textContent();
  await link.press('Enter');
  await expect(deck).toBeFocused();
  await expect(deck).toHaveAttribute('data-stage', '2');
  await expect(deck.locator('[aria-pressed=true] b')).toHaveText(number!);
  await expect(page).toHaveURL(/rows=5-1&sample=41&part=2#studio-steps$/);
  const source = page.locator('.trace-program textarea');
  await page.locator('.trace-program summary').press('Enter');
  await source.fill('print("my own version")');
  await deck.locator('button').last().press('Space');
  await expect(deck).toHaveAttribute('data-stage', '3');
  await expect(source).toHaveValue('print("my own version")');
  await expect(page).toHaveURL(/part=3#studio-steps$/);
  await page.reload();
  await expect(deck).toHaveAttribute('data-stage', '3');
  await page.locator('[data-language-switch]').first().click();
  await expect(deck).toHaveAttribute('data-stage', '3');
  await expect(deck).toHaveAccessibleName('分三步算一遍');
  await page.locator('.read-heading button').press('Enter');
  await expect(deck).toHaveAttribute('data-stage', '1');
  await expect(page).toHaveURL(/rows=5-1#try$/);
});

test('read marks, bookmarks, retries, removal, export and import remain independent', async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 852 });
  await start(page, '/en/papers/' + trace + '/#predict');
  for (const k of ['paperRead', 'paperBookmarks'])
    await page.locator(`[data-paper-field=${k}]`).click();
  await page.locator('[data-guess=down]').click();
  await page.goto('/en/papers/?list=retry#browse');
  const entries = page.locator('.paper-shelf li:visible');
  for (const chosen of ['saved', 'read', 'retry']) {
    await page.locator('#paper-list').selectOption(chosen);
    await expect(entries).toHaveCount(1);
    await expect(entries).toHaveAttribute('data-paper-id', trace);
  }
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('#paper-list')).toHaveValue('retry');
  await expect(entries.locator('.shelf-status')).toContainText('已读');
  await expect(entries.locator('.shelf-status')).toContainText('预测待重试');
  await entries.locator('.jump-predict').click();
  await expect(page.locator('[data-paper-field=paperRead]')).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  const old = await state(page);
  await page.goto('/en/learning/#saved');
  await ready(page);
  await expect(page.locator('.desk-book a')).toHaveAttribute('href', '/en/papers/' + trace + '/');
  await expect(page.locator('.desk-next-paper')).toHaveAttribute(
    'href',
    '/en/papers/' + trace + '/#predict',
  );
  await expect(page.locator('.desk-marks strong').first()).toHaveText('0');
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth - innerWidth),
  ).toBeLessThanOrEqual(1);
  const file = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export progress' }).click();
  const contents = await readFile(await (await file).path());
  expect(JSON.parse(contents.toString())).toEqual(old);
  await page.locator('.desk-remove').click();
  expect((await state(page)).paperBookmarks).toEqual([]);
  expect((await state(page)).paperRead).toEqual([trace]);
  await page.getByRole('button', { name: 'Undo removal' }).click();
  expect(await state(page)).toEqual(old);
  const upload = async (buffer: Buffer) =>
    page
      .locator('input[type=file]')
      .setInputFiles({ name: 'export.json', mimeType: 'application/json', buffer });
  await upload(Buffer.from(JSON.stringify({ ...old, paperChecks: { 'unlisted-paper': true } })));
  await expect(page.locator('.desk-notice [role=status]')).toContainText('Import failed');
  expect(await state(page)).toEqual(old);
  await page.locator('.desk-remove').click();
  await upload(contents);
  await expect(page.locator('.desk-notice [role=status]')).toContainText('imported');
  expect(await state(page)).toEqual(old);
  await page.locator('.desk-next-paper').click();
  await page.locator('[data-guess=up]').click();
  await page.goto('/en/papers/?list=retry#browse');
  await expect(page.locator('#paper-none')).toBeVisible();
  await page.locator('#paper-list').selectOption('correct');
  await expect(entries).toHaveCount(1);
  await page.locator('#paper-list').selectOption('unread');
  await expect(entries).toHaveCount(199);
});

test('blocked storage leaves both languages usable', async ({ page }) => {
  await page.addInitScript(() => {
    for (const name of ['localStorage', 'sessionStorage'])
      Object.defineProperty(window, name, {
        get() {
          throw new DOMException('Unavailable', 'SecurityError');
        },
      });
  });
  await start(page, '/zh/papers/' + trace + '/#predict');
  await page.locator('[data-guess=up]').click();
  await expect(page.locator('.predict-status')).toContainText('浏览器未能保存');
  await page.locator('[data-run=B]').click();
  await expect(page.locator('.trace-chart figcaption strong')).toHaveText('3');
  await page.locator('[data-paper-field=paperRead]').click();
  await expect(page.locator('.paper-record [role=status]')).toContainText('无法保存');
  await start(page, '/en/papers/' + demo + '/#predict');
  await page.locator('[data-guess=same]').click();
  await expect(page.locator('.predict-status')).toContainText('Could not save');
});

test.describe('without JavaScript', () => {
  test.use({ javaScriptEnabled: false });
  for (const [locale, id] of [
    ['zh', trace],
    ['en', demo],
  ]) {
    test('read a worked comparison in ' + locale, async ({ page }) => {
      await page.goto('/' + locale + '/papers/' + id + '/#predict');
      await expect(page.locator('.predict-answers')).toBeHidden();
      await page.locator('#predict-result > summary').click({ timeout: 8000 });
      await page.locator('.predict-steps summary').click({ timeout: 8000 });
      await expect(page.locator('.predict-steps table')).toBeVisible();
      await expect(page.locator('.predict-steps tbody tr')).toHaveCount(3);
      await expect(page.locator('.predict-links')).toBeHidden();
    });
  }
});

// Visit every built translation. Exercise one of three operations per visit,
// and balance both settings, with very narrow phones represented in both languages.
for (const locale of ['en', 'zh'] as const) {
  for (let off = 0; off < papers.length; off += 20) {
    test(`all prediction pages · ${locale} · ${off + 1}–${off + 20}`, async ({ page }) => {
      test.setTimeout(210000);
      const errors: string[] = [];
      page.on('pageerror', (e) => errors.push(e.message));
      page.on('console', (m) => {
        if (m.type() === 'error') errors.push(m.text().slice(0, 200));
      });
      await page.emulateMedia({ reducedMotion: 'reduce' });
      for (const [n, { id }] of papers.slice(off, off + 20).entries()) {
        const i = n + off,
          review = reviewFor.get(id)!,
          demo = demoFor.get(id);
        const task = preparePrediction(review, demo, predictions[id]!, locale);
        const width = [320, 390, 768, 1024, 1440][(i + (locale === 'en' ? 0 : 2)) % 5]!;
        await page.setViewportSize({ width, height: 900 });
        const j = (i + (locale === 'en' ? 0 : 1)) % 2,
          row = task.values[j]!;
        await start(page, '/' + locale + '/papers/' + id + '/#predict');
        const q = page.locator('#predict');
        await expect(q.locator('h3')).toHaveText(task.prompt);
        await q.locator(`[data-guess=${task.direction}]`).press('Enter');
        await expect(q.locator('.predict-status')).toContainText(
          locale === 'zh' ? '答对了' : 'Correct.',
        );
        await expect(q.locator('.predict-value strong')).toHaveText(task.values.map((v) => v.y));
        await expect(q.locator('.predict-reveal > p')).toHaveText(task.why);
        const compare = q.locator('.predict-reveal > [data-open-compare]');
        const dialog = page.locator('#run-compare');
        await compare.press('Enter');
        await expect(dialog).toBeVisible();
        await expect(dialog.locator('[data-compare-step]').first()).toBeFocused();
        const observed = await dialog.evaluate(async (el) => {
          await document.fonts.ready;
          const $ = (s: string) => el.querySelector<HTMLElement>(s)!;
          const controls = [...el.querySelectorAll<HTMLButtonElement>('[data-compare-step]')];
          const studio = el.querySelector('details');
          if (studio) studio.open = true;
          return controls.map((select, k) => {
            select.click();
            const current = $('[data-compare-row]:not([hidden])');
            const two = [...current.querySelectorAll<HTMLElement>('.rc-panel')];
            const aligned = two.map((col) => col.querySelector('svg')!.getBoundingClientRect().top);
            const overflowing = [
              ...el.querySelectorAll<HTMLElement>(
                '.rc-head,.rc-tabs,button,.rc-body,.rc-setting,.rc-reading,.rc-panel,.rc-columns,.rc-metric,.rc-quick,[data-compare-caption],.rc-note',
              ),
            ]
              .filter((x) => x.clientWidth && x.scrollWidth > x.clientWidth + 2)
              .map((x) => x.className);
            return {
              index: current.dataset.compareRow,
              overflowing,
              fits:
                el.scrollWidth <= el.clientWidth + 1 &&
                el.getBoundingClientRect().height <= innerHeight + 1,
              aligned: innerWidth <= 700 || Math.abs(aligned[0]! - aligned[1]!) <= 1,
              sides: two.map((panel, j) => {
                const original = document.querySelector(`.pair-frame[data-frame="${k}-${j}"]`)!;
                const own = panel.querySelector('[data-compare-caption]')!;
                const eq = studio ? studio.querySelectorAll('[data-compare-equation]')[j]! : panel;
                return {
                  input: panel.querySelector('.rc-setting strong')!.textContent,
                  result: panel.querySelector('.rc-reading strong')!.textContent,
                  sameArt: panel.querySelector('svg')!.isEqualNode(original.querySelector('svg')),
                  sameProse:
                    (own.textContent || current.querySelector('.rc-note')!.textContent) ===
                    original.querySelector('[data-step-caption]')!.textContent!.trim(),
                  math: [...eq.querySelectorAll('annotation')].map((a) => a.textContent),
                };
              }),
            };
          });
        });
        expect(observed, id).toEqual(
          task.comparison.map((s, k) => ({
            index: String(k),
            overflowing: [],
            fits: true,
            aligned: true,
            sides: task.values.map((v, j) => {
              const query = v.url.split('#')[0]!;
              const studio = demo && readStudio(demo, query);
              return {
                input: v.x,
                result: s.cells[j]!.text,
                sameArt: true,
                sameProse: true,
                math: studio
                  ? paperSolution(demo!.kind, studio.value, studio.mode, studio.focus).flatMap(
                      (part) => [part.rule, part.value],
                    )
                  : [traceMath(review.model!, k, readTrace(review.model!, query).index)],
              };
            }),
          })),
        );
        await page.keyboard.press('Escape');
        await expect(compare).toBeFocused();
        await q.locator('.predict-steps summary').press('Space');
        await expect(q.locator('tbody td')).toHaveText(
          task.comparison.flatMap((s) => s.cells.map((c) => c.text)),
        );
        const art = q.locator('[data-frame]');
        await expect(art).toHaveCount(6);
        await expect(art.locator('svg[viewBox="0 0 320 160"]')).toHaveCount(6);
        const stage = papers.findIndex((p) => p.id === id) % 3;
        const side = locale === 'zh' ? 1 : 0;
        await q.locator('[data-pair-stage]').nth(stage).press('Enter');
        await q.locator('[data-pair-run]').nth(side).press('Space');
        const shown = q.locator('[data-frame][aria-hidden=false]');
        await expect(shown).toHaveCount(1);
        await expect(shown.locator('svg').first()).toBeVisible();
        if (n === 0) {
          const again = q.locator('.pair-visual [data-open-compare]');
          await again.press('Space');
          const selected = dialog.locator('[data-compare-step][aria-pressed=true]');
          await expect(selected).toHaveAttribute('data-compare-step', String(stage));
          await selected.press('ArrowRight');
          await expect(selected).toHaveAttribute('data-compare-step', String((stage + 1) % 3));
          await selected.press('ArrowLeft');
          await expect(selected).toHaveAttribute('data-compare-step', String(stage));
          await dialog.locator('[data-compare-close]').press('Enter');
          await expect(again).toBeFocused();
        }
        await expect(shown.locator('strong')).toHaveText(task.comparison[stage]!.cells[side]!.text);
        await expect(shown.locator('a')).toHaveAttribute(
          'href',
          task.comparison[stage]!.cells[side]!.href ?? task.values[side]!.url,
        );
        const sizes = await q.evaluate(async (el) => {
          await document.fonts.ready;
          const doc = el.ownerDocument;
          const box = el.getBoundingClientRect();
          const ratio =
            doc.querySelector('.predict-steps caption')!.getBoundingClientRect().width / box.width;
          const spill = [
            ...el.querySelectorAll<HTMLElement>(
              'td,th,button,summary,strong,.predict-value,.predict-steps,caption,.pair-frame,.pair-controls,.pair-readout,figcaption',
            ),
          ]
            .filter(
              (e) =>
                e.offsetWidth > 1 &&
                (e.getBoundingClientRect().right > box.right + 1 ||
                  (e.clientWidth > 2 && e.scrollWidth > e.clientWidth + 2)),
            )
            .map((e) => e.tagName + ' ' + e.textContent?.trim().slice(0, 35));
          return { ratio, spill, over: doc.documentElement.scrollWidth - window.innerWidth };
        });
        expect(sizes.ratio, id).toBeGreaterThan(0.6);
        expect(sizes.spill, id).toEqual([]);
        expect(sizes.over, id).toBeLessThanOrEqual(1);
        expect((await state(page)).paperChecks?.[id], id).toBe(true);
        if (review.model) {
          const k = (i + (locale === 'en' ? 1 : 0)) % 3;
          const cell = task.comparison[k]!.cells[j]!;
          const expected = readTrace(review.model, new URL(cell.href!, page.url()).search);
          await q
            .locator('[data-inspect]')
            .nth(k * 2 + j)
            .press('Enter');
          await expect(page.locator('.trace-dial input:enabled')).toHaveValue(
            String(expected.index),
          );
          await expect(page.locator('.trace-work')).toHaveAttribute(
            'data-active-step',
            String(k + 1),
          );
          await expect(page.locator('.trace-chart figcaption strong')).toHaveText(
            cell.text.replace('−', '-'),
          );
          await expect(page.locator('#model')).toBeInViewport();
        } else {
          const setting = readStudio(demo!, new URL(row.url, page.url()).search);
          const walk = page.locator('#studio-steps');
          await shown.locator('a').press('Enter');
          await expect(walk).toHaveAttribute('data-stage', String(stage + 1));
          await expect(walk).toBeFocused();
          await expect(walk.locator('button[aria-pressed=true] b')).toHaveText(
            task.comparison[stage]!.cells[side]!.text.replace('−', '-'),
          );
          await expect(walk.locator('svg')).toBeVisible();
          expect(
            await walk.evaluate((node) =>
              [node, ...node.querySelectorAll('button')].every(
                (b) => b.scrollWidth <= b.clientWidth + 1,
              ),
            ),
            id,
          ).toBe(true);
          await q.locator('[data-run=' + row.name + ']').press('Enter');
          await expect(page.locator('.read-knob input:enabled')).toHaveValue(String(setting.value));
          await expect(page.locator('.cc-y strong')).toHaveText(row.y.replace('−', '-'));
          await expect(page.locator('#try')).toBeInViewport();
        }
        expect(errors, id).toEqual([]);
      }
    });
  }
}
