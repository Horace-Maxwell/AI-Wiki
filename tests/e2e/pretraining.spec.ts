import { test, expect } from '@playwright/test';

for (const topic of [
  {
    "slug": "encoder-decoder-llm",
    "formulas": 6,
    "query": "seq2seq language model",
    "title": {
      "en": "Encoder–decoder models: read the source, then write the target",
      "zh": "编码解码模型：先读输入，再写输出"
    },
    "answer": {
      "en": "The available source states.",
      "zh": "已提供的源序列状态。"
    },
    "source": "https://www.jmlr.org/papers/volume21/20-074/20-074.pdf",
    "bodyQuery": {
      "en": "softplus",
      "zh": "softplus"
    }
  },
  {
    "slug": "bert",
    "formulas": 6,
    "query": "BERT",
    "title": {
      "en": "BERT: what the pretraining examples actually contain",
      "zh": "BERT：预训练样本里究竟放了什么"
    },
    "answer": {
      "en": "80%.",
      "zh": "80%。"
    },
    "source": "https://aclanthology.org/N19-1423.pdf",
    "bodyQuery": {
      "en": "Bernoulli",
      "zh": "伯努利"
    }
  },
  {
    "slug": "gpt",
    "formulas": 6,
    "query": "GPT",
    "title": {
      "en": "GPT: pretraining, adaptation and examples in context",
      "zh": "GPT：预训练、任务适配与上下文示例"
    },
    "answer": {
      "en": "The conditioning context.",
      "zh": "作为条件的上下文。"
    },
    "source": "https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf",
    "bodyQuery": {
      "en": "commutative",
      "zh": "可交换"
    }
  },
  {
    "slug": "t5",
    "formulas": 6,
    "query": "T5",
    "title": {
      "en": "T5: turn tasks and missing spans into text",
      "zh": "T5：把任务和缺失片段都写成文本"
    },
    "answer": {
      "en": "Missing spans separated by sentinels.",
      "zh": "用哨兵分隔的缺失片段。"
    },
    "source": "https://www.jmlr.org/papers/volume21/20-074/20-074.pdf",
    "bodyQuery": {
      "en": "nonadjacent",
      "zh": "不相邻"
    }
  },
  {
    "slug": "pretraining-objectives",
    "formulas": 6,
    "query": "pretraining loss",
    "title": {
      "en": "Pretraining objectives: compare the information before the loss",
      "zh": "预训练目标：先比较信息，再比较损失"
    },
    "answer": {
      "en": "No, visible evidence and target units differ.",
      "zh": "不能，可见信息和目标单位不同。"
    },
    "source": "https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf",
    "bodyQuery": {
      "en": "pairwise",
      "zh": "两两"
    }
  },
  {
    "slug": "next-token-prediction",
    "formulas": 6,
    "query": "NTP",
    "title": {
      "en": "Next-token prediction: boundaries are part of the target",
      "zh": "下一词元预测：边界也是目标的一部分"
    },
    "answer": {
      "en": "Use matching boundary targets and a document-aware attention mask.",
      "zh": "同时处理边界目标和区分文档的注意力掩码。"
    },
    "source": "https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf",
    "bodyQuery": {
      "en": "geometric",
      "zh": "几何"
    }
  },
  {
    "slug": "masked-language-modeling",
    "formulas": 6,
    "query": "MLM",
    "title": {
      "en": "Masked language modeling: what remains visible changes the score",
      "zh": "掩码语言建模：留下什么，分数就会改变"
    },
    "answer": {
      "en": "Neither the original joint nor all its conditionals.",
      "zh": "不保证原联合分布或它的所有条件分布。"
    },
    "source": "https://aclanthology.org/N19-1423.pdf",
    "bodyQuery": {
      "en": "morphology",
      "zh": "词形"
    }
  }
] as const) {
  test(`Pretraining publication: ${topic.slug} preserves bilingual reading and declared computations`, async ({ page }) => {
    const errors: string[] = [];
    const artifact = '012i';
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (['error', 'warning'].includes(message.type())) errors.push(message.text()); });
    for (const locale of ['zh', 'en'] as const) {
      await page.setViewportSize({ width: 1536, height: 1024 });
      expect((await page.goto(`/${locale}/wiki/${topic.slug}/`))?.status()).toBe(200);
      await expect(page.locator('h1')).toHaveText(topic.title[locale]);
      expect(await page.title()).toContain(topic.title[locale]);
      await expect(page.locator('.article-prose h2[id]')).toHaveCount(6);
      if (topic.slug === 'bert') await expect(page.locator('#intuition')).toHaveText(locale === 'zh' ? '标签参与预测，不代表输入一定被遮住' : 'A prediction target need not be masked');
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
