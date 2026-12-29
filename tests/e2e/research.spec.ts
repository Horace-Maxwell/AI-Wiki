import { test, expect } from '@playwright/test';
import { equationKeys } from '../../src/data/paper-keys';
import { claimFor } from '../../src/lib/paper-claim';
import { evidenceChecks } from '../../src/data/paper-evidence';
import { stepSolutions } from '../../src/data/paper-solutions';
import { sequenceFor } from '../../src/data/paper-sequences';
import { research } from '../../src/data/research';
import chartLog from '../../editorial/learning-studio/paper-reviews/chart-pages.json' with { type: 'json' };
import papers from '../../src/data/papers.json' with { type: 'json' };
import { paperLens } from '../../src/data/paper-visuals';
import { equationNotes } from '../../src/data/paper-lines';
import { paperFormula } from '../../src/lib/paper-formula';
import { readNote } from '../../src/lib/paper-picture';
import { traceMath, traceValue } from '../../src/lib/paper-trace';
import { contrast } from '../../src/lib/research-comparison';

test('the paper index filters deep reads and preserves a query on reload', async ({ page }) => {
  await page.goto('/en/papers/');
  await page.locator('#reviews-only').check();
  await expect(page.locator('.paper-shelf li:visible')).toHaveCount(research.length);
  await page.getByLabel('Find a paper').fill('Attention Is All You Need');
  await expect(page.locator('.paper-shelf li:visible')).toHaveCount(1);
  await page.reload();
  await expect(page.locator('#reviews-only')).toBeChecked();
  await expect(page.locator('#paper-query')).toHaveValue('Attention Is All You Need');
  await page.locator('.paper-shelf li:visible .jump-review').click();
  await expect(page).toHaveURL(/attention-all-you-need\/#research$/);
  await expect(page.locator('#research-question')).toBeInViewport();
});

test('a comparison survives language change, manual copy and reset', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.addInitScript(() =>
    Object.defineProperty(navigator, 'clipboard', { value: undefined }),
  );
  await page.goto('/en/papers/attention-all-you-need/#research');
  const pending = page.locator('astro-island[ssr]:has(.proof-plot)');
  await expect(pending).toHaveCount(0);
  await page.getByRole('button', { name: 'Magnify differences' }).click();
  await page.getByLabel('Reference row').selectOption('4');
  await page.getByLabel('Comparison row').selectOption('0');
  await expect(page.locator('[data-gap-value]')).toHaveText('−0.5');
  await page.locator('.proof-copy').click();
  await expect(page.locator('.proof-manual input')).toHaveValue(/rows=5-1&scale=dots#research$/);
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(
    /\/zh\/papers\/attention-all-you-need\/\?rows=5-1&scale=dots#research/,
  );
  await expect(page.getByLabel('基准项')).toHaveValue('4');
  await expect(page.locator('.proof-plot')).toHaveAttribute('data-zoom', 'true');
  await page.getByRole('button', { name: '交换两行' }).press('Enter');
  await expect(page.locator('[data-gap-value]')).toHaveText('+0.5');
  await page.locator('.proof-bars button').nth(0).click();
  await expect(page.locator('[data-gap-value]')).toHaveText('0.0');
  await page.getByRole('button', { name: '重置图表' }).click();
  await expect(page.locator('.proof-plot')).toHaveAttribute('data-zoom', 'false');
  await expect(page.locator('[data-gap-value]')).toHaveText('+0.9');
  await expect(page).toHaveURL(/attention-all-you-need\/#research$/);
  await page.locator('.paper-nav a[href="#paper-questions"]').press('Enter');
  await page.locator('.proof-questions summary').first().press('Space');
  await expect(page.locator('.proof-questions p').first()).toBeVisible();
  await page.locator('a[href="#notebook"]').click();
  await expect(page.locator('#note-text')).toBeVisible();
});

test('shelves, questions and chart types work with concepts in either language', async ({
  page,
}) => {
  await page.goto('/zh/papers/');
  const entries = page.locator('.paper-shelf li:visible');
  await expect(entries).toHaveCount(200);
  await page.locator('#paper-kind').selectOption('reported');
  await expect(entries).toHaveCount(
    research.filter((r) => r.comparison.kind === 'reported').length,
  );
  await page.locator('#paper-kind').selectOption('example');
  await expect(entries).toHaveCount(research.filter((r) => r.comparison.kind === 'example').length);
  await page.locator('#reviews-only').check();
  await expect(entries.first().locator('.shelf-question')).toBeVisible();
  await page.locator('#paper-clear').click();
  await page.locator('#demos-only').check();
  await expect(entries).toHaveCount(21);
  await page.locator('#paper-clear').click();
  const subject = page.locator('[data-shelf]').nth(1);
  await subject.press('Enter');
  await expect(page.locator('.paper-shelf:visible')).toHaveCount(1);
  await expect(page.locator('.paper-shelf:visible')).toHaveAttribute(
    'id',
    (await subject.getAttribute('data-shelf'))!,
  );
  await page.reload();
  await expect(subject).toHaveAttribute('aria-current', 'true');
  await page.locator('#paper-clear').click();
  const q = page.locator('#paper-query');
  for (const [term, slug] of [
    ['QKV', 'attention-all-you-need'],
    ['键值缓存', 'efficient-memory-management-large-language'],
    ['KV cache', 'efficient-memory-management-large-language'],
    ['Vaswani', 'attention-all-you-need'],
    ['混合专家', 'switch-transformers'],
  ] as const) {
    await q.fill(term);
    await expect(
      page.locator(`.paper-shelf .jump-review[href$="/${slug}/#research"]`),
    ).toBeVisible();
  }
  await q.fill('zxq041 nonexistent paper');
  await expect(page.locator('#paper-none')).toBeVisible();
  await page.locator('#paper-clear').click();
  await expect(q).toBeFocused();
  await expect(entries).toHaveCount(200);
});

test('a preview follows the reader into a calculation, through playback, sharing and language change', async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.addInitScript(() =>
    Object.defineProperty(navigator, 'clipboard', { value: undefined }),
  );
  await page.goto('/en/papers/');
  const preview = page.locator('#spot-value');
  await expect(preview).toBeEnabled();
  await preview.press('End');
  await expect(page.locator('.spot-open')).toHaveAttribute(
    'href',
    '/en/papers/switch-transformers/?case=13&part=3#model',
  );
  for (const i of [1, 2, 0]) {
    await page.locator('.spot-picker button').nth(i).press('Enter');
    await expect(page.locator('.spot-picker button').nth(i)).toHaveAttribute(
      'aria-pressed',
      'true',
    );
  }
  await expect(preview).toHaveValue('12');
  await page.locator('.spot-open').click();
  const dial = page.locator('.trace-dial input');
  await expect(dial).toBeEnabled();
  await expect(dial).toHaveAttribute('aria-valuetext', '16');
  await expect(page.locator('.trace-chart figcaption strong')).toHaveText('8');
  const play = page.locator('.trace-sweep');
  await play.press('Enter');
  await expect(play).toHaveAttribute('aria-pressed', 'true');
  await expect(dial).toHaveValue('1');
  await play.press('Escape');
  await expect(play).toHaveAttribute('aria-pressed', 'false');
  await dial.press('Home');
  await page.locator('.trace-views button').last().click();
  await page.locator('.trace-share').click();
  const shared = new URL(await page.locator('.trace-url').inputValue());
  expect(Object.fromEntries(shared.searchParams)).toEqual({ case: '1', part: '3', view: 'trend' });
  expect(shared.hash).toBe('#model');
  await page.locator('[data-language-switch]').click();
  await expect(page).toHaveURL(/\/zh\/papers\/switch-transformers\/\?.+#model$/);
  await expect(dial).toBeEnabled();
  await expect(dial).toHaveValue('0');
  await expect(page.locator('.trace-point').first()).toHaveAttribute('data-picked', 'true');
  await expect(page.locator('.trace-chart figcaption span')).toHaveText('跳过分支');
  await page.locator('.trace-head button').click();
  await expect(page).toHaveURL(/switch-transformers\/#model$/);
  await page.locator('.proof-source summary').press('Enter');
  await page.locator('[data-copy-equation]').click();
  await expect(page.locator('.proof-source code')).toBeFocused();
  expect(await page.evaluate(() => getSelection()?.toString())).toContain('\\arg\\max');
  await page.keyboard.press('Escape');
  await expect(page.locator('.proof-source summary')).toBeFocused();
});

test('a Python experiment starts at the chosen input and keeps edits until replacement is confirmed', async ({
  page,
}) => {
  await page.goto('/en/papers/switch-transformers/?case=1&part=2#model');
  const program = page.locator('.trace-program'),
    editor = program.locator('textarea');
  const dial = page.locator('.trace-dial input');
  await expect(dial).toBeEnabled();
  await program.locator('summary').click();
  await expect(editor).toHaveValue(/requests_a = 0\b/);
  await program.locator('.pycell-bar .is-main').click();
  await expect(program.locator('.pycell-out')).toContainText('skipped = 8', { timeout: 30000 });
  await editor.fill('print(9 + 1)');
  await program.locator('summary').click();
  await page.locator('.trace-head button').click();
  await program.locator('summary').click();
  await expect(editor).toHaveValue('print(9 + 1)');
  await program.locator('.trace-refresh button').first().click();
  await program.getByRole('button', { name: 'Keep edits' }).click();
  await expect(editor).toHaveValue('print(9 + 1)');
  await program.locator('.trace-refresh button').first().click();
  await program.getByRole('button', { name: 'Replace code' }).click();
  await expect(editor).toHaveValue(/requests_a = 11\b/);
  await program.locator('.pycell-bar .is-main').click();
  await expect(program.locator('.pycell-out')).toContainText('skipped = 3', { timeout: 30000 });
});

test.describe('without scripting', () => {
  test.use({ javaScriptEnabled: false });
  test('the illustration, text, all notes, data table and code remain available', async ({
    page,
  }) => {
    await page.goto('/zh/papers/switch-transformers/');
    await expect(page.locator('.trace-picture svg')).toBeVisible();
    await expect(page.locator('[data-equation-note]:visible')).toHaveCount(3);
    await page.locator('.trace-program summary').click();
    await expect(page.locator('.trace-program pre')).toContainText('requests_a = 11');
    await page.locator('.trace-table summary').click();
    await expect(page.locator('.trace-table tr.trace-row')).toBeVisible();
    await page.locator('.proof-source summary').click();
    await expect(page.locator('.proof-source code')).toBeVisible();
    await page.locator('#paper-questions summary').last().click();
    await expect(page.locator('#paper-questions p').last()).toBeVisible();
  });
});

// Keep each shard bounded as the library grows. Preserve the original per-page assertions.
for (const locale of ['en', 'zh'] as const)
  for (let start = 0; start < research.length; start += 15)
    test(
      locale +
        ' all evidence charts measure the two selected values and leave their headings visible · ' +
        (start + 1) +
        '–' +
        Math.min(start + 15, research.length),
      async ({ page }) => {
        test.setTimeout(240000);
        await page.emulateMedia({
          reducedMotion: 'reduce',
          colorScheme: locale === 'zh' ? 'dark' : 'light',
        });
        const errors: string[] = [];
        page.on('pageerror', (e) => errors.push(e.message));
        page.on('console', (e) => {
          if (e.type() === 'error' && /hydrat|React error/i.test(e.text()))
            errors.push(page.url() + ' ' + e.text().slice(0, 350));
        });
        for (const [offset, r] of research.slice(start, start + 15).entries()) {
          const i = start + offset;
          await page.setViewportSize({
            width: [320, 390, 545, 768, 1090, 1536][i % 6]!,
            height: 900,
          });
          await page.goto(`/${locale}/papers/${r.id}/#research`);
          await expect(page.locator('#research-question')).toBeInViewport();
          await expect(page.locator('#research-question')).toHaveText(r.question[locale]);
          const figure = page.locator('.proof-plot');
          await figure.evaluate((el) =>
            el.scrollIntoView({ behavior: 'instant', block: 'center' }),
          );
          await expect(page.locator('astro-island[ssr]:has(.proof-plot)')).toHaveCount(0);
          await expect(figure).toHaveAttribute('data-kind', r.comparison.kind);
          await expect(figure.locator('.proof-bars button')).toHaveCount(r.comparison.rows.length);
          const record = chartLog.items.find((c) => c.id === r.id);
          expect(Boolean(record)).toBe(r.comparison.kind === 'reported');
          expect(
            await figure
              .locator('[data-chart-page]')
              .evaluateAll((nodes) =>
                nodes.map((n) => [n.getAttribute('href'), n.textContent?.trim()]),
              ),
          ).toEqual(
            record?.pages.map((n) => [
              record.source + '#page=' + n,
              locale === 'zh' ? 'PDF 第 ' + n + ' 页' : 'PDF p. ' + n,
            ]) ?? [],
          );
          const delta = contrast(r.comparison, ...r.comparison.pair);
          await expect(figure.locator('[data-gap-value]')).toHaveAttribute(
            'data-gap-value',
            String(delta),
          );
          await figure.locator('.comparison-controls button').click();
          await expect(figure.locator('[data-gap-value]')).toHaveAttribute(
            'data-gap-value',
            String(-delta),
          );
          await expect(page.locator('#paper-questions details')).toHaveCount(r.checks.length);
          const inference = claimFor(r.id, evidenceChecks[r.id]!, locale);
          const attempts = await page.locator('#claim-check').evaluate((node, target) => {
            const outcomes = [];
            const inputs = node.querySelectorAll<HTMLInputElement>('input');
            const panel = node.querySelector('details')!;
            for (const selected of [1 - target, target]) {
              inputs[selected]!.click();
              outcomes.push({
                open: panel.open,
                result: node.querySelector('[data-verdict]')!.textContent,
              });
            }
            node.querySelector('button')!.click();
            return {
              outcomes,
              reset: !panel.open && !node.querySelector('input:checked'),
              reason: panel.querySelector('div')!.textContent,
            };
          }, inference.target);
          expect(attempts.outcomes).toEqual([
            { open: true, result: inference.miss },
            { open: true, result: inference.correct },
          ]);
          expect(attempts.reset).toBe(true);
          expect(attempts.reason).toContain(inference.reason);
          const route = sequenceFor.get(r.id)!;
          const answer = stepSolutions[r.id]!;
          const stop = page.locator('#sequence');
          await expect(stop.locator('.seq-review p')).toContainText(route.step.goal[locale]);
          await expect(stop.locator('.seq-route')).toHaveAttribute(
            'href',
            `/${locale}/papers/#route-${route.sequence.id}`,
          );
          await expect(stop.locator('.seq-solution p')).toHaveText(answer.answer[locale]);
          await expect(stop.locator('.seq-solution > a')).toHaveAttribute('href', '#' + answer.to);
          await expect(stop.locator('.seq-math math')).toHaveCount(answer.math ? 1 : 0);
          if (answer.math)
            await expect(stop.locator('.seq-math annotation')).toHaveText(answer.math);
          await expect(page.locator('#research .proof-eq .katex math')).toHaveCount(1);
          const lines = page.locator('#row-work [data-row-index]');
          await expect(lines).toHaveCount(
            r.comparison.kind === 'example' ? r.comparison.rows.length : 0,
          );
          if (r.comparison.kind === 'example') {
            const work = page.locator('#row-work');
            await work.locator(':scope > summary').click();
            await expect(work.locator('[data-role="0"]')).toContainText(
              r.comparison.rows[r.comparison.pair[1]]![0][locale],
            );
            await expect(work.locator('[data-role="1"]')).toContainText(
              r.comparison.rows[r.comparison.pair[0]]![0][locale],
            );
            if (r.comparison.rows.length > 2) await work.locator('.row-toggle').click();
            await expect(work.locator('[data-row-index]:visible math')).toHaveCount(
              r.comparison.rows.length,
            );
            await work.locator(':scope > summary').click();
          }
          const tex = paperFormula(r.formula, locale);
          const entries = equationKeys[r.id]!;
          const missing = await page.locator('#paper-key').evaluate(
            (node, defs) => {
              const key = node as HTMLDetailsElement;
              const bad: string[] = [];
              const controls = key.querySelectorAll<HTMLButtonElement>('button[data-glyph]');
              const entries = key.querySelectorAll('dd');
              if (controls.length !== defs.length || entries.length !== defs.length)
                bad.push('definition count');
              key.open = true;
              for (const [i, [glyph, definition]] of defs.entries()) {
                const button = controls[i]!;
                button.click();
                const hits = [...document.querySelectorAll('#paper-display .key-lit')]
                  .map((v) => v.textContent)
                  .join('');
                if (
                  !hits.includes(glyph) ||
                  button.dataset.glyph !== glyph ||
                  button.getAttribute('aria-pressed') !== 'true' ||
                  entries[i]!.parentElement!.hidden ||
                  entries[i]!.textContent !== definition
                )
                  bad.push(glyph);
              }
              key.querySelector<HTMLButtonElement>('[data-key-all]')!.click();
              if (key.querySelector('dl [hidden]') || key.scrollWidth - key.clientWidth > 1)
                bad.push('full list');
              key.open = false;
              document.querySelector<HTMLButtonElement>('[data-line-controls] button')?.click();
              return bad;
            },
            entries.map(([key, en, zh]) => [key, locale === 'zh' ? zh : en] as const),
          );
          expect(missing, r.id + ' equation key').toEqual([]);
          await expect(page.locator('.proof-eq annotation')).toHaveText(tex);
          await expect(page.locator('.proof-source code')).toHaveText('\\[' + tex + '\\]');
          await expect(page.locator('.proof-where a')).toHaveAttribute(
            'href',
            r.fullText ?? papers.find((p) => p.id === r.id)!.url,
          );
          await expect(page.locator('.proof-reading > a[target="_blank"]')).toHaveAttribute(
            'href',
            r.next.url,
          );
          const notes = equationNotes[r.id]![locale];
          const choices = page.locator('.proof-line-choices button');
          const allNotes = page.locator('[data-equation-note]');
          await expect(allNotes).toHaveCount(notes.length);
          if (notes.length > 1) {
            await expect(choices.first()).toHaveAttribute('aria-pressed', 'true');
            await choices.first().press('ArrowRight');
            await expect(allNotes.nth(1)).toBeVisible();
            await expect(allNotes.nth(1)).toContainText(notes[1]!);
            await expect(
              page.locator('.proof-selected[data-equation-line="2"]').first(),
              r.id,
            ).toBeAttached();
            await choices.nth(1).press('End');
            await expect(page.locator('[data-equation-note]:visible')).toHaveCount(notes.length);
            await expect(page.locator('.proof-selected')).toHaveCount(0);
          }
          for (const [i, [q, a]] of r.checks.entries()) {
            const check = page.locator('#paper-questions details').nth(i);
            const summary = check.locator('summary');
            await expect(summary).toContainText(q[locale]);
            await summary.press('Enter');
            await expect(check.locator('p')).toBeVisible();
            await expect(check.locator('p')).toHaveText(a[locale]);
          }
          if (r.model) {
            const t = r.model,
              m = page.locator('#model');
            const dial = m.locator('.trace-dial input');
            await dial.evaluate((el) =>
              el.scrollIntoView({ behavior: 'instant', block: 'center' }),
            );
            await expect(dial).toBeEnabled();
            await dial.press('Home');
            await expect(dial).toHaveAttribute('aria-valuetext', traceValue(t.rows[0]![0]!));
            await dial.press('End');
            const last = t.rows.length - 1,
              row = t.rows[last]!;
            const lens = paperLens(r.id, locale)!;
            const steps = m.locator('.trace-steps button');
            await expect(m.locator('.trace-picture')).toHaveAttribute('data-shape', lens.kind);
            await expect(m.locator('.trace-picture svg')).toBeVisible();
            await expect(m.locator('.trace-table tbody tr')).toHaveCount(t.rows.length);
            for (const j of [0, 1, 2]) {
              if (j) await steps.nth(j).press('Enter');
              await expect(steps.nth(j)).toHaveAttribute('aria-pressed', 'true');
              await expect(m.locator('figcaption strong')).toHaveText(traceValue(row[j + 1]!));
              await expect(m.locator('.trace-picture p')).toHaveText(readNote(lens.notes[j]!, row));
              await expect(m.locator('.live-tex annotation')).toHaveText(traceMath(t, j, last));
            }
            await m.locator('.trace-views button').last().press('Enter');
            const points = m.locator('.trace-point');
            await expect(points).toHaveCount(t.rows.length);
            await expect(points.last()).toHaveAttribute('data-picked', 'true');
            await points.first().locator('rect').click();
            await expect(dial).toHaveValue('0');
            await expect(m.locator('figcaption strong')).toHaveText(traceValue(t.rows[0]![3]!));
            await m.locator('.trace-head button').press('Enter');
            await expect(dial).toHaveValue(String(t.start));
            await expect(steps.first()).toHaveAttribute('aria-pressed', 'true');
            await expect(m.locator('.trace-picture')).toBeVisible();
          }
          const spill = await page.evaluate(() =>
            [
              document.documentElement,
              ...document.querySelectorAll(
                '.proof-plot,.proof-bars,.paper-nav,.paper-nav a,.proof-questions summary,.trace-work,.trace-chart,.trace-choices,.trace-picture,.trace-actions,.trace-grid,.proof-equation,.proof-line-choices,#paper-line-notes,.trace-steps button,.trace-bounds,.trace-dial',
              ),
            ]
              .filter((e) => e.scrollWidth > e.clientWidth + 1)
              .map((e) => e.className),
          );
          expect(spill, r.id).toEqual([]);
        }
        expect(errors).toEqual([]);
      },
    );
