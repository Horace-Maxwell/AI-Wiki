import { test, expect } from '@playwright/test';

for (const topic of [
  {
    "slug": "clip",
    "formulas": 6,
    "query": "CLIP",
    "title": {
      "en": "CLIP: matching images and text through a shared geometry",
      "zh": "CLIP：用共同几何匹配图像和文字"
    },
    "answer": {
      "en": "No; the candidate denominator changes.",
      "zh": "不会，候选分母改变。"
    },
    "source": "https://proceedings.mlr.press/v139/radford21a/radford21a.pdf",
    "bodyQuery": {
      "en": "radial",
      "zh": "径向"
    }
  },
  {
    "slug": "multimodal-fusion",
    "formulas": 6,
    "query": "TFN",
    "title": {
      "en": "Multimodal fusion: interactions, missing inputs and correlated errors",
      "zh": "多模态融合：交互、缺失输入与相关误差"
    },
    "answer": {
      "en": "No; cross-covariance contributes to total variance.",
      "zh": "不可以，交叉协方差影响总方差。"
    },
    "source": "https://ai.stanford.edu/~jngiam/papers/NgiamKhoslaKimNamLeeNg2011.pdf",
    "bodyQuery": {
      "en": "unbiased",
      "zh": "无偏"
    }
  },
  {
    "slug": "vision-language-models",
    "formulas": 6,
    "query": "VLM",
    "title": {
      "en": "Vision–language models: visual interfaces, masks and grounded answers",
      "zh": "视觉语言模型：视觉接口、mask与有依据的回答"
    },
    "answer": {
      "en": "No; its embedding can still be attended to.",
      "zh": "不会，其嵌入仍可被注意力读取。"
    },
    "source": "https://proceedings.mlr.press/v202/li23q/li23q.pdf",
    "bodyQuery": {
      "en": "autoregressive",
      "zh": "自回归"
    }
  },
  {
    "slug": "text-to-image",
    "formulas": 7,
    "query": "T2I",
    "title": {
      "en": "Text-to-image generation: conditional structure and sampling budgets",
      "zh": "文生图：条件结构与采样预算"
    },
    "answer": {
      "en": "No; cross-pixel dependence matters.",
      "zh": "不保证，像素间依赖很重要。"
    },
    "source": "https://proceedings.mlr.press/v139/ramesh21a/ramesh21a.pdf",
    "bodyQuery": {
      "en": "Gumbel",
      "zh": "Gumbel"
    }
  },
  {
    "slug": "image-editing-models",
    "formulas": 7,
    "query": "SDEdit",
    "title": {
      "en": "Generative image editing: preservation, noise and instruction strength",
      "zh": "生成式图像编辑：保留、噪声与指令强度"
    },
    "answer": {
      "en": "No; the joint prediction still conditions on the image.",
      "zh": "不会，联合预测仍以图像为条件。"
    },
    "source": "https://arxiv.org/abs/2108.01073v2",
    "bodyQuery": {
      "en": "posterior",
      "zh": "后验"
    }
  },
  {
    "slug": "controlnet",
    "formulas": 7,
    "query": "ControlNet",
    "title": {
      "en": "ControlNet: zero connections, gradient gates and spatial conditions",
      "zh": "ControlNet：零连接、梯度门与空间条件"
    },
    "answer": {
      "en": "No; it can still depend on the noisy input and biases.",
      "zh": "不会，它仍可依赖带噪输入和偏置。"
    },
    "source": "https://arxiv.org/abs/2302.05543v1",
    "bodyQuery": {
      "en": "cancellation",
      "zh": "抵消"
    }
  }
] as const) {
  test(`Multimodal publication: ${topic.slug} preserves bilingual reading and declared computations`, async ({ page }) => {
    const errors: string[] = [];
    const artifact = '012f';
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
