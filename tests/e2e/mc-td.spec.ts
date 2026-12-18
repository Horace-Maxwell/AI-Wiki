import { test, expect } from '@playwright/test';

for (const topic of [
  {
    "slug": "monte-carlo-rl",
    "formulas": 6,
    "query": "Monte Carlo RL",
    "title": {
      "en": "Monte Carlo learning: count complete returns, not just visits",
      "zh": "蒙特卡洛学习：统计完整回报，先说清怎么算访问"
    },
    "answer": {
      "en": "The return after its earliest occurrence in that episode.",
      "zh": "该回合中最早出现位置之后的回报。"
    },
    "source": "https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf",
    "bodyQuery": {
      "en": "denominator",
      "zh": "分母"
    }
  },
  {
    "slug": "temporal-difference",
    "formulas": 6,
    "query": "TD(0)",
    "title": {
      "en": "Temporal-difference learning: update before the ending",
      "zh": "时序差分：结局没到，也能更新估计"
    },
    "answer": {
      "en": "No; retain the continuation estimate under the continuing-task interpretation.",
      "zh": "不应；按持续任务解释保留后续价值估计。"
    },
    "source": "https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf",
    "bodyQuery": {
      "en": "variance",
      "zh": "方差"
    }
  },
  {
    "slug": "sarsa",
    "formulas": 6,
    "query": "SARSA",
    "title": {
      "en": "SARSA: learn from the action you actually take next",
      "zh": "SARSA：用真正要执行的下一动作学习"
    },
    "answer": {
      "en": "0.9, using the sampled action.",
      "zh": "0.9，采用已采样动作。"
    },
    "source": "https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf",
    "bodyQuery": {
      "en": "maximum",
      "zh": "最大"
    }
  },
  {
    "slug": "n-step-returns",
    "formulas": 6,
    "query": "n-step returns",
    "title": {
      "en": "N-step returns: wait for rewards, then bootstrap",
      "zh": "n步回报：先等几步奖励，再接上估计"
    },
    "answer": {
      "en": "Flush them using rewards through termination, with zero terminal continuation.",
      "zh": "用截至终止的奖励补完更新，终止后续价值为零。"
    },
    "source": "https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf",
    "bodyQuery": {
      "en": "buffer",
      "zh": "缓冲区"
    }
  },
  {
    "slug": "eligibility-traces",
    "formulas": 6,
    "query": "eligibility traces",
    "title": {
      "en": "Eligibility traces: which earlier visits still receive credit?",
      "zh": "资格迹：哪些较早访问还会分到这次误差？"
    },
    "answer": {
      "en": "1; the previous trace is replaced.",
      "zh": "1，替换先前的迹。"
    },
    "source": "https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf",
    "bodyQuery": {
      "en": "probability",
      "zh": "概率"
    }
  },
  {
    "slug": "td-lambda",
    "formulas": 7,
    "query": "TD(lambda)",
    "title": {
      "en": "TD(lambda): the conditions behind two views",
      "zh": "TD(lambda)：两种视角相等，需要什么条件？"
    },
    "answer": {
      "en": "No; changed intermediate values generally change the later TD errors.",
      "zh": "不等；中间价值改变，后续TD误差通常也改变。"
    },
    "source": "https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf",
    "bodyQuery": {
      "en": "geometric",
      "zh": "几何"
    }
  }
] as const) {
  test(`MC-TD publication: ${topic.slug} preserves bilingual reading and declared computations`, async ({ page }) => {
    const errors: string[] = [];
    const artifact = '014h';
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (['error', 'warning'].includes(message.type())) errors.push(message.text()); });
    for (const locale of ['zh', 'en'] as const) {
      await page.setViewportSize({ width: 1536, height: 1024 });
      expect((await page.goto(`/${locale}/wiki/${topic.slug}/`))?.status()).toBe(200);
      await expect(page.locator('h1')).toHaveText(topic.title[locale]);
      expect(await page.title()).toContain(topic.title[locale]);
      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
      await expect(page.locator('.article-prose .katex-display')).toHaveCount(topic.formulas);
      await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
      await expect(page.locator(`.article-prose a[href*="${topic.source}"]`)).not.toHaveCount(0);
      const text = await page.locator('.article-prose p, .article-prose li').evaluateAll(nodes => nodes.map(node => {
        const copy = node.cloneNode(true) as HTMLElement; copy.querySelectorAll('pre, code, .katex').forEach(child => child.remove()); return copy.textContent;
      }).join(' '));
      expect(text).not.toContain('**');
      await page.screenshot({ path: `/tmp/aiwiki-${artifact}-${topic.slug}-${locale}-article-desktop.png` });
      await page.locator('astro-island:not([ssr]) .article-actions button').first().focus(); // wait for hydration so the click handler exists
      await page.keyboard.press('Enter');
      await expect(page.locator('#prerequisites')).toBeInViewport();
      const prerequisite = page.locator('#prerequisites a[href*="/wiki/"]').first();
      const prerequisitePath = await prerequisite.getAttribute('href');
      expect(prerequisitePath).toMatch(new RegExp(`^/${locale}/wiki/`));
      await prerequisite.click();
      await expect(page).toHaveURL(new URL(prerequisitePath!, page.url()).href);
      await expect(page.locator('h1')).not.toHaveText('');
      await page.goto(`/${locale}/wiki/${topic.slug}/`);
      await page.locator('.article-tabs a[href="#theory"]').focus();
      await page.keyboard.press('Enter');
      await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/#theory$`));
      await page.getByRole('radio', { name: topic.answer[locale], exact: true }).check();
      await page.getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true }).click();
      await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
      const pre = page.locator('.article-prose pre[data-language="python"]');
      const code = await pre.locator('code').textContent();
      await page.evaluate(() => {
        Object.defineProperty(navigator, 'clipboard', { configurable: true, value: {
          writeText: async (value: string) => { (window as Window & { __copiedCode?: string }).__copiedCode = value; }
        }});
      });
      await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
      expect(await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode)).toBe(code);
      await page.locator('[data-language-switch]').click();
      await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/${topic.slug}/#theory$`));
      await page.goto(`/${locale}/wiki/${topic.slug}/`);
      for (const width of [390, 768, 1536]) {
        await page.setViewportSize({ width, height: 1024 }); await page.evaluate(() => window.scrollTo(0, 0));
        if (width === 390) await page.screenshot({ path: `/tmp/aiwiki-${artifact}-${topic.slug}-${locale}-article-mobile.png` });
        for (const element of await page.locator('.article-prose .katex-display, .article-prose table, .article-prose pre').all()) {
          await element.scrollIntoViewIfNeeded();
          expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
        }
        const img = page.locator('.article-prose figure:not([data-anim]) img'); await img.scrollIntoViewIfNeeded();
        const figureWidth = await page.locator('.article-prose figure:not([data-anim])').evaluate(node => node.getBoundingClientRect().width);
        const proseWidth = await page.locator('.article-prose').evaluate(node => node.getBoundingClientRect().width);
        expect(figureWidth).toBeGreaterThanOrEqual(proseWidth - 1);
        await expect.poll(() => img.evaluate((node: HTMLImageElement) => node.complete && node.naturalWidth > 0)).toBe(true);
        await expect.poll(() => img.evaluate((node: HTMLImageElement) => new URL(node.currentSrc).pathname)).toBe(`/examples/generative/${topic.slug}/${locale}${width === 390 ? '-mobile' : ''}.svg`);
        const clipped = await img.evaluate(async (node: HTMLImageElement) => {
          const raw = await (await fetch(node.currentSrc)).text();
          const parsed = new DOMParser().parseFromString(raw, 'image/svg+xml').documentElement;
          const svg = document.importNode(parsed, true) as unknown as SVGSVGElement;
          svg.style.position = 'absolute'; svg.style.left = '-10000px'; svg.style.visibility = 'hidden'; document.body.append(svg);
          const result: string[] = [];
          try {
            const texts = [...svg.querySelectorAll('text')];
            for (const font of ['Arial', 'sans-serif', 'serif', 'monospace']) {
              texts.forEach(text => { text.style.fontFamily = font; }); await document.fonts.ready;
              for (const text of texts) {
                const box = text.getBBox(); const view = svg.viewBox.baseVal;
                if (box.x < 0 || box.y < 0 || box.x + box.width > view.width || box.y + box.height > view.height) result.push(`${font}: ${text.textContent}`);
              }
            }
          } finally { svg.remove(); }
          return result;
        });
        expect(clipped).toEqual([]);
        if (width !== 768) {
          const figure = page.locator('.article-prose figure:not([data-anim])');
          const height = await figure.evaluate(node => Math.ceil(node.getBoundingClientRect().height));
          await page.setViewportSize({ width, height: height + 180 });
          await figure.evaluate(node => window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90));
          expect(await figure.evaluate(node => node.getBoundingClientRect().top)).toBeGreaterThanOrEqual(89);
          await figure.screenshot({ path: `/tmp/aiwiki-${artifact}-${topic.slug}-${locale}-article-figure-${width}.png` });
          await page.setViewportSize({ width, height: 1024 });
        }
        if (width === 390) {
          // Confirm actual horizontal scroll where a displayed formula needs it.
          const scrolling = await page.locator('.article-prose .katex-display').evaluateAll(nodes => nodes.map(node => {
            const element = node as HTMLElement; const overflow = element.scrollWidth > element.clientWidth + 1;
            if (!overflow) return null;
            element.scrollLeft = 30;
            return { overflowX: getComputedStyle(element).overflowX, moved: element.scrollLeft > 0 };
          }).filter(Boolean));
          for (const value of scrolling) { expect(value?.overflowX).toBe('auto'); expect(value?.moved).toBe(true); }
        }
      }
      await page.goto(`/${locale}/`);
      await page.getByRole('button', { name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia', exact: true }).click();
      await page.getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true }).fill(topic.query);
      await page.locator(`.search-results a[href="/${locale}/wiki/${topic.slug}/"]`).click();
      await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/$`));
      // These terms appear only in the body, not in titles, aliases or description.
      await page.goto(`/${locale}/`);
      await page.getByRole('button', { name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia', exact: true }).click();
      await page.getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true }).fill(topic.bodyQuery[locale]);
      const target = page.locator(`.search-results a[href="/${locale}/wiki/${topic.slug}/"]`);
      const more = page.getByRole('button', { name: locale === 'zh' ? '加载更多结果' : 'Load more results', exact: true });
      // The initial catalogue fetch can finish after typing; await a usable state,
      // not only a transient idle flag before the full-text engine is ready.
      for (let batch = 0; batch < 30; batch++) {
        await expect.poll(async () => await target.count() > 0 || (await more.count() > 0 && await more.isEnabled())).toBe(true);
        if (await target.count() > 0) break;
        const before = await page.locator('.search-results a').count();
        await more.click();
        await expect.poll(async () => await target.count() > 0 || await page.locator('.search-results a').count() > before).toBe(true);
      }
      await target.click();
      await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/$`));
    }
    expect(errors).toEqual([]);
  });
}
