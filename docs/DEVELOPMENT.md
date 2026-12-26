# AI Wiki 开发与检查

人工智能双语百科。用原理、历史证据、可运行的小实验和练习，把一个概念讲清楚，再连接到下一步。

**当前版本可公开预览。** 全部 24 卷共有 1,000 个独立主题和 2,000 篇中英文正文。200 份论文短导读中，21 份已有长篇解读，另有 179 份待扩写。技术检查的范围见各文记录，仍需独立审校。以[覆盖报告](coverage.json)为准，后续任务见[建设记录](PROGRESS.md)。

## 本地运行

网站使用 Node.js 26.7.0（当前验证环境）与 npm。完整正文的 Python 检查使用 Python 3.12 及锁定的数值库；12 个项目练习仍只依赖 Python 标准库。构建和阅读静态网站不需要安装这些 Python 第三方包。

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
npm run test:e2e               # 本机使用已安装的 Chrome
```

Prolog 章另附真实 SWI-Prolog 运行包；在根目录运行 `npm run setup:prolog` 安装固定依赖，然后执行 `npm run demo:prolog` 和 `npm run test:prolog`。这套运行包不影响静态网站构建；环境、范围与许可见[配套说明](../src/examples/prolog/README.md)。

CI 使用 Playwright Chromium。首次在 CI 环境安装浏览器时运行 `npx playwright install --with-deps chromium`。端到端测试使用独立的 4322 端口，不占用实时预览。

如需逐条复核浏览器执行，先完成静态构建，在一个终端运行 `npm run preview -- --port 4323`，另一个终端执行 `npm run test:browser-programs`。更换端口时用 `AI_WIKI_READER_PORT` 指定。该检查逐条对照中英文网页、源文件和实际 Worker，拦截外站请求，每 32 条重启解释器。它验证程序能执行，数值正确性仍由独立数学测试和逐题核查覆盖。桌面脚本另用 `requirements-examples.txt` 中的环境验证。

核对线上版本时，先对照 GitHub 的提交 SHA 和 Workers Builds 结果。切到已部署的提交，执行 `npm ci`、`npx playwright install chromium` 和 `npm run test:production`。该命令直接访问 [线上站点](https://ai-wiki.horace-maxwell-dong.workers.dev/en/)，使用独立浏览器上下文，不启动本地服务器。失败截图在 `.cache/production-tests/`。如需定位单一流程，可用 `npm run test:production -- browser-programs.spec.ts` 复测中英文 Python 与下载。

`npm run validate:release` 是完整版门禁：当前**应当失败**，因为全文、审校、时间线和论文导读尚未达到目标。不要删除门禁或降低数量来发布“完整版”。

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

## English

AI Wiki is a work-in-progress, bilingual reference built with Astro, MDX, React islands, KaTeX, and Pagefind. Its 24 volumes cover 1,000 topics with 2,000 articles across both languages, 24 interactive labs and 12 downloadable Python baselines. The preview includes 200 short paper guides and 21 extended guides. The full edition still needs 179 extended guides and the final review.

Run `npm ci`, `npm run build`, and `npm run dev`, then open `/en/`. No login or paid API is required. All third-party editorial reference files retain their original licenses; see [third-party notices](../THIRD_PARTY_NOTICES.md).
