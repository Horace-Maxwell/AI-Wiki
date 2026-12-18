import { test, expect } from '@playwright/test';

for (const topic of [
  {
    "slug": "recommendation-systems",
    "formulas": 4,
    "query": "recommendation systems",
    "title": {
      "en": "Recommender systems: ranking cannot recover a missing candidate",
      "zh": "推荐系统：排序救不回遗漏的候选"
    },
    "answer": {
      "en": "No; the candidate pool sets a ceiling on recall.",
      "zh": "不能；候选集限制了召回上限。"
    },
    "source": "https://www.stat.osu.edu/~dmsl/Koren_2009.pdf",
    "bodyQuery": {
      "en": "retrospectively",
      "zh": "补录"
    }
  },
  {
    "slug": "collaborative-filtering",
    "formulas": 5,
    "query": "collaborative filtering",
    "title": {
      "en": "Collaborative filtering: whose ratings make two items alike?",
      "zh": "协同过滤：谁的评分让两个物品相似？"
    },
    "answer": {
      "en": "Zero adds a measured opinion and changes means and similarities.",
      "zh": "零会加入一条评分意见，改变均值和相似度。"
    },
    "source": "https://files.grouplens.org/papers/www10_sarwar.pdf",
    "bodyQuery": {
      "en": "convex",
      "zh": "凸组合"
    }
  },
  {
    "slug": "matrix-factorization-recsys",
    "formulas": 6,
    "query": "matrix factorization recsys",
    "title": {
      "en": "Matrix factorization: fit the ratings you actually observed",
      "zh": "推荐矩阵分解：拟合真正观察到的评分"
    },
    "answer": {
      "en": "No; it adds errors on every formerly missing entry.",
      "zh": "不能；它给每个原缺失项新增误差。"
    },
    "source": "https://www.stat.osu.edu/~dmsl/Koren_2009.pdf",
    "bodyQuery": {
      "en": "orthogonal",
      "zh": "正交"
    }
  },
  {
    "slug": "implicit-feedback",
    "formulas": 6,
    "query": "implicit feedback",
    "title": {
      "en": "Implicit feedback: a count changes confidence, not the preference label",
      "zh": "隐式反馈：次数改变置信权重，不改变偏好标签"
    },
    "answer": {
      "en": "Both are 1; their confidence weights can differ.",
      "zh": "都为1；置信权重可以不同。"
    },
    "source": "https://yifanhu.net/PUB/cf.pdf",
    "bodyQuery": {
      "en": "autoplay",
      "zh": "自动播放"
    }
  },
  {
    "slug": "content-based-recommendation",
    "formulas": 5,
    "query": "content based recommendation",
    "title": {
      "en": "Content-based recommendation: what can the item description tell you?",
      "zh": "内容推荐：物品描述能告诉你什么？"
    },
    "answer": {
      "en": "No; identical inputs give identical scores in this model.",
      "zh": "不能；该模型对相同输入给出相同分数。"
    },
    "source": "https://cs.fit.edu/~pkc/apweb/related/pazzani07aw.pdf",
    "bodyQuery": {
      "en": "intercept",
      "zh": "截距"
    }
  },
  {
    "slug": "factorization-machines",
    "formulas": 6,
    "query": "factorization machines",
    "title": {
      "en": "Factorization machines: learn interactions without a coefficient for every pair",
      "zh": "因子分解机：用共享向量学习特征交互"
    },
    "answer": {
      "en": "The interaction gradient is then zero, so those factors cannot start learning.",
      "zh": "此时交互梯度为零，潜因子无法开始学习。"
    },
    "source": "https://www.ismll.uni-hildesheim.de/pub/pdfs/Rendle2010FM.pdf",
    "bodyQuery": {
      "en": "diagonal",
      "zh": "对角"
    }
  }
] as const) {
  test(`Recommendation publication: ${topic.slug} preserves bilingual reading and declared computations`, async ({ page }) => {
    const errors: string[] = [];
    const artifact = '014c';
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
