# AI Wiki 开发与检查

人工智能双语百科。用原理、历史证据、可运行的小实验和练习，把一个概念讲清楚，再连接到下一步。

**当前版本可公开预览。** 全部 24 卷共有 1,000 个独立主题和 2,000 篇中英文正文。200 份论文短导读中，21 份已有长篇解读，另有 179 份待扩写。技术检查的范围见各文记录，仍需独立审校。以[覆盖报告](coverage.json)为准，后续任务见[建设记录](PROGRESS.md)。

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

核对线上版本时，先对照 GitHub 的提交 SHA 和 Workers Builds 结果。切到已部署的提交，执行 `npm ci`、`npx playwright install chromium` 和 `npm run test:production`。该命令直接访问 [线上站点](https://ai-wiki.horace-maxwell-dong.workers.dev/en/)，使用独立浏览器上下文，不启动本地服务器。失败截图在 `.cache/production-tests/`。如需定位单一流程，可用 `npm run test:production -- browser-programs.spec.ts` 复测中英文 Python 与下载。

`npm run validate:release` 用于完整版验收。当前的 200 篇简明导读中有 21 篇配有深度分析，尚缺 179 篇深度分析和整版实质审查。实际数量以 [覆盖报告](coverage.json) 为准。阶段版通过 `validate:preview` 后才能交付。保留完整版门禁。

### 从图到数值

在 `/zh/papers/attention-all-you-need/#qkv` 改动一个分量，先观察分配的份额，再展开计算和 Python。代码记录打开面板那一刻的数值，除非明确替换，滑块不会改写编辑区。切换语言前可复制自行编辑的程序。`/zh/explainers/train-gpt/?step=attention` 使用另一套确实能训练的小模型，`/zh/explainers/kv-cache/?step=reuse` 使用已训练的示例模型。三个页面里的维数、位置编号和数据来源各自标明。不要跨模型硬对数字。

改图时先运行 `npm test -- tests/visual-mechanisms.test.ts`。等构建完成后运行 `python3 scripts/check-visual-guides.py`，再用 `npm run test:e2e -- tests/e2e/visual-mechanisms.spec.ts` 检查语言切换、键盘、无脚本阅读和模型状态。自动化检查只核对链接目标与仓库里的版本，出版方是否响应仍需另行核实。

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

Press `?` outside an editor or choose **Guide**. The article view compares two frames and follows a short passage back to its section, sources and original equation. Change just one input in a lesson, compare lab runs or follow a project step to the code. Guide questions leave graded progress untouched. Use the link icon to share a teaching step. It omits unrelated parameters and private state. Press **Esc** to close a definition or leave the guide. Save any unsaved editor text before changing languages.

On a lesson, **Worked example** keeps its original inputs. The control under the chart shows the calculation, Python snippet or dialogue for your selected setting. In the QKV lesson, move the second entry of key 2 to 1. Both bars should read 50% and the output should be (1.5, 1.5). Reset and check (1.196, 2.413). Run `node --import tsx scripts/check-guide-python.mjs` with the numerical environment on your path to verify both languages against Python.

Choose **Read the symbols** below a supported equation. Select a symbol, compare A and B and look at the highlighted part of the original expression. Each example has a figure and a written result. The parameters belong to the example. The surrounding article defines the variables. To check the final build use `node --import tsx scripts/check-notation.mjs`. For a full browser sweep serve `dist` on the loopback address as shown above, then run `RUN_NAME=all-pages node --import tsx scripts/check-guide-layouts.mjs --all`.

AI Wiki is a work-in-progress, bilingual reference built with Astro, MDX, React islands, KaTeX, and Pagefind. Its 24 volumes cover 1,000 topics with 2,000 articles across both languages, 24 interactive labs and 12 downloadable Python baselines. The preview includes 200 short paper guides and 21 extended guides. The full edition still needs 179 extended guides and the final review.

Run `npm ci`, `npm run build`, and `npm run dev`, then open `/en/`. No login or paid API is required. All third-party editorial reference files retain their original licenses; see [third-party notices](../THIRD_PARTY_NOTICES.md).

### Slow connections and first input

Use `withReadyControls` for interactive activities. Readers can see the diagram and open native disclosures while the script loads. Form controls wait until the component has restored the URL or language handoff. Preserve the outer fieldset for visibility detection and the inner `.activity-surface` for responsive chart sizing. If a reader opened a calculation or code sample during loading, keep it open.

After building, run `npm run test:e2e -- tests/e2e/control-startup.spec.ts`. It delays scripts, exercises the first selection and edit, scrolls to deferred activities and resizes the page. To try it yourself, throttle the connection, open a calculation before the controls activate and change one input as soon as they do. Check the selection and chart together.
