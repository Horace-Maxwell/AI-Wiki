import { test, expect } from '@playwright/test';

for (const topic of [
  {
    "slug": "vector-databases",
    "formulas": 5,
    "query": "vector databases",
    "title": {
      "en": "Vector databases: a nearest neighbor is only one part of the job",
      "zh": "向量数据库：找到近邻只是工作的一部分"
    },
    "answer": {
      "en": "Equal dimensions do not guarantee a shared coordinate system.",
      "zh": "维度相同不保证坐标含义一致。"
    },
    "source": "https://www.cs.purdue.edu/homes/csjgwang/pubs/SIGMOD21_Milvus.pdf",
    "bodyQuery": {
      "en": "replication",
      "zh": "复制"
    }
  },
  {
    "slug": "chunking",
    "formulas": 5,
    "query": "chunking",
    "title": {
      "en": "Chunking: where did the rest of the evidence go?",
      "zh": "文本分块：证据的另一半去哪了？"
    },
    "answer": {
      "en": "No; redundant chunks may consume the budget before all evidence fits.",
      "zh": "不能；重复块可能先耗尽预算。"
    },
    "source": "https://arxiv.org/pdf/2312.06648v1",
    "bodyQuery": {
      "en": "abbreviations",
      "zh": "缩写"
    }
  },
  {
    "slug": "query-expansion",
    "formulas": 5,
    "query": "query expansion",
    "title": {
      "en": "Query expansion: add vocabulary without changing the question",
      "zh": "查询扩展：补上词汇，别换掉问题"
    },
    "answer": {
      "en": "No; it steers retrieval, which must return actual sources.",
      "zh": "不能；它引导检索，证据仍要回到真实来源。"
    },
    "source": "https://nlp.stanford.edu/IR-book/pdf/irbookonlinereading.pdf",
    "bodyQuery": {
      "en": "negation",
      "zh": "否定"
    }
  },
  {
    "slug": "rag",
    "formulas": 6,
    "query": "rag",
    "title": {
      "en": "Retrieval-augmented generation: who supplies the answer?",
      "zh": "检索增强生成：答案究竟由谁提供？"
    },
    "answer": {
      "en": "No; their sum and product expressions coincide at length one.",
      "zh": "不一定；长度为一时，两种求和与乘积形式相同。"
    },
    "source": "https://arxiv.org/pdf/2005.11401v1",
    "bodyQuery": {
      "en": "oracle",
      "zh": "理想"
    }
  },
  {
    "slug": "rag-evaluation",
    "formulas": 5,
    "query": "rag evaluation",
    "title": {
      "en": "RAG evaluation: a faithful answer can still be wrong",
      "zh": "RAG评估：忠于材料的答案也可能是错的"
    },
    "answer": {
      "en": "High faithfulness, low current factual correctness.",
      "zh": "忠实性高，当前事实正确性低。"
    },
    "source": "https://arxiv.org/pdf/2309.15217v1",
    "bodyQuery": {
      "en": "Bernoulli",
      "zh": "伯努利"
    }
  },
  {
    "slug": "graph-rag",
    "formulas": 5,
    "query": "graph rag",
    "title": {
      "en": "GraphRAG: asking about a whole collection",
      "zh": "GraphRAG：向整份资料集提问"
    },
    "answer": {
      "en": "No; extraction and summaries may already have omitted evidence.",
      "zh": "不能；抽取和摘要可能早已遗漏证据。"
    },
    "source": "https://arxiv.org/pdf/2404.16130v1",
    "bodyQuery": {
      "en": "Bell",
      "zh": "贝尔"
    }
  },
  {
    "slug": "retrieval-feedback",
    "formulas": 6,
    "query": "retrieval feedback",
    "title": {
      "en": "Retrieval feedback: learning from a judgment, not a rank",
      "zh": "检索反馈：从判断学习，而非相信排名"
    },
    "answer": {
      "en": "Re-ranking already labeled documents can inflate apparent improvement.",
      "zh": "把已标注文档排高会夸大表面改善。"
    },
    "source": "https://nlp.stanford.edu/IR-book/pdf/irbookonlinereading.pdf",
    "bodyQuery": {
      "en": "curiosity",
      "zh": "好奇"
    }
  }
] as const) {
  test(`RAG systems publication: ${topic.slug} preserves bilingual reading and declared computations`, async ({ page }) => {
    const errors: string[] = [];
    const artifact = '014b';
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
