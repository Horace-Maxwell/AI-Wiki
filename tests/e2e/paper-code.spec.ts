import { expect, test } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { paperExperiments } from '../../src/data/paper-experiments';
import { studioProgram } from '../../src/lib/studio-program';
import { readStudio } from '../../src/lib/paper-lab-url';
import { predictions } from '../../src/data/paper-predictions';
import { reviewFor } from '../../src/data/research';
import { preparePrediction } from '../../src/lib/paper-prediction';
import { traceValue } from '../../src/lib/paper-trace';
import { recipes } from '../../src/data/paper-python';
import { paperProgram } from '../../src/lib/paper-python';

for (const lang of ['zh', 'en'] as const) {
  test(
    lang + ' studios load code for the same setting, including changes of focus',
    async ({ page }) => {
      test.setTimeout(130000);
      await page.emulateMedia({ reducedMotion: 'reduce' });
      const issues: string[] = [];
      page.on('pageerror', (e) => issues.push(e.message));
      for (const [i, e] of paperExperiments.entries()) {
        await page.setViewportSize({ width: [320, 390, 768, 1250][i % 4]!, height: 875 });
        const task = preparePrediction(reviewFor.get(e.paper)!, e, predictions[e.paper]!, lang);
        const url = task.values[lang === 'en' ? 0 : 1]!.url;
        await page.goto(`/${lang}/papers/${e.paper}/${url}`);
        await page.locator('.read-knob input:enabled').waitFor();
        const root = page.locator('.trace-program');
        await root.locator('summary').press('Enter');
        const code = studioProgram(e, readStudio(e, new URL(page.url()).search), lang);
        await expect(root.locator('textarea')).toHaveValue(code.code);
        await expect(root.locator('.trace-py-header dd strong')).toHaveText(
          code.values.map(traceValue),
        );
        await expect(root.locator('.trace-py-header dt')).toHaveText(code.labels);
        await expect(root.locator('.pycell-bar button[aria-expanded]')).toBeEnabled();
        const spill = await root.evaluate((r) => [
          document.documentElement.scrollWidth - innerWidth,
          r.scrollWidth - r.clientWidth,
        ]);
        expect(Math.max(...spill), e.kind).toBeLessThanOrEqual(1);
        expect(issues, e.kind).toEqual([]);
      }
    },
  );
  test(
    lang + ' the current program stays editable and downloads separately from the notebook',
    async ({ page, baseURL }) => {
      test.slow();
      const zh = lang === 'zh';
      const id = zh ? 'switch-transformers' : 'attention-all-you-need';
      const url = zh ? '?case=1#model' : '?sample=41&mode=2#try';
      await page.setViewportSize({ width: zh ? 390 : 1130, height: 926 });
      await page.emulateMedia({ reducedMotion: 'reduce' });
      const requests: string[] = [];
      page.on('request', (r) => {
        if (new URL(r.url()).origin !== new URL(baseURL!).origin || r.url().includes('/steps/'))
          requests.push(r.url());
      });
      await page.goto(`/${lang}/papers/${id}/${url}`);
      await page.locator('.read-knob input:enabled,.trace-dial input:enabled').waitFor();
      const program = page.locator('.trace-program');
      await program.locator('summary').click();
      const cell = program.locator('.pycell');
      const code = cell.locator('textarea');
      const example = zh
        ? paperProgram(reviewFor.get(id)!.model!, recipes[id]!, 0, 'zh')
        : studioProgram(
            paperExperiments.find((e) => e.paper === id)!,
            { value: 6, mode: 1, focus: 3 },
            'en',
          ).code;
      await expect(code).toHaveValue(example);
      const play = cell.locator('.pycell-bar button[aria-expanded]');
      await play.click();
      const stage = cell.locator('.step');
      await expect(stage).toBeVisible({ timeout: 45000 });
      await stage.press('End');
      await expect(stage.locator('.step-screen')).toContainText(zh ? 'skipped = 8' : 'output = 7.');
      await expect(stage.locator('.step-code [aria-current=step]')).toHaveCount(1);
      const targets = stage.locator('.step-targets button');
      await expect(targets).toHaveCount(3);
      for (const target of await targets.all()) {
        const variable = await target.getAttribute('data-target-name');
        await target.press('Enter');
        await expect(stage.locator('.step-code .is-on')).toContainText(variable!);
        const item = stage.locator(`[data-assigned="${variable}"]`);
        await expect(item).toBeVisible();
        await expect
          .poll(() =>
            item.evaluate((el) => {
              const box = el.getBoundingClientRect(),
                panel = el.closest('.step-values')!.getBoundingClientRect();
              return box.top >= panel.top - 2 && box.bottom <= panel.bottom + 2;
            }),
          )
          .toBe(true);
        expect(
          await stage
            .locator('.step-code,.step-values,.step-targets')
            .evaluateAll((panels) => panels.every((p) => p.scrollWidth <= p.clientWidth + 1)),
        ).toBe(true);
      }
      await stage.press('Home');
      await expect(stage.locator('.step-screen')).not.toContainText(
        zh ? 'skipped = 8' : 'output = 7.',
      );
      await stage.press('ArrowRight');
      expect(await stage.evaluate((s) => s.scrollWidth - s.clientWidth)).toBeLessThanOrEqual(1);
      await code.fill('print(8 * 9)');
      await expect(stage).toHaveCount(0);
      await play.click();
      await expect(stage).toBeVisible();
      await stage.press('End');
      await expect(stage.locator('.step-screen')).toContainText('72');
      await expect(targets).toHaveCount(0);
      await page.locator('.trace-head button,.read-heading button').first().click();
      await expect(code).toHaveValue('print(8 * 9)');
      const py = page.waitForEvent('download');
      await program.locator('.py-paper-tools button').click();
      const saved = await py;
      expect(saved.suggestedFilename()).toBe(id + '-' + lang + '.py');
      expect(await readFile(await saved.path(), 'utf8')).toBe('print(8 * 9)');
      const book = page.waitForEvent('download');
      await program.locator('.py-paper-tools a').click();
      const file = await book;
      expect(file.suggestedFilename()).toBe(id + '-' + lang + '.ipynb');
      const text = await readFile(await file.path(), 'utf8');
      expect(JSON.parse(text).metadata.aiwiki).toMatchObject({ paper: id, locale: lang });
      expect(text).not.toContain('print(8 * 9)');
      await program.locator('.trace-refresh button').first().click();
      await program.locator('.trace-refresh button').last().click();
      await expect(code).toHaveValue('print(8 * 9)');
      await program.locator('.trace-refresh button').first().click();
      await program.locator('.trace-refresh button').first().click();
      await expect(code).not.toHaveValue('print(8 * 9)');
      expect(requests).toEqual([]);
    },
  );
}
