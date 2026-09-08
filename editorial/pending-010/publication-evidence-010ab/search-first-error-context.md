# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: word-vectors.spec.ts >> Word-vector publication: glove preserves bilingual reading and declared computations
- Location: tests/e2e/word-vectors.spec.ts:62:3

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: true
Received: false

Call Log:
- Timeout 5000ms exceeded while waiting on the predicate
```

# Page snapshot

```yaml
- generic [ref=f7e1]:
  - link "跳至正文" [ref=f7e2] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=f7e3]:
    - link "AI Wiki" [ref=f7e4] [cursor=pointer]:
      - /url: /zh/
    - navigation "主导航" [ref=f7e5]:
      - link "百科" [ref=f7e6] [cursor=pointer]:
        - /url: /zh/
      - link "历史" [ref=f7e7] [cursor=pointer]:
        - /url: /zh/history/
      - link "学习路线" [ref=f7e8] [cursor=pointer]:
        - /url: /zh/paths/
      - link "实验室" [ref=f7e9] [cursor=pointer]:
        - /url: /zh/labs/
    - button "搜索百科" [ref=f7e10] [cursor=pointer]:
      - generic [ref=f7e14]: 搜索概念、算法、论文…
      - generic [ref=f7e15]: ⌘ K
    - link "中文 / EN" [ref=f7e16] [cursor=pointer]:
      - /url: /en/
      - generic [ref=f7e17]: 中文
      - generic [ref=f7e18]: /
      - generic [ref=f7e19]: EN
  - complementary "知识目录" [ref=f7e20]:
    - link "知识目录" [ref=f7e21] [cursor=pointer]:
      - /url: /zh/catalogue/
    - navigation [ref=f7e26]:
      - link "导读与基础" [ref=f7e28] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=computing
      - link "历史与思想" [ref=f7e33] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=history
      - link "数学与计算" [ref=f7e39] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=math
      - link "符号主义" [ref=f7e45] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=symbolic
      - link "机器学习" [ref=f7e51] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=ml
      - link "深度学习" [ref=f7e57] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=neural
      - link "语言与多模态" [ref=f7e63] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=nlp
      - link "智能体与机器人" [ref=f7e69] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=robotics
      - link "工程与应用" [ref=f7e74] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=systems
      - link "安全与社会" [ref=f7e79] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=safety
    - generic [ref=f7e84]:
      - link "我的学习" [ref=f7e85] [cursor=pointer]:
        - /url: /zh/learning/
      - link "参考资料" [ref=f7e88] [cursor=pointer]:
        - /url: /zh/sources/
      - link "版本与内容进度" [ref=f7e91] [cursor=pointer]:
        - /url: /zh/edition/
  - main [ref=f7e92]:
    - generic [ref=f7e93]:
      - heading "人工智能，全景知识库" [level=1] [ref=f7e94]
      - paragraph [ref=f7e95]: 了解 AI 怎样发展、怎样工作，以及怎样把它用好。
      - generic [ref=f7e96]:
        - link "从零开始" [ref=f7e97] [cursor=pointer]:
          - /url: /zh/paths/#foundations
        - link "浏览全部主题" [ref=f7e98] [cursor=pointer]:
          - /url: /zh/catalogue/
    - generic [ref=f7e99]:
      - generic [ref=f7e100]:
        - generic [ref=f7e101]:
          - heading "知识体系" [level=2] [ref=f7e102]
          - generic [ref=f7e103]:
            - link "目录" [ref=f7e104] [cursor=pointer]:
              - /url: /zh/catalogue/
            - link "关联图" [ref=f7e107] [cursor=pointer]:
              - /url: /zh/graph/
        - generic [ref=f7e111]:
          - link "01 历史与思想 AI 的起源、发展与重要思想流派" [ref=f7e112] [cursor=pointer]:
            - /url: /zh/catalogue/?group=0
            - generic [ref=f7e113]: "01"
            - generic [ref=f7e114]:
              - heading "历史与思想" [level=3] [ref=f7e115]
              - paragraph [ref=f7e116]: AI 的起源、发展与重要思想流派
          - link "02 数学与计算 理解算法的语言与计算基础" [ref=f7e117] [cursor=pointer]:
            - /url: /zh/catalogue/?group=1
            - generic [ref=f7e118]: "02"
            - generic [ref=f7e119]:
              - heading "数学与计算" [level=3] [ref=f7e120]
              - paragraph [ref=f7e121]: 理解算法的语言与计算基础
          - link "03 搜索、推理与学习 从规则到数据：学习与推理方法" [ref=f7e122] [cursor=pointer]:
            - /url: /zh/catalogue/?group=2
            - generic [ref=f7e123]: "03"
            - generic [ref=f7e124]:
              - heading "搜索、推理与学习" [level=3] [ref=f7e125]
              - paragraph [ref=f7e126]: 从规则到数据：学习与推理方法
          - link "04 神经网络与生成模型 从感知到生成：深度模型与前沿架构" [ref=f7e127] [cursor=pointer]:
            - /url: /zh/catalogue/?group=3
            - generic [ref=f7e128]: "04"
            - generic [ref=f7e129]:
              - heading "神经网络与生成模型" [level=3] [ref=f7e130]
              - paragraph [ref=f7e131]: 从感知到生成：深度模型与前沿架构
          - link "05 工程与现实应用 系统构建、部署与行业实践" [ref=f7e132] [cursor=pointer]:
            - /url: /zh/catalogue/?group=4
            - generic [ref=f7e133]: "05"
            - generic [ref=f7e134]:
              - heading "工程与现实应用" [level=3] [ref=f7e135]
              - paragraph [ref=f7e136]: 系统构建、部署与行业实践
          - link "06 安全、社会与前沿 风险、伦理与未来发展方向" [ref=f7e137] [cursor=pointer]:
            - /url: /zh/catalogue/?group=5
            - generic [ref=f7e138]: "06"
            - generic [ref=f7e139]:
              - heading "安全、社会与前沿" [level=3] [ref=f7e140]
              - paragraph [ref=f7e141]: 风险、伦理与未来发展方向
      - complementary [ref=f7e142]:
        - heading "从一个问题开始" [level=2] [ref=f7e143]
        - link "人工智能是怎么诞生的？" [ref=f7e144] [cursor=pointer]:
          - /url: /zh/wiki/ai-origins/
        - link "注意力机制在计算什么？" [ref=f7e147] [cursor=pointer]:
          - /url: /zh/wiki/transformer/
        - link "模型为什么会犯错？" [ref=f7e150] [cursor=pointer]:
          - /url: /zh/wiki/model-evaluation/
    - generic [ref=f7e153]:
      - heading "历史坐标" [level=2] [ref=f7e154]
      - generic [ref=f7e155]:
        - link [ref=f7e156] [cursor=pointer]:
          - /url: /zh/history/#dartmouth
          - strong [ref=f7e157]: "1956"
          - text: 达特茅斯夏季研究项目
        - link [ref=f7e158] [cursor=pointer]:
          - /url: /zh/history/#backprop-1986
          - strong [ref=f7e159]: "1986"
          - text: 反向传播的推广
        - link [ref=f7e160] [cursor=pointer]:
          - /url: /zh/history/#alexnet
          - strong [ref=f7e161]: "2012"
          - text: AlexNet
        - link [ref=f7e162] [cursor=pointer]:
          - /url: /zh/history/#transformer
          - strong [ref=f7e163]: "2017"
          - text: Transformer
    - generic [ref=f7e164]:
      - link [ref=f7e165] [cursor=pointer]:
        - /url: /zh/paths/
        - generic [ref=f7e169]:
          - strong [ref=f7e170]: 选择学习路线 →
          - paragraph [ref=f7e171]: 按基础和目标选择章节，配合练习学习
      - link [ref=f7e172] [cursor=pointer]:
        - /url: /zh/labs/
        - generic [ref=f7e176]:
          - strong [ref=f7e177]: 进入交互实验 →
          - paragraph [ref=f7e178]: 调一调参数，看看计算结果怎样变化
    - generic [ref=f7e179]:
      - generic [ref=f7e180]: 持续编写中 · 495 篇可读正文 · 事实截点 2026-09-04
      - link "查看完整覆盖与审校状态 →" [ref=f7e181] [cursor=pointer]:
        - /url: /zh/edition/
  - dialog "搜索百科" [ref=f7e183]:
    - generic [ref=f7e184]:
      - textbox "搜索词" [active] [ref=f7e188]:
        - /placeholder: 试试 Transformer、反向传播、A*…
        - text: 掩码
      - button "关闭搜索" [ref=f7e189] [cursor=pointer]:
        - generic [ref=f7e190]: Esc
    - generic [ref=f7e191]:
      - combobox "领域筛选" [ref=f7e192]:
        - option "所有领域" [selected]
        - option "AI 历史、思想、人物与机构"
        - option "线性代数、微积分与数值计算"
        - option "概率、统计与信息论"
        - option "编程、计算机科学与数据基础"
        - option "符号主义、搜索、推理与规划"
        - option "经典统计机器学习"
        - option "神经网络基础"
        - option "深度网络架构、优化与训练"
        - option "表示学习、无监督与自监督"
        - option "计算机视觉"
        - option "自然语言处理"
        - option "语音、音频与音乐"
        - option "生成建模与多模态"
        - option "大语言模型、对齐与推理"
        - option "检索、推荐与知识图谱"
        - option "强化学习与决策"
        - option "智能体与多智能体"
        - option "机器人、控制与具身智能"
        - option "因果、可解释性与不确定性"
        - option "AI 系统、算力与工程"
        - option "行业应用与案例"
        - option "数据集、评测与实验方法"
        - option "安全、伦理、治理与社会"
        - option "其他范式与研究前沿"
      - combobox "难度筛选" [ref=f7e193]:
        - option "所有难度" [selected]
        - option "入门"
        - option "进阶"
        - option "研究"
      - combobox "内容状态" [ref=f7e194]:
        - option "所有主题" [selected]
        - option "已有正文"
        - option "待编写主题"
    - generic [ref=f7e195]:
      - link "掩码自编码器 Masked autoencoders 表示学习、无监督与自监督 · 阅读正文 用四图块模型追踪可见编码、位置恢复与隐藏像素梯度。" [ref=f7e196] [cursor=pointer]:
        - /url: /zh/wiki/masked-autoencoders/
        - strong [ref=f7e197]: 掩码自编码器
        - generic [ref=f7e198]: Masked autoencoders
        - paragraph [ref=f7e199]: 表示学习、无监督与自监督 · 阅读正文
        - generic [ref=f7e200]: 用四图块模型追踪可见编码、位置恢复与隐藏像素梯度。
      - link "语义分割 Semantic segmentation 计算机视觉 · 阅读正文 训练小型逐像素分类器，推导掩码损失与梯度，理解准确率、逐图平均IoU和数据集IoU为何可能相差很远。" [ref=f7e201] [cursor=pointer]:
        - /url: /zh/wiki/semantic-segmentation/
        - strong [ref=f7e202]: 语义分割
        - generic [ref=f7e203]: Semantic segmentation
        - paragraph [ref=f7e204]: 计算机视觉 · 阅读正文
        - generic [ref=f7e205]: 训练小型逐像素分类器，推导掩码损失与梯度，理解准确率、逐图平均IoU和数据集IoU为何可能相差很远。
      - link "实例分割 Instance segmentation 计算机视觉 · 阅读正文 区分类别与物体身份，推导掩码匹配和AP，运行一个只多连上一个像素就失败的连通分量基线。" [ref=f7e206] [cursor=pointer]:
        - /url: /zh/wiki/instance-segmentation/
        - strong [ref=f7e207]: 实例分割
        - generic [ref=f7e208]: Instance segmentation
        - paragraph [ref=f7e209]: 计算机视觉 · 阅读正文
        - generic [ref=f7e210]: 区分类别与物体身份，推导掩码匹配和AP，运行一个只多连上一个像素就失败的连通分量基线。
      - link "Mask R-CNN Mask R-CNN 计算机视觉 · 阅读正文 推导类别条件掩码损失，追踪RoIAlign坐标与边界，训练具有完整已验证梯度的小掩码分支。" [ref=f7e211] [cursor=pointer]:
        - /url: /zh/wiki/mask-rcnn/
        - strong [ref=f7e212]: Mask R-CNN
        - generic [ref=f7e213]: Mask R-CNN
        - paragraph [ref=f7e214]: 计算机视觉 · 阅读正文
        - generic [ref=f7e215]: 推导类别条件掩码损失，追踪RoIAlign坐标与边界，训练具有完整已验证梯度的小掩码分支。
      - link "因果掩码 Causal masking 大语言模型、对齐与推理 · 查看目录条目 · 正文待编写" [ref=f7e216] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=llm#causal-masking
        - strong [ref=f7e217]: 因果掩码
        - generic [ref=f7e218]: Causal masking
        - paragraph [ref=f7e219]: 大语言模型、对齐与推理 · 查看目录条目 · 正文待编写
      - link "掩码语言建模 Masked language modeling 大语言模型、对齐与推理 · 查看目录条目 · 正文待编写" [ref=f7e220] [cursor=pointer]:
        - /url: /zh/catalogue/?volume=llm#masked-language-modeling
        - strong [ref=f7e221]: 掩码语言建模
        - generic [ref=f7e222]: Masked language modeling
        - paragraph [ref=f7e223]: 大语言模型、对齐与推理 · 查看目录条目 · 正文待编写
      - link "Segment Anything Segment Anything 计算机视觉 · 阅读正文 跟踪点、框和掩码提示怎样经过SAM双向解码器，理解输出歧义与坐标变换，并区分SAM、SAM 2和SAM 3。" [ref=f7e224] [cursor=pointer]:
        - /url: /zh/wiki/segment-anything/
        - strong [ref=f7e225]: Segment Anything
        - generic [ref=f7e226]: Segment Anything
        - paragraph [ref=f7e227]: 计算机视觉 · 阅读正文
        - generic [ref=f7e228]: 跟踪点、框和掩码提示怎样经过SAM双向解码器，理解输出歧义与坐标变换，并区分SAM、SAM 2和SAM 3。
      - link "fastText fastText 自然语言处理 · 阅读正文 追踪字符特征、哈希和OOV贡献，推导重复行梯度，区分子词向量与文本分类。" [ref=f7e229] [cursor=pointer]:
        - /url: /zh/wiki/fasttext/
        - strong [ref=f7e230]: fastText
        - generic [ref=f7e231]: fastText
        - paragraph [ref=f7e232]: 自然语言处理 · 阅读正文
        - generic [ref=f7e233]: 追踪字符特征、哈希和OOV贡献，推导重复行梯度，区分子词向量与文本分类。
      - link "光学字符识别 Optical character recognition 计算机视觉 · 阅读正文 实现完整小CNN/BiRNN及CTC梯度，检查重复字符和束解码，并区分文字识别与文档解析。" [ref=f7e234] [cursor=pointer]:
        - /url: /zh/wiki/ocr/
        - strong [ref=f7e235]: 光学字符识别
        - generic [ref=f7e236]: Optical character recognition
        - paragraph [ref=f7e237]: 计算机视觉 · 阅读正文
        - generic [ref=f7e238]: 实现完整小CNN/BiRNN及CTC梯度，检查重复字符和束解码，并区分文字识别与文档解析。
      - link "YOLO 系列 The YOLO family 计算机视觉 · 阅读正文 推导初版 YOLO 的格子与损失，运行可检查的检测头和 v3 解码，再沿固定版本比较家族分支。" [ref=f7e239] [cursor=pointer]:
        - /url: /zh/wiki/yolo/
        - strong [ref=f7e240]: YOLO 系列
        - generic [ref=f7e241]: The YOLO family
        - paragraph [ref=f7e242]: 计算机视觉 · 阅读正文
        - generic [ref=f7e243]: 推导初版 YOLO 的格子与损失，运行可检查的检测头和 v3 解码，再沿固定版本比较家族分支。
      - generic [ref=f7e244]:
        - paragraph [ref=f7e245]: 已显示 10 条结果
        - paragraph [ref=f7e246]: 将整个查询放入双引号，可按短语匹配。
```

# Test source

```ts
  84  |       await expect(page.locator('#prerequisites')).toBeInViewport();
  85  |       const prerequisite = page.locator('#prerequisites a[href*="/wiki/"]').first();
  86  |       const prerequisitePath = await prerequisite.getAttribute('href');
  87  |       expect(prerequisitePath).toMatch(new RegExp(`^/${locale}/wiki/`));
  88  |       await prerequisite.click();
  89  |       await expect(page).toHaveURL(new URL(prerequisitePath!, page.url()).href);
  90  |       await expect(page.locator('h1')).not.toHaveText('');
  91  |       await page.goto(`/${locale}/wiki/${topic.slug}/`);
  92  |       await page.locator('.article-tabs a[href="#theory"]').focus();
  93  |       await page.keyboard.press('Enter');
  94  |       await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/#theory$`));
  95  |       await page.getByRole('radio', { name: topic.answer[locale], exact: true }).check();
  96  |       await page.getByRole('button', { name: locale === 'zh' ? '检查答案' : 'Check answer', exact: true }).click();
  97  |       await expect(page.getByRole('status')).toContainText(locale === 'zh' ? '答对了' : 'Correct');
  98  |       const pre = page.locator('.article-prose pre[data-language="python"]');
  99  |       const code = await pre.locator('code').textContent();
  100 |       await page.evaluate(() => {
  101 |         Object.defineProperty(navigator, 'clipboard', { configurable: true, value: {
  102 |           writeText: async (value: string) => { (window as Window & { __copiedCode?: string }).__copiedCode = value; }
  103 |         }});
  104 |       });
  105 |       await pre.getByRole('button', { name: locale === 'zh' ? '复制' : 'Copy', exact: true }).click();
  106 |       expect(await page.evaluate(() => (window as Window & { __copiedCode?: string }).__copiedCode)).toBe(code);
  107 |       await page.locator('[data-language-switch]').click();
  108 |       await expect(page).toHaveURL(new RegExp(`/${locale === 'zh' ? 'en' : 'zh'}/wiki/${topic.slug}/#theory$`));
  109 |       await page.goto(`/${locale}/wiki/${topic.slug}/`);
  110 |       for (const width of [390, 768, 1536]) {
  111 |         await page.setViewportSize({ width, height: 1024 }); await page.evaluate(() => window.scrollTo(0, 0));
  112 |         if (width === 390) await page.screenshot({ path: `/tmp/aiwiki-${artifact}-${topic.slug}-${locale}-article-mobile.png` });
  113 |         for (const element of await page.locator('.article-prose .katex-display, .article-prose table, .article-prose pre').all()) {
  114 |           await element.scrollIntoViewIfNeeded();
  115 |           expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  116 |         }
  117 |         const img = page.locator('.article-prose figure img'); await img.scrollIntoViewIfNeeded();
  118 |         const figureWidth = await page.locator('.article-prose figure').evaluate(node => node.getBoundingClientRect().width);
  119 |         const proseWidth = await page.locator('.article-prose').evaluate(node => node.getBoundingClientRect().width);
  120 |         expect(figureWidth).toBeGreaterThanOrEqual(proseWidth - 1);
  121 |         await expect.poll(() => img.evaluate((node: HTMLImageElement) => node.complete && node.naturalWidth > 0)).toBe(true);
  122 |         await expect.poll(() => img.evaluate((node: HTMLImageElement) => new URL(node.currentSrc).pathname)).toBe(`/examples/nlp/${topic.slug}/${locale}${width === 390 ? '-mobile' : ''}.svg`);
  123 |         const clipped = await img.evaluate(async (node: HTMLImageElement) => {
  124 |           const raw = await (await fetch(node.currentSrc)).text();
  125 |           const parsed = new DOMParser().parseFromString(raw, 'image/svg+xml').documentElement;
  126 |           const svg = document.importNode(parsed, true) as unknown as SVGSVGElement;
  127 |           svg.style.position = 'absolute'; svg.style.left = '-10000px'; svg.style.visibility = 'hidden'; document.body.append(svg);
  128 |           const result: string[] = [];
  129 |           try {
  130 |             const texts = [...svg.querySelectorAll('text')];
  131 |             for (const font of ['Arial', 'sans-serif', 'serif', 'monospace']) {
  132 |               texts.forEach(text => { text.style.fontFamily = font; }); await document.fonts.ready;
  133 |               for (const text of texts) {
  134 |                 const box = text.getBBox(); const view = svg.viewBox.baseVal;
  135 |                 if (box.x < 0 || box.y < 0 || box.x + box.width > view.width || box.y + box.height > view.height) result.push(`${font}: ${text.textContent}`);
  136 |               }
  137 |             }
  138 |           } finally { svg.remove(); }
  139 |           return result;
  140 |         });
  141 |         expect(clipped).toEqual([]);
  142 |         if (width !== 768) {
  143 |           const figure = page.locator('.article-prose figure');
  144 |           if (width === 390) {
  145 |             const height = await figure.evaluate(node => Math.ceil(node.getBoundingClientRect().height));
  146 |             await page.setViewportSize({ width, height: height + 180 });
  147 |             await figure.evaluate(node => window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90));
  148 |           }
  149 |           await figure.screenshot({ path: `/tmp/aiwiki-${artifact}-${topic.slug}-${locale}-article-figure-${width}.png` });
  150 |           await page.setViewportSize({ width, height: 1024 });
  151 |         }
  152 |         if (width === 390) {
  153 |           // Confirm actual horizontal scroll where a displayed formula needs it.
  154 |           const scrolling = await page.locator('.article-prose .katex-display').evaluateAll(nodes => nodes.map(node => {
  155 |             const element = node as HTMLElement; const overflow = element.scrollWidth > element.clientWidth + 1;
  156 |             if (!overflow) return null;
  157 |             element.scrollLeft = 30;
  158 |             return { overflowX: getComputedStyle(element).overflowX, moved: element.scrollLeft > 0 };
  159 |           }).filter(Boolean));
  160 |           for (const value of scrolling) { expect(value?.overflowX).toBe('auto'); expect(value?.moved).toBe(true); }
  161 |         }
  162 |       }
  163 |       await page.goto(`/${locale}/`);
  164 |       await page.getByRole('button', { name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia', exact: true }).click();
  165 |       await page.getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true }).fill(topic.query);
  166 |       await page.locator(`.search-results a[href="/${locale}/wiki/${topic.slug}/"]`).click();
  167 |       await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/$`));
  168 |       if (topic.slug === 'fasttext') {
  169 |         await page.goto(`/${locale}/`);
  170 |         await page.getByRole('button', { name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia', exact: true }).click();
  171 |         await page.getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true }).fill('FASTTEXT');
  172 |         await page.locator(`.search-results a[href="/${locale}/wiki/fasttext/"]`).click();
  173 |         await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/fasttext/$`));
  174 |       }
  175 |       // These terms appear only in the body, not in titles, aliases or description.
  176 |       await page.goto(`/${locale}/`);
  177 |       await page.getByRole('button', { name: locale === 'zh' ? '搜索百科' : 'Search encyclopedia', exact: true }).click();
  178 |       await page.getByRole('textbox', { name: locale === 'zh' ? '搜索词' : 'Search query', exact: true }).fill(topic.bodyQuery[locale]);
  179 |       const target = page.locator(`.search-results a[href="/${locale}/wiki/${topic.slug}/"]`);
  180 |       const more = page.getByRole('button', { name: locale === 'zh' ? '加载更多结果' : 'Load more results', exact: true });
  181 |       // The initial catalogue fetch can finish after typing; await a usable state,
  182 |       // not only a transient idle flag before the full-text engine is ready.
  183 |       for (let batch = 0; batch < 30; batch++) {
> 184 |         await expect.poll(async () => await target.count() > 0 || (await more.count() > 0 && await more.isEnabled())).toBe(true);
      |                                                                                                                       ^ Error: expect(received).toBe(expected) // Object.is equality
  185 |         if (await target.count() > 0) break;
  186 |         const before = await page.locator('.search-results a').count();
  187 |         await more.click();
  188 |         await expect.poll(async () => await target.count() > 0 || await page.locator('.search-results a').count() > before).toBe(true);
  189 |       }
  190 |       await target.click();
  191 |       await expect(page).toHaveURL(new RegExp(`/${locale}/wiki/${topic.slug}/$`));
  192 |     }
  193 |     expect(errors).toEqual([]);
  194 |   });
  195 | }
  196 | 
```