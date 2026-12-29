import { test, expect } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { readFileSync } from 'node:fs';
import { trainingNotebook } from '../../src/lib/training-notebook';
import { pythonSnapshot } from '../../src/lib/tiny-snapshot';
import { corpora, readData } from '../../src/lib/tiny-gpt';
const code = readFileSync('public/examples/tiny-gpt.py', 'utf8');
for (const lang of ['en', 'zh'] as const) {
  test(
    'download the fixed notebook and replay a personal experiment in ' + lang,
    async ({ page, request }) => {
      const data = readData(corpora[1]!);
      if (typeof data === 'string') throw Error(data);
      const prompt = '红色 的 球';
      const rates = [0.003, 0.01, 0.1];
      await page.addInitScript(
        (payload) => sessionStorage.setItem('ai-wiki:tiny-gpt:1', JSON.stringify(payload)),
        { lines: corpora[1]!, schedule: rates, rate: 0.03, query: prompt },
      );
      const href = `/${lang}/examples/tiny-gpt.ipynb`;
      const starter = await request.get(href);
      expect(starter.ok()).toBeTruthy();
      expect(await starter.json()).toEqual(trainingNotebook(code, lang));
      await page.goto(`/${lang}/explainers/train-gpt/?step=train#jupyter`);
      const notebook = page.locator('#jupyter');
      await expect(notebook).toHaveCount(1);
      await expect(page.locator('#notebook')).toHaveCount(1);
      const button = notebook.locator('[data-book-download]');
      await expect(button).toContainText('3');
      await expect(notebook.locator('a')).toHaveAttribute('href', href);
      await page.locator('.gpt-python textarea').fill('print("editor scratch")');
      const checkDownload = async (schedule: number[]) => {
        const [file] = await Promise.all([page.waitForEvent('download'), button.click()]);
        expect(file.suggestedFilename()).toBe(`tiny-gpt-${lang}-step-${schedule.length}.ipynb`);
        const actual = JSON.parse(await readFile(await file.path(), 'utf8'));
        expect(actual).toEqual(
          trainingNotebook(pythonSnapshot(code, data, prompt, schedule), lang),
        );
        await expect(page.locator('.gpt-python textarea')).toHaveValue('print("editor scratch")');
      };
      await checkDownload(rates);
      // Move back from the notebook at the bottom of the page before the single training click.
      const single = page.locator('[data-single]');
      await page.evaluate(() => document.fonts.ready.then(() => undefined));
      await single.evaluate((el) => el.scrollIntoView({ behavior: 'instant', block: 'center' }));
      await expect(single).toBeInViewport({ ratio: 1 });
      await single.click();
      await expect(button).toContainText('4');
      await checkDownload([...rates, 0.03]);
      for (const width of [1100, 781, 630, 390, 320]) {
        await page.setViewportSize({ width, height: 860 });
        expect(
          await notebook.evaluate(
            (n) =>
              n.scrollWidth <= n.clientWidth + 1 &&
              document.documentElement.scrollWidth <= innerWidth,
          ),
        ).toBeTruthy();
      }
      const [original] = await Promise.all([
        page.waitForEvent('download'),
        notebook.locator('a').click(),
      ]);
      expect(original.suggestedFilename()).toBe(`tiny-gpt-${lang}.ipynb`);
      expect(JSON.parse(await readFile(await original.path(), 'utf8'))).toEqual(
        trainingNotebook(code, lang),
      );
    },
  );
}
