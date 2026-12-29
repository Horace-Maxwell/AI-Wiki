# AI Wiki 开发与检查

人工智能双语百科。用原理、历史证据、可运行的小实验和练习，把一个概念讲清楚，再连接到下一步。

**当前版本可公开预览。** 全部 24 卷共有 1,000 个独立主题和 2,000 篇中英文正文。200 篇论文各有中英文短导读和深度分析。21 篇有专题实验，179 篇有交互推演。全部 200 篇均有预测题、公式释义、可改写的 Python 算例及离线版。技术检查的范围见各文记录，仍需独立审校。以[覆盖报告](coverage.json)为准，后续任务见[建设记录](PROGRESS.md)。

## 本地运行

网站使用 Node.js 26.7.0（当前验证环境）与 npm。完整正文的 Python 检查使用 Python 3.12 及锁定的数值库；12 个项目练习仍只依赖 Python 标准库。构建和阅读静态网站不需要安装这些 Python 第三方包。首次构建、开发预览或运行单元测试时，若本地缺少浏览器 Python 所需的 wheel，[准备脚本](../scripts/copy-pyodide.mjs)会从 jsDelivr 下载，并逐一与 Pyodide 锁文件里的 SHA-256 比较。离线重建前需保留已安装的 Node 依赖和 `public/pyodide/` 的匹配缓存。

```sh
npm ci
npm run build
npm run dev
```

打开 <http://127.0.0.1:4321/zh/> 或 <http://127.0.0.1:4321/en/>。开发预览随源码更新。首次构建会生成并复制 Pagefind 索引；新增或修改正文后，重新运行 `npm run build` 更新全文搜索。没有索引时，目录标题和缩写搜索仍可用。

```sh
npm run preview
```

静态产物在 `dist/`。可直接部署到支持目录索引的静态主机；无需账号、数据库或模型 API。公开部署见 [DEPLOY.md](DEPLOY.md)。

## 检查

先为正文中的真实 NumPy / pandas 示例准备隔离环境：

```sh
python3 -m venv .venv         # 使用 Python 3.12
source .venv/bin/activate
python -m pip install -r requirements-examples.txt
```

NumPy 1.26.4、pandas 2.2.3 和传递依赖均固定版本，GitHub Actions 使用同一清单。这是示例的复现环境，不是关于最新库版本的声明。

```sh
npm run check                  # Astro / TypeScript
npm run validate:content       # 结构、双语对应、引用 ID、先修图
npm test                      # 24 个实验与学习记录逻辑
npm run test:projects          # 12 个项目的小数据基线
npm run test:article-code      # 执行正文中的 Python 例子
npm run test:sample-math       # 样章的独立数学检查
npm run test:matrix-math       # 矩阵分解与几何检查
npm run test:calculus-math     # 微积分与数值误差检查
npm run test:probability-math  # 概率分布、极限定理与统计推断检查
npm run test:classical-math    # 回归、分类、聚类与 PCA 的独立数学检查
npm run test:learning-math     # 偏差方差、正则化与神经基础检查
npm run test:search-math       # 搜索算法与穷举图距离检查
npm run lint:prose             # 提醒常见套话，不能替代编辑判断
npm run build
python3 scripts/check-links.py
python3 scripts/check-visual-guides.py  # 核对导读中的发现、适用范围、术语和定位链接
node --import tsx scripts/check-guide-python.mjs  # 在项目 Python 环境运行导读各档代码，包括两项预期错误
python3 scripts/check-reading-guides.py # 逐页核验导读、图解、双语步骤与目标锚点
node scripts/check-guide-passages.mjs   # 用 Chromium 检查每篇文章的三个精读小节
node --import tsx scripts/check-notation.mjs  # 检查独立公式、符号算例、图内标签与 MathML
npm run test:e2e               # 本机使用已安装的 Chrome
```

Prolog 章另附真实 SWI-Prolog 运行包；在根目录运行 `npm run setup:prolog` 安装固定依赖，然后执行 `npm run demo:prolog` 和 `npm run test:prolog`。这套运行包不影响静态网站构建；环境、范围与许可见[配套说明](../src/examples/prolog/README.md)。

CI 使用 Playwright Chromium。首次在 CI 环境安装浏览器时运行 `npx playwright install --with-deps chromium`。端到端测试使用独立的 4322 端口，不占用实时预览。

如需逐条复核浏览器执行，先完成静态构建，在一个终端运行 `npm run preview -- --port 4323`，另一个终端执行 `npm run test:browser-programs`。更换端口时用 `AI_WIKI_READER_PORT` 指定。该检查逐条对照中英文网页、源文件和实际 Worker，拦截外站请求，每 32 条重启解释器。它验证程序能执行，数值正确性仍由独立数学测试和逐题核查覆盖。桌面脚本另用 `requirements-examples.txt` 中的环境验证。

构建后运行 `node scripts/check-paper-delivery.mjs --port=4421` 检查本地静态预览，端口可换。发布后用 `node scripts/check-paper-delivery.mjs --production` 核对公开站点。脚本对照两种语言的论文目录、步骤、公式和图解资源，逐字节核对线上单独下载的笔记本与线上 ZIP 内对应文件。不同构建机器的 PNG 压缩可能不同，另报与本地逐字节相同的份数。详见 [DEPLOY.md](DEPLOY.md)。

核对线上版本时，先对照 GitHub 的提交 SHA 和 Workers Builds 结果。切到已部署的提交，执行 `npm ci`、`npx playwright install chromium` 和 `npm run test:production`。该命令直接访问 [线上站点](https://ai-wiki.horace-maxwell-dong.workers.dev/en/)，使用独立浏览器上下文，不启动本地服务器。失败截图在 `.cache/production-tests/`。如需定位单一流程，可用 `npm run test:production -- browser-programs.spec.ts` 复测中英文 Python 与下载。

`npm run validate:release` 用于完整版验收。本次已补齐 200 篇深度分析，整版实质审查仍需独立完成。实际数量以 [覆盖报告](coverage.json) 为准。阶段版通过 `validate:preview` 后才能交付。保留完整版门禁。

### 论文图解与公式

从 `/zh/papers/outrageously-large-neural-networks/#predict` 开始，答题或直接展开结果，点「对照两次计算」。选中步骤后可以用左右方向键切换，按 Esc 返回。手机上先列出两个结果，下面分列两次输入的图。对照固定使用题设，保留读者调整过的实验与代码。第 2 步的权重和第 3 步的贡献很容易混淆，检查时留意专家 A、B 与两次输入的区别。[逐篇核验记录](../editorial/learning-studio/paper-reviews/steps.md)说明如何复查。

从 `/zh/papers/` 或 `/en/papers/` 进入。以 `/zh/papers/switch-transformers/?case=10&part=3#model` 为例，十一项请求发给 A，五项发给 B，两位专家各有八个位置。先看跳过专家分支的三项，再把滑块调到八，观察空位和溢出一起消失。`case` 和 `part` 都从 1 编号，`view=trend` 显示输入对比。切换语言会重现计算。复制链接只带计算参数，代码编辑保留在当前页面。`#research` 对照原文，`#paper-formula` 看逐行推导，`#paper-questions` 验证推理。

- `npm run test:paper-python` 用独立 Python 进程核算每个输入在两个语言版本中的三项输出。若要复查浏览器里的实际运行，先用 `node scripts/copy-pyodide.mjs` 准备本地运行时，再执行 `npm run test:paper-python -- --browser`。该命令用临时回环地址提供运行时文件，检查两种语言的全部推演和图表程序。
- `npm run test:paper-pictures` 启动 Chromium 检查全部图形中的标签相交与越界。可在 `--` 后加论文 ID 限定检查范围。
- `npm test -- tests/paper-teaching.test.ts tests/paper-trace.test.ts tests/research.test.ts` 核对两种语言的公式行、图注、程序、默认值和边界。构建后运行 `npm run test:e2e -- tests/e2e/research.spec.ts` 检查浏览器操作。
- 修改前阅读[核查方法](../editorial/learning-studio/paper-reviews/README.md)。教学数值和实测数值分开保存。原始论文链接、比较口径、计算与两种语言同步修改。

#### 论文练习与离线版

打开 `/zh/papers/mamba/#compare-task`。先比较 14 亿参数这一组，核对右侧平均分列，再点「在图中比较这两行」切到 28 亿参数。可交换两行检查差值正负。题目绑定原先选定的行，解答不随自由探索改变。离线版读图入口在每篇的数据图下方。笔记本在比较单元前给出题目，运行后可以核对解答。

1. `npm run test:paper-practice` 核对 200 条[练习记录](../editorial/learning-studio/paper-reviews/practice.json)。同一题的输入、步骤结果、来源链接、答案必须跨语言对应。148 篇使用[原文数据页码](../editorial/learning-studio/paper-reviews/chart-pages.json)，其余 52 篇使用 `src/data/paper-chart-recipes.ts` 逐行推算。页码按指定 PDF 文件从 1 开始。已有完全匹配的本地原文缓存时，加 `-- --sources` 复查 179 对原文指纹和 146 份图表文字记录。两处直接查 PDF 的例外见[记录](../editorial/learning-studio/paper-reviews/predictions.md)。该选项不访问网络，缺资料会报错。
2. `npm run test:paper-notebooks` 在内存中编译、检查、运行 400 个笔记本的四个代码单元，核对图、代入式、术语、来源、逐行推算和所有表格差值。需要 Python 3 和锁定的 Node 依赖。等 `npm run check` 结束再运行 `npm run build`。构建后加 `-- --dist` 比对磁盘成品。若已在独立环境安装 `nbformat==5.10.4`，用 `NOTEBOOK_PYTHON=/path/to/python npm run test:paper-notebooks -- --dist --nbformat` 验证格式。
   可选的 Jupyter 端到端验证还使用 `nbconvert==7.16.6` 与 `ipykernel==6.30.1`，在同一虚拟环境安装即可。先验证以上磁盘成品，再用 `python3 -I scripts/check-paper-jupyter.py` 检查实际渲染的图片、表格和文献链接。加 `--kernel` 会在本机启动 Python 内核，逐份清空命名空间并执行构建所得的示例，只应对已核对的本仓库构建运行。脚本不回写任何笔记本。
3. 构建会生成 `dist/examples/ai-wiki-papers.zip`。解压后打开 `zh.html` 或 `index.html`，进入一篇论文，先猜变化方向，再调输入、查公式和表格。查看原文链接需要联网。离线版不保存进度。笔记本可在 Jupyter 中编辑，独立脚本只用 Python 标准库。需要从已有构建重新打包时用 `npm run package:paper-library`。
4. `npm run test:paper-library` 用 Chromium 断网打开本地文件，检查目录、两种语言的所有导读、输入和证据表。快速抽查用 `node --import tsx scripts/check-offline-library.mjs`，可用 `PAPER_BROWSER=webkit` 或 `PAPER_BROWSER=firefox` 换已安装的浏览器。网站的键盘、进度、导入导出、公式放大、答题和无脚本回退见 `tests/e2e/paper-*.spec.ts` 与 `tests/e2e/research.spec.ts`。
5. 笔记本公式可选双引擎验证。将 `mathjax@3.2.2` 安装到独立测试目录，执行 `node scripts/check-paper-mathjax.mjs /path/to/node_modules/mathjax/es5/tex-svg-full.js`。该步骤使用仓库锁定的 KaTeX 和离线 Chromium，检查每个数学块能否排版。第 2 步的 Jupyter 渲染检查还会对比 Markdown 转换前后的 TeX。
6. 新增插图字符时查看 [OFL 来源说明](../THIRD_PARTY_NOTICES.md)。用锁定的前端依赖和装有 fontTools 4.53.1、Brotli 的 Python 运行 `python3 scripts/prepare-paper-labels.py /path/to/NotoSansCJKsc-Medium.otf`，再查图与字形的变化。构建不会下载字体，图中文字与上色均取自本地数据。

7. 检查朗读名称、键盘操作与标签对应关系。在独立测试目录安装 `axe-core@4.14.1`，用 `npm install --prefix /path/to/tools --ignore-scripts --save-exact axe-core@4.14.1` 即可。校验器会先核对发行文件哈希。预览地址只接受本机回环地址。先运行静态预览，再从仓库根目录执行以下命令。第二条使用完整解压的本地副本，断网运行。省略 `--all` 时各测六篇论文和目录，两种语言都查。检查器列出需要进一步判断的规则，自动化无报错不能替代读屏和人工检查。

```sh
LOCAL_SITE=http://127.0.0.1:4386/ node scripts/check-paper-access.mjs /path/to/tools/node_modules/axe-core/axe.min.js --all
PAPER_EXTRACTED=/path/to/unpacked node scripts/check-paper-access.mjs /path/to/tools/node_modules/axe-core/axe.min.js --all
```

8. `npm run test:paper-practice` 还会比对 [519 个数据点](../editorial/learning-studio/paper-reviews/chart-cells.json)与 148 组中英文读图题的记录。已有经审校的 `.paper-text` 时可用 `python3 scripts/check-paper-cells.py` 复查摘录中的 514 个数值及两份 PDF 的五个手工抄录值。脚本不会联网。只有重新提取 PDF 文字时才需要同一套 Poppler 中的 `pdfinfo` 和 `pdftotext`。不要改写旧缓存或用新哈希跳过差异。先核对物理页数、表头、列、单位和原版链接。用 `python3 tests/test_paper_pdf_text.py` 复查异常分页。方法和局限见[原始依据](../editorial/learning-studio/paper-reviews/source-pages.md)。

9. 自动扫描遇到渐变、公式和单符号按钮时需要补查。脚本分别采样已启用的按钮和禁用 JavaScript 时的静态图表。即使图表交互还没加载，读者也应能直接看清行名、数值和练习题。用以下命令采样屏幕背景和文字的对比度。键盘、语言切换和无脚本阅读另见[检查记录](../editorial/learning-studio/paper-reviews/accessibility.md)。

```sh
LOCAL_SITE=http://127.0.0.1:4386/ node scripts/check-paper-contrast.mjs
PAPER_EXTRACTED=/path/to/unpacked node scripts/check-paper-contrast.mjs
npm run test:e2e -- tests/e2e/paper-labels.spec.ts tests/e2e/paper-chart-question.spec.ts tests/e2e/control-startup.spec.ts
```

10. 构建后运行 `python3 scripts/check-paper-links.py`。它从两个目录进入全部 400 个页面，按论文 ID 核对换语言链接、主要章节、原文与延伸阅读地址、图表所引页码和笔记本文件。站内下载的笔记本应与离线 ZIP 内相应文件逐字节相同。校验只读本地文件，不检查外站连通性。异地构建可把产物目录作为最后一个参数传入。

11. 点击读图题中的比较按钮后，检查所选两行、下拉框和差值。完整图表容不下时先保留待比较的两行和计算结果。屏幕特别矮时，下拉框仍应能看见，也能用键盘继续操作。第 7 步的站点检查会对全部 296 个本地化练习触发此操作。离线版由 `npm run test:paper-library` 检查。

12. 运行 `node --import tsx scripts/check-paper-language.mjs --reviewed` 检查双语字段、模型名和表号。加 `--list` 查看数字、符号或百分号不同的句对和[逐项说明](../editorial/learning-studio/paper-reviews/numeric-pairs.json)。英文中的连字符、中文数字或「亿」的换算也会触发提示。记录缺失、新增或原句变更时，先查上下文、计量单位和原表，保留旧记录后再写明理由和两个原句的指纹。不要自动替换数字或只更新指纹。

阅读和收藏由读者主动标记，预测只保留最近一次选择。核对论文论点的推断题和自测解答不计分。改变题面、结论、变量解释或路线时以[审校记录](../editorial/learning-studio/paper-reviews/predictions.md)为准，先核实改动再更新对应记录，勿直接替换所有摘要。

#### 论文配套练习册

中英文练习册各 888 页，32 条路线的页码彼此对应。第 19 页先猜第四个词能否影响第二个词。第 20 页逐步核对两次输入的权重、贡献与输出。第 21 页有代入过程，第 22 页回到论文里的多头对照，第 36 页有推导和出处。点页脚就能在问题、证据和解答之间往返。21 篇专题实验各有独立的公式页，另 179 篇把代入式放在对应图下方。练习册不增加论文篇数。

先按本页步骤构建网站和笔记本，确保 `dist`、源码与工作目录属于同一版。另备本地 Playwright Chromium 和 Python 3.12。可选的印刷工具使用 fontTools 4.53.1、Brotli 1.0.9、ReportLab 4.4.10 与 PyMuPDF 1.27.2。它们不参与网站构建。以下命令在仓库根目录执行，临时目录按版次分开。

```sh
python3 scripts/prepare-workbook-fonts.py .cache/paper-print/tmp/pdfs
node --import tsx scripts/paper-print-input.mjs .cache/paper-print/tmp/pdfs
python3 scripts/print-paper-workbooks.py .cache/paper-print/tmp/pdfs --site dist --out .cache/paper-print/output/pdf
python3 scripts/check-paper-workbooks.py .cache/paper-print/tmp/pdfs --out .cache/paper-print/output/pdf
```

第一步从项目锁定的 Plus Jakarta Sans 提取两个字重。第二步在本机用 KaTeX 和 Chromium 排数学式。第三步读取笔记本中的图解，绘制对照图，生成 `AI-Wiki-200-en.pdf` 与 `AI-Wiki-200-zh.pdf`，检查页数、书签、内部跳转和外部链接目标。检查目标仅核对书中记录的网址，不代表远端网页一直可用。第四步另用 pypdfium2 5.6.0 和 NumPy 2.3.5 逐页渲染，检查图与公式的区域、相邻页导航及双语页码对应。请保留 Python 断言。更改数据或字体后，复看长标题、中英文换行、最宽公式和答案页。`measures-en.json` 与 `measures-zh.json` 保留文字位置、字号和页码映射。

中文默认使用 macOS 的黑体简第 1 号子字体（从 0 起算）。其他系统可用 `PAPER_CJK_REGULAR`、`PAPER_CJK_MEDIUM` 指定允许嵌入、覆盖所用符号的本地 TrueType 字体，用 `PAPER_CJK_INDEX` 指定子字体编号（独立 TTF 设为 0）。只在 PDF 内嵌所需字形，不将本地字体文件打包或提交。更换字体可能改变排版，缺字或溢出应先修正后再交付。

### 从图到数值

在 `/zh/papers/attention-all-you-need/#qkv` 改动一个分量，先观察分配的份额，再展开计算和 Python。代码记录打开面板那一刻的数值，除非明确替换，滑块不会改写编辑区。切换语言前可复制自行编辑的程序。`/zh/explainers/train-gpt/?step=attention` 使用另一套确实能训练的小模型，`/zh/explainers/kv-cache/?step=reuse` 使用已训练的示例模型。三个页面里的维数、位置编号和数据来源各自标明。不要跨模型硬对数字。

改图时先运行 `npm test -- tests/visual-mechanisms.test.ts`。等构建完成后运行 `python3 scripts/check-visual-guides.py`，再用 `npm run test:e2e -- tests/e2e/visual-mechanisms.spec.ts` 检查语言切换、键盘、无脚本阅读和模型状态。自动化检查只核对链接目标与仓库里的版本，出版方是否响应仍需另行核实。

#### 公式弹窗与视口切换

运行 `npm run build` 和搜索索引生成后，先完成静态检查。用 `python3 -m http.server 4386 --bind 127.0.0.1 --directory dist` 打开独立预览，在另一终端执行 `node scripts/check-paper-focus.mjs --all`。脚本把屏幕从窄改成宽或从宽改成窄，逐页检查公式、横向滚动、键盘焦点和关闭后的位置。默认抽查 5 篇论文的两个语言版本，每页切换两次。指定 `ENGINE=webkit` 或 `ENGINE=firefox` 可检查该引擎。若另用端口，传入 `LOCAL_SITE=http://127.0.0.1:端口号`。浏览器二进制也可用 `PLAYWRIGHT_EXECUTABLE` 指定。构建会清空 `dist`，请等静态输出检查结束再重建。

用 `node scripts/check-paper-focus.mjs --shared --all` 复查论文分享链接。脚本在 320 像素宽的窗口直接打开两种语言的 `?rows=2-1#research`，确认图题在导航栏下方、两行选择正确，再以 390 像素宽度检查弹窗初始排版和正文变窄时的排版。只有达到 14 像素的最小字号，才允许在公式内部横向滚动。去掉 `--all` 先抽查 7 篇。普通 `#research` 与过期参数另由 `tests/e2e/research.spec.ts`、`tests/e2e/paper-rows.spec.ts` 检查。

For shared links, run `node scripts/check-paper-focus.mjs --shared --all` against the loopback preview. The script follows a two-row link at 320 px, checks the selected rows and title, then tests the formula at 390 px and after the text area narrows. Horizontal scrolling within an equation is allowed at the 14 px reading floor. Omit `--all` for seven sample papers.

## 项目规范与续做

从 [AGENTS.md](../AGENTS.md) 与 [元指导文件索引](governance/README.md) 开始。仓库已保存项目章程、研究/双语/架构/出版/验证流程、既有编辑与设计规范，以及研究、交接、纠错和配套内容模板。运行 `npm run validate:guidance` 检查规范文件、相对文件链接、命令和目标一致性。

接手工作见 [CONTRIBUTING.md](../CONTRIBUTING.md)；逐篇判断专业性、可理解性与教学效果用 [内容质量表](governance/CONTENT-QUALITY.md)。私有备份与故障恢复见 [运行规程](governance/OPERATIONS.md)，规范变化与迁移见 [决策记录](governance/DECISIONS.md)。

## 内容与写作

- [编辑规范](EDITORIAL.md)：三种文章模板、引用、翻译与完成标准。
- [文案规范](STYLE.md)：参考 [blader/humanizer](https://github.com/blader/humanizer) 与 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)，删除套话与宣传腔，保护术语、公式、代码和证据。固定提交与 MIT 许可证保存在 `vendor/editorial/`。
- [视觉规范](DESIGN.md)：浅色科技工具风；设计稿在 `design/`。
- [已知限制与验证记录](QA.md)：说明实际做了哪些检查，以及尚未确认的事项。

正文在 `src/content/articles/{zh,en}/`。每个主题使用同一个 slug，并保存两份完整正文；前置信息采用 JSON 对象形式的合法 YAML，便于严格校验。来源、时间线、实验和学习路线在 `src/data/`。构建期间不抓取外部内容。

学习记录只保存在浏览器本地。收藏、已读、知识检查和项目自评分开记录，支持版本 1 JSON 导入导出；导入会替换当前记录。完成阅读不自动授予“精通”标记。

## 本页导读

在任一阅读页点页眉的书本图标或按 `?`。输入框、代码编辑器和其他对话框内不会触发这个快捷键。按 `Esc` 收起释义，再按一次返回原页面。图解的 A、B 两幅图可独立移动，方向键逐帧调整，Home 和 End 跳到两端。文章的「精读」取自本页，点「回到公式原处」能看到完整推导。导读练习不计分。

`src/lib/reading-guide.ts` 在构建时只嵌入当前页面所需的材料。`src/components/guide/` 按需载入交互。新增页面类型或分卷时补上对应入口、提问以及中英检查。`/en/learn/qkv/?walk=example&walkStep=2&dial=2` 演示两个键相同的情况。`walkStep` 从 1 起算，`dial` 是从 0 起算的预设档位，独立于原页面的 `part` 和 `step`。分享按钮不带原有查询参数、作答和代码。语言切换沿用原页面现有的会话恢复机制。原编辑器里未保存的代码应先自行保留。

打开 `/zh/learn/qkv/?walk=example&walkStep=2`。左边的「原例计算」保留两个分数 3、5，右边改的是第二个键的第二项。把它调成 1，点「代入当前数值」，两个权重各为一半，输出为 (1.5, 1.5)。重置后核对 (1.196, 2.413)。其他课的同一位置可查代入值、对应的 Python 代码或示例对话。四舍五入只影响显示。

### 符号与算例

在正文独立公式、论文算例、知识图和动态计算下展开「读懂符号」。点某个符号，原式中可以辨认的对应位置会高亮。A 和 B 只切换局部算例，原题的数字与代码保留。按 `Esc` 先收起符号解释，再按一次可退出导读。

`src/lib/notation.ts` 按明确记号识别运算。参数和字母在各篇语境中含义不同，请回看正文的定义。新增符号时一并补全 `notation-examples.ts` 中的中英文解释、两条算例，`notation-drawings.ts` 中的图形和文本结论，以及 `notation-mark.ts` 中的 KaTeX 对应标记。更新 KaTeX 版本时也应重跑符号检查。静态检查统计至少能解释一处记号的独立公式，不推断每个变量，也不等于逐式推导验证。

构建后，在一个终端运行 `python3 -m http.server 4386 --bind 127.0.0.1 --directory dist`，另一个终端执行以下检查。使用 Playwright 自带的浏览器，首次需要 `npx playwright install chromium`。脚本仅读取指定的本机 HTTP 站点，结果写入 `.cache/visual-checks/<RUN_NAME>.json`。请为需要保留的报告选用新的运行名。

```sh
RUN_NAME=sample node --import tsx scripts/check-guide-layouts.mjs
KINDS=explainers WIDTHS=320,390,768,1440 RUN_NAME=charts node --import tsx scripts/check-guide-layouts.mjs
RUN_NAME=all-pages node --import tsx scripts/check-guide-layouts.mjs --all
```

默认核验所有课、实验、项目、学习阶段、目录入口和互动图解，每卷至少一篇正文及若干论文。`--all` 纳入所有百科正文和论文。`LANGS=en,zh` 选择语言，`ENGINE=chromium` 可换成已安装的 `webkit` 或 `firefox`，`LOCAL_SITE` 可更换预览端口。脚本检查可访问页面、交互、数值标签、图文边界及控制台异常。它不会自动判断论证和翻译是否正确。

### 慢速加载与首次操作

给浏览器实验或小测增加控件时，沿用 `withReadyControls`。静态页面先显示正文、图和原生折叠栏。组件恢复网址或语言切换带来的状态后，表单才接收输入。保留外层 `fieldset` 和内层 `.activity-surface` 的布局框，前者供可见性检测，后者让窄屏上的图表能正确计算高度。读者已经展开的算式和代码要保持打开。

构建后运行 `npm run test:e2e -- tests/e2e/control-startup.spec.ts`。检查延迟加载、首次选择、首次编辑、滚动进入视口和窗口缩放。预览时还可以限制网速，在交互代码到达前展开算式，随后换一个输入，看选中的数和图是否一起更新。

## English

### Illustrated workbooks

Can word four affect the output at word two? Make a prediction on page 19. Follow both inputs through three steps on page 20 and check the substitutions on page 21. Compare attention heads on page 22. **Check A or B** opens the evidence key. **Worked answer** opens the derivation on page 36. **Prev** and **Next** turn one page. English and Chinese share the same 888-page map.

On the web or in the extracted reader, open the answer and choose **Compare both runs**. Use Left and Right on a step button to move through the calculation, then Escape to return. The pair belongs to the question. The slider and any Python edits stay where you left them. Narrow screens put the two results together above the diagrams. Matching rounded numbers alone do not prove equality.

To build both editions, first run the site build with the locked Node dependencies and install Playwright Chromium. Use [these commands](#论文配套练习册) from the project root. The print tools were checked with Python 3.12, fontTools 4.53.1, Brotli 1.0.9, ReportLab 4.4.10 and PyMuPDF 1.27.2. A separate render check also uses pypdfium2 5.6.0 and NumPy 2.3.5. The two CJK faces default to the Simplified Chinese members of the STHeiti collections on macOS. Set `PAPER_CJK_REGULAR`, `PAPER_CJK_MEDIUM` and `PAPER_CJK_INDEX` for other licensed, embeddable TrueType faces. Use index 0 for single-face files. Check for missing characters and reflow whenever you change fonts.

Run the checks with Python assertions enabled. They compare the readings, answer destinations, embedded figures and equations in both languages. They do not fetch the original papers. Use the website or the offline library to change inputs. The workbooks keep a fixed pair of examples.

Try `/en/papers/mamba/#compare-task`. Read the last two columns of Table 3 separately and compare models of equal size. Use **Show these rows in chart** to test a different pair, then open the worked answer. The [reader audit](../editorial/learning-studio/paper-reviews/accessibility.md) covers both languages. See [source pages](../editorial/learning-studio/paper-reviews/source-pages.md) for PDF readings, reproducible row checks and the limits of the source cache.

Press `?` outside an editor or choose **Guide**. The article view compares two frames and follows a short passage back to its section, sources and original equation. Change just one input in a lesson, compare lab runs or follow a project step to the code. Guide questions leave graded progress untouched. Use the link icon to share a teaching step. It omits unrelated parameters and private state. Press **Esc** to close a definition or leave the guide. Save any unsaved editor text before changing languages.

On a lesson, **Worked example** keeps its original inputs. The control under the chart shows the calculation, Python snippet or dialogue for your selected setting. In the QKV lesson, move the second entry of key 2 to 1. Both bars should read 50% and the output should be (1.5, 1.5). Reset and check (1.196, 2.413). Run `node --import tsx scripts/check-guide-python.mjs` with the numerical environment on your path to verify both languages against Python.

Choose **Read the symbols** below a supported equation. Select a symbol, compare A and B and look at the highlighted part of the original expression. Each example has a figure and a written result. The parameters belong to the example. The surrounding article defines the variables. To check the final build use `node --import tsx scripts/check-notation.mjs`. For a full browser sweep serve `dist` on the loopback address as shown above, then run `RUN_NAME=all-pages node --import tsx scripts/check-guide-layouts.mjs --all`.

AI Wiki is a work-in-progress, bilingual reference built with Astro, MDX, React islands, KaTeX, and Pagefind. Its 24 volumes cover 1,000 topics with 2,000 articles across both languages, 24 interactive labs and 12 downloadable Python baselines. Each of the 200 papers has a bilingual short introduction and an in-depth analysis. The final editorial review remains open.

Run `npm ci`, `npm run build`, and `npm run dev`, then open `/en/`. No login or paid API is required. All third-party editorial reference files retain their original licenses; see [third-party notices](../THIRD_PARTY_NOTICES.md).

### Slow connections and first input

Use `withReadyControls` for interactive activities. Readers can see the diagram and open native disclosures while the script loads. Form controls wait until the component has restored the URL or language handoff. Preserve the outer fieldset for visibility detection and the inner `.activity-surface` for responsive chart sizing. If a reader opened a calculation or code sample during loading, keep it open.

After building, run `npm run test:e2e -- tests/e2e/control-startup.spec.ts`. It delays scripts, exercises the first selection and edit, scrolls to deferred activities and resizes the page. To try it yourself, throttle the connection, open a calculation before the controls activate and change one input as soon as they do. Check the selection and chart together.
