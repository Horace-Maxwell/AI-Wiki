import { test, expect } from '@playwright/test';

for (const topic of [
  {
    "slug": "policy-gradients",
    "formulas": 6,
    "query": "policy gradient theorem",
    "title": {
      "zh": "策略梯度：给动作概率求导",
      "en": "Policy gradients: differentiate action probabilities"
    },
    "answer": {
      "zh": "0.9，保留奖励在总目标中的时间权重。",
      "en": "0.9, retaining its time weight in the total objective."
    },
    "source": "https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf",
    "bodyQuery": {
      "en": "nonintegrable",
      "zh": "不可积回报"
    }
  },
  {
    "slug": "reinforce",
    "formulas": 5,
    "query": "Monte Carlo policy gradient",
    "title": {
      "zh": "REINFORCE：用完整回合调整动作概率",
      "en": "REINFORCE: adjust action probabilities from complete episodes"
    },
    "answer": {
      "zh": "0.2，因为两个动作产生相同梯度0.16。",
      "en": "0.2, because both actions produce gradient0.16."
    },
    "source": "https://doi.org/10.1007/BF00992696",
    "bodyQuery": {
      "en": "cross-fitting",
      "zh": "交叉拟合"
    }
  },
  {
    "slug": "actor-critic",
    "formulas": 6,
    "query": "actor critic",
    "title": {
      "zh": "Actor–Critic：策略学习和价值学习怎样配合",
      "en": "Actor–critic: coordinate policy and value learning"
    },
    "answer": {
      "zh": "1.6，终止切断自举。",
      "en": "1.6, because termination removes bootstrap."
    },
    "source": "https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf",
    "bodyQuery": {
      "en": "lagging",
      "zh": "过时"
    }
  },
  {
    "slug": "advantage-estimation",
    "formulas": 6,
    "query": "GAE",
    "title": {
      "zh": "优势估计：把一串TD误差加起来",
      "en": "Advantage estimation: accumulate a sequence of TD errors"
    },
    "answer": {
      "zh": "保留末值自举，切断到重置后回合的残差链。",
      "en": "Keep endpoint bootstrap and stop the residual chain before the reset episode."
    },
    "source": "https://arxiv.org/pdf/1506.02438v6",
    "bodyQuery": {
      "en": "telescoping",
      "zh": "望远镜"
    }
  },
  {
    "slug": "trpo",
    "formulas": 6,
    "query": "trust region policy optimization",
    "title": {
      "zh": "TRPO：先找更新方向，再检查分布变化",
      "en": "TRPO: find an update direction, then check the distribution change"
    },
    "answer": {
      "zh": "不能，稀有状态的大变化可被较小权重掩盖。",
      "en": "No; a rare state can have a large change with a small weight."
    },
    "source": "https://proceedings.mlr.press/v37/schulman15.pdf",
    "bodyQuery": {
      "en": "singular",
      "zh": "近奇异"
    }
  },
  {
    "slug": "ppo",
    "formulas": 6,
    "query": "PPO-Clip",
    "title": {
      "zh": "PPO：剪切代理目标，不是把策略锁在区间内",
      "en": "PPO: clip a surrogate, not the policy itself"
    },
    "answer": {
      "zh": "-2.6，min保留坏方向的惩罚。",
      "en": "-2.6, because min retains the harmful-direction penalty."
    },
    "source": "https://arxiv.org/pdf/1707.06347v2",
    "bodyQuery": {
      "en": "denominator",
      "zh": "投影回区间"
    }
  }
] as const) {
  test(`Policy optimization publication: ${topic.slug} preserves bilingual reading and declared computations`, async ({ page }) => {
    const errors: string[] = [];
    const artifact = '015b';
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
