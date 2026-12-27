import { expect, test } from '@playwright/test';
import { stages } from '../../src/data/study';
import { questionById } from '../../src/data/experiments';
import { studyFrames, isExample } from '../../src/lib/study-frames';

test('follow the weight, change one value, keep the selected step in Chinese', async ({ page }) => {
  await page.goto('/en/study/backprop/');
  await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
  const steps = page.locator('.trace-steps button');
  await expect(steps.first()).toBeEnabled();
  await steps.first().press('End');
  await expect(steps.last()).toHaveAttribute('aria-current', 'step');
  await page.locator('.trace-entry').fill('0.85');
  await page.locator('.trace-entry').press('Enter');
  await expect(page.locator('#example-knob')).toHaveValue('0.85');
  await expect(page.locator('.trace-result')).toContainText('0.865');
  await page.locator('[data-language-switch]').click();
  await expect(page.locator('.trace-board')).toHaveAttribute('data-phase', '3');
  await expect(page.locator('#example-knob')).toHaveValue('0.85');
  await page.getByRole('button', { name: '放大图解' }).click();
  await page.locator('#expanded-knob').press('Home');
  await expect(page.locator('dialog .trace-result')).toContainText('梯度为零');
  await page.keyboard.press('Escape');
  await expect(page.locator('dialog.trace-full')).not.toBeVisible();
  await expect(page.locator('#example-knob')).toHaveValue('-1.5');
  await page.getByRole('button', { name: '重置这个例子' }).click();
  await expect(page.locator('#example-knob')).toHaveValue('0.8');
  await expect(page).toHaveURL(/\/zh\/study\/backprop\/$/);
  await page.getByRole('button', { name: '播放步骤' }).click();
  await expect(steps.nth(1)).toHaveAttribute('aria-current', 'step', { timeout: 7800 });
  await page.getByRole('button', { name: '暂停' }).click();
  await expect(page.locator('.trace-board')).toHaveAttribute('data-state', 'paused');
  await page.locator('.trace-transcript summary').click();
  await expect(page.locator('.trace-transcript li')).toHaveCount(4);
  await page.locator('.trace-actions button').click();
  const editor = page.locator('.question-python textarea');
  await editor.fill('print(6 * 7)');
  await page.locator('.trace-actions button').click();
  await page.locator('#example-knob').press('End');
  await page.locator('.trace-actions button').click();
  await expect(editor).toHaveValue('print(6 * 7)');
  await page.locator('.question-reload').click();
  await expect(editor).toHaveValue(/w = 2\n/);
});

for (const locale of ['en', 'zh'] as const)
  test(
    locale +
      ' calculations, keyboard scrubbing and diagram labels fit on a phone, tablet and desktop',
    async ({ page }) => {
      test.setTimeout(190000);
      const errors: string[] = [];
      page.on('pageerror', (e) => errors.push(e.message));
      page.on('console', (m) => {
        if (['warning', 'error'].includes(m.type())) errors.push(m.text().slice(0, 205));
      });
      await page.emulateMedia({
        reducedMotion: 'reduce',
        colorScheme: locale === 'zh' ? 'dark' : 'light',
      });
      for (const stage of stages) {
        const q = questionById.get(stage.experiments[0]!)!;
        if (!isExample(q.id)) throw Error(stage.id);
        await page.goto(`/${locale}/study/${stage.id}/`);
        await expect(page.locator('astro-island[ssr]')).toHaveCount(0);
        await page.evaluate(() => document.fonts.ready);
        for (const width of [320, 710, 1280]) {
          await page.setViewportSize({ width, height: 900 });
          await page
            .locator('button[aria-label="Reset this example"],button[aria-label="重置这个例子"]')
            .click();
          const slider = page.locator('#example-knob');
          const tabs = page.locator('.trace-steps button');
          for (let i = 0; i < 4; i++) {
            if (i === 1) await slider.press('Home');
            if (i === 2) await slider.press('End');
            if (i) await tabs.nth(i - 1).press('ArrowRight');
            const state = studyFrames(q.id, i === 0 ? q.initial : i === 1 ? q.min : q.max, locale);
            await expect(page.locator('.trace-explain')).toContainText(state.steps[i]!);
            const overlap = await page.evaluate(() => {
              const svg = document.querySelector('.trace-board svg.study-art')!;
              const root = svg.getBoundingClientRect();
              const names = [...svg.querySelectorAll('text')].map((el) => ({
                label: el.textContent,
                rect: el.getBoundingClientRect(),
              }));
              const bad = [];
              for (const [i, { label, rect: r }] of names.entries()) {
                if (
                  r.x < root.x - 2 ||
                  r.right > root.right + 2 ||
                  r.y < root.y - 2 ||
                  r.bottom > root.bottom + 2
                )
                  bad.push(label + ' outside diagram');
                for (const { rect: b, label: other } of names.slice(i + 1))
                  if (
                    Math.min(r.right, b.right) - Math.max(r.x, b.x) > 1 &&
                    Math.min(r.bottom, b.bottom) - Math.max(r.top, b.top) > 1
                  )
                    bad.push(label + ' overlaps ' + other);
              }
              for (const el of [
                document.documentElement,
                ...document.querySelectorAll(
                  '.trace-board,.study-lab,.skill-rail,.trace-steps button,.trace-explain,.trace-adjust,.trace-actions',
                ),
              ])
                if (el.scrollWidth > el.clientWidth + 1) bad.push(el.className || 'page');
              return bad;
            });
            expect(overlap, `${stage.id} ${width} phase ${i}`).toEqual([]);
          }
        }
      }
      expect(errors).toEqual([]);
    },
  );
