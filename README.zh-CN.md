<a id="readme-top"></a>

<div align="center">

[English](README.md) · **简体中文**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
  <img alt="AI Wiki：人工智能中英双语百科" src="docs/assets/banner-light.png" width="100%">
</picture>

### 从一个想法讲到能跑的代码：中英双语的人工智能百科

[![Check](https://img.shields.io/github/actions/workflow/status/Horace-Maxwell/AI-Wiki/check.yml?branch=main&style=for-the-badge&label=check)](https://github.com/Horace-Maxwell/AI-Wiki/actions/workflows/check.yml)
[![License](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY--SA%204.0-blue?style=for-the-badge)](#许可)
[![Languages](https://img.shields.io/badge/languages-中文%20%7C%20English-1d5cff?style=for-the-badge)](#能得到什么)
[![Topics](https://img.shields.io/badge/topics-1000%20%2F%201000-0f172a?style=for-the-badge)](docs/coverage.json)

[在线阅读](https://ai-wiki.horace-maxwell-dong.workers.dev) · [能得到什么](#能得到什么) · [快速开始](#快速开始) · [怎么检查](#每篇文章怎么检查) · [路线图](#路线图) · [常见问题](#常见问题)

</div>

> **[读 200 篇中英双语论文导读](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/papers/)**，也可以[下载离线论文库](https://ai-wiki.horace-maxwell-dong.workers.dev/examples/ai-wiki-papers.zip)。完整解压，打开 `zh.html` 读中文，`index.html` 读英文。算例离线可用，访问论文原文需要联网。

```sh
git clone https://github.com/Horace-Maxwell/AI-Wiki && cd AI-Wiki && npm ci && npm run build && npm run preview
```

<p align="center"><img alt="AI Wiki 首页" src="docs/assets/home-zh.png" width="100%"></p>

> **核查状态（公开预览版，2026 年 12 月 10 日）。** 这些文章还没有经过人工审核。全部 2,000 篇（1,000 个主题）都由 AI
> 查资料并撰写：第 1—727 个主题由 OpenAI Codex 于 2026 年 9 月完成；第 15 批最后 23 个主题、第 16—19 批全部主题和第 20 批的
> 8 个主题由 Claude 子代理于 2026 年 12 月完成；第 20 批其余 42 个主题的正文由 Gemini 应用（Neon 模型）根据 Claude 子代理整理的
> 事实和代码撰写。前 727 个由 Codex 自己核查；其余 273 个各由一个没有参与撰写的 Claude 子代理核查。
> 核查运行了程序、重推了公式、回读了引用资料的对应页码，并逐节对照两种语言；每篇核查覆盖了什么记在
> `src/data/reviews.json`。分步动图、动手项目和 200 篇论文短导读大多由 Gemini 起草、由 Claude 核查，同样没有经过人工审核。
> 新增的 179 篇论文深读由 Codex 编写并自查，核读范围见[逐篇记录](editorial/learning-studio/paper-reviews/README.md)。请把本站当作学习辅助，重要结论请回到引用资料核对。

## 先动手试试

点页眉的**导读**，或在输入框外按 `?`。也可以选一个感兴趣的问题，直接打开相应的步骤。

| 问题 | 试试看 |
| --- | --- |
| [为什么讲 AI 的起源会提到两个年份？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/wiki/ai-origins/?walk=example) | 找到提案的落款日期，再找提案说的那个夏天。点开原文核对。 |
| [处理对两组都有帮助，合起来看怎么反倒变差了？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/labs/causal/?walk=example) | 比较两次运行。人群比例改变后，哪一行的结果变了符号？ |
| [误差怎样传回前面的权重？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/learn/backprop/?walk=example&walkStep=3) | 把第二个权重从 4 降到 3.5。点**代入当前数值**，对照原例，看看两个斜率怎么变。 |
| [Transformer 怎么防止模型偷看后文？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/wiki/transformer/?walk=compare&frames=3.6) | 固定 A，只动 B。观察第一个词从第三个词那里取走了多少信息。 |
| [为什么第二个键能分到 80.4% 的权重？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/learn/qkv/?walk=example&walkStep=2) | 如果把第二个键的第二项从 2 改成 1，权重会怎么分？先猜，再拖滑块。碰到陌生的记号，点**读懂符号**。 |

[![两个键的注意力计算，左边逐步推算，右边拖动滑块观察权重](docs/assets/guide-zh.png)](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/learn/qkv/?walk=example&walkStep=2)

接着去[论文页的四词例子](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/papers/attention-all-you-need/#qkv)，保持查询和键不变，只改一个值。权重变了吗？输出呢？再[拆开训练过的注意力头](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/explainers/train-gpt/?step=attention)，看看这些向量从哪里来。

在当前检出中运行 `npm ci` 和 `npm run dev`。从 `/zh/study/python/` 开始，也可以直接到 `/zh/study/backprop/`，跟着一个权重看梯度怎样往回传。把路径开头的 `/zh/` 换成 `/en/` 即可看英文版。

- 跟着 12 步练习走一遍。24 卷都有能调参数的例子，共 32 个，另有 18 段外部视频课和 8 个 Python 调试任务。
- 在 `/zh/explainers/train-gpt/` 训练一个小模型。默认词表下有 744 个参数。换词表，观察参数量如何变化，再用 [NumPy 程序](public/examples/tiny-gpt.py)复算。
- 在 `/zh/explainers/kv-cache/` 比较增量解码、分组查询、分页、压缩与 DeepSeek-V4 的分层读取量。
- `/zh/visuals/` 收录 1,203 个可逐步播放的图解。在 `/zh/papers/` 可以任选一篇论文，也可以跟着路线串读。
- [第四个词能改变第二个词的输出吗？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/papers/attention-all-you-need/#predict) 先猜，再点「对照两次计算」。沿着第四个词的权重、贡献和最后的输出往下看。关掉因果掩码，再试同样的分数。
- [两位专家各占一半权重，贡献也一样吗？](https://ai-wiki.horace-maxwell-dong.workers.dev/zh/papers/outrageously-large-neural-networks/#predict) 看到第 3 步，两位专家分别给出 6 和 2，贡献分别是 3 和 1。选中步骤按钮后，左右方向键切换步骤，Esc 返回题目。
- 在 `/zh/papers/causal-diagrams-empirical-research/?rows=2-1#research` 看一个反转。没考虑任务难度时，发提醒的那组完成率更低。改为比较第 3、4 行，展开「逐行看怎么算」，再用 Python 改变难题比例。遇到 Bagging 这类引用实测结果的图表，可从图下方的页码跳回论文核对。
- 到 `/zh/papers/mamba/#compare-task` 先把参数量对齐，再看看最后两个准确率列分别表示什么。点「在图中比较这两行」就能选中较大的模型，展开解答即可验算。148 张原文数据图各有一道[读图练习](editorial/learning-studio/paper-reviews/source-pages.md)，52 张教学图则可逐行检查推算过程。
- 运行 `npm run build` 后，解压 `dist/examples/ai-wiki-papers.zip`，打开 `zh.html` 或 `index.html` 就能离线阅读。每篇都附中英文图解版 Jupyter 笔记本和 Python 脚本。查看论文原文仍需联网。
- 喜欢在纸上推算？可以[生成中英文图解练习册](docs/DEVELOPMENT.md#论文配套练习册)。选一条路线，照着图表算一遍，再点页码核对解答和出处。

笔记与进度保存在当前浏览器。到 `/zh/learning/` 可一起导出备份，文件含笔记原文。点击视频链接才会访问 YouTube。核查范围与限制见[交接记录](editorial/learning-studio/NEXT.md)。

## 能得到什么

AI Wiki 是一部静态的人工智能双语百科，从达特茅斯会议提案、贝叶斯定理，一直讲到 Transformer、扩散模型、强化学习和多智能体系统。每个主题有中文、英文各一篇，逐节对应，可以用任一语言阅读，也可以在页面中途切换。

多数文章走同一条路线：先给一个具体问题，再讲定义和假设，推导时写出关键步骤，然后是一段能运行的小程序、它的局限、四道带解答的练习，最后连到相关研究。

| | |
|---|---|
| **从零学** | 给完全没学过编程的人准备的 45 节课，从第一行 Python 学到看懂大语言模型。每课都有能动手操作的图，代码直接在网页里运行，还能逐行看：每一行做了什么，变量里装着什么，屏幕上显示什么。45 课中英文全部上线。 |
| **14 个大型互动图解** | 给一个小 Transformer 输入句子，一步步走完反向传播，画个图形看卷积网络怎样认出它，点几个点对比四种经典方法，让六种优化器赛跑下山，给 A* 搭一座迷宫，让机器人从奖励里学走路，把噪声变成数据，现场训练 GAN，按意思搜索自己的笔记，或者让线索在贝叶斯网络里传开。全部在浏览器里现场计算，还能点开看数字是怎么算出来的。 |
| **1,000 个主题，2,000 篇文章** | 24 卷全部完成；每篇至少引用两项真正读过的资料。 |
| **923 个可运行示例** | 文章里的每段 Python 都在 CI 中实际运行，正文中的数字来自运行输出。 |
| **24 个浏览器实验** | 改一个参数，先预测结果，再看真实的计算过程。 |
| **走进 Transformer** | 用本站条目训练的真实小模型，直接在网页里运行：输入句子、展开任意注意力分数、关掉某个头。 |
| **61 门公开课程** | 斯坦福、CMU、MIT 等，按学科和难度排列，链接到官方页面。 |
| **每篇文章都有动图** | 1,000 个主题各有至少一张分步展开的图，中英文都配大白话说明。 |
| **200 篇论文深读** | 任选一篇或跟着 32 条路线串读。每篇都有简明导读和深入分析，能先做预测、看图验算、改写 Python 程序，再核对带讲解的题目。[核查记录](editorial/learning-studio/paper-reviews/predictions.md)区分了教学算例与论文报告的数据。 |
| **12 个动手项目** | 一小步一小步做出能用的程序：垃圾短信过滤器、搜索引擎、会找出口的机器人。代码直接在网页里运行。 |
| **300 条历史记录** | 带日期和出处，可按年代和研究方向筛选。 |
| **4 条学习路线** | 按先修关系排好顺序，从基础走到当前方法。 |
| **中英文搜索** | 标题、正文、双语术语、别名和缩写，全部离线可用。 |
| **学习记录只存在本地** | 收藏、已读和测验结果保存在你的浏览器里，可导出、导入 JSON。 |
| **无需账号，不做追踪** | 纯静态网站：不登录，没有统计脚本，页面框架不向外部发请求。 |

<p align="center"><img alt="文章页：纳什均衡" src="docs/assets/article-zh.png" width="100%"></p>

<div align="right"><a href="#readme-top">⬆ 回到顶部</a></div>

## 为什么做

只讲直觉的科普和原始论文之间距离很远。这个项目一次只讲一个概念，试着把两头接起来：这个想法解决什么问题、依赖什么假设、在小例子上怎么手算、代码会输出什么、在哪里会失效。做成双语，是因为很多好的教学材料只有其中一种语言的版本。

它也是一次实验：当每个说法都必须能追溯出处时，AI 写的参考资料能做到什么程度。作者遵守的规则见 [`AGENTS.md`](AGENTS.md) 和 [`docs/governance/`](docs/governance/README.md)。

## 快速开始

需要 Node.js 26.7.0（见 `.node-version`）和 npm。构建网站无需另装 Python。首次构建需联网下载 npm 依赖和锁定的 Pyodide 软件包。之后本地阅读、搜索和浏览器内的示例都用 `dist/` 里的文件。查外部资料和观看视频需要联网。

```sh
npm ci
npm run build      # 校验内容，构建网站和两套搜索索引
npm run preview    # 在 http://127.0.0.1:4321/zh/ 预览 dist/
```

编辑时用 `npm run dev` 实时预览。完整检查（包括运行每篇文章的 Python 示例）见 [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)。

## 每篇文章怎么检查

```mermaid
flowchart LR
  A[读资料<br/>记录读了哪些页] --> B[写中英文<br/>章节、公式、代码一致]
  B --> C[运行示例<br/>数字取自输出]
  C --> D[第二轮 AI 检查<br/>重跑、重推、回读资料]
  D --> E[审校记录<br/>绑定文件 SHA-256]
  E --> F[CI：结构、代码、<br/>数学测试、链接、端到端]
```

- **资料：** 每篇都写明作者实际读过的页码、章节或代码行；超出范围的说法会删掉。
- **双语对应：** 校验器要求两种语言的章节锚点、代码块、独立公式和引用完全一致。
- **审校记录：** 检查结果记在 [`src/data/reviews.json`](src/data/reviews.json)，绑定每个最终文件的 SHA-256。改了文章却没有重新检查，CI 会失败。
- **这不是什么：** 这些是 AI 检查。目前还没有人类领域专家审过这些文章。

<div align="right"><a href="#readme-top">⬆ 回到顶部</a></div>

## 常见问题

<details>
<summary><b>谁写的？</b></summary>

第 1—727 个主题由 OpenAI Codex 在 2026 年 9 月 5 日至 24 日撰写并检查。第 15 批最后 23 个主题、第 16—19 批全部主题和第 20 批的 8 个主题由 Claude 子代理在 2026 年 12 月撰写；第 20 批其余 42 个主题由 Claude 子代理查证事实、编写代码，Gemini 应用（Neon 模型）撰写正文。12 月的每个主题都由另外的 Claude 子代理检查。项目所有者确定范围、规则和审校流程。每篇的检查者都记录在案。
</details>

<details>
<summary><b>内容截至什么时候？</b></summary>

本版的事实截点是 **2026 年 9 月 4 日**。之后的事件、模型和版本有意不写入。
</details>

<details>
<summary><b>数字可信吗？</b></summary>

每篇文章里的数字来自它自己的程序，每次改动 CI 都会重跑。小规模合成数据上的结果会标明，不代表工业级性能。对论文的引述只限于作者读过的页码，页码写在资料说明里。
</details>

<details>
<summary><b>发现错误怎么办？</b></summary>

请开一个 issue，写明文章链接和错在哪里，最好附上出处。纠错会留下记录，不会悄悄覆盖；见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。
</details>

<details>
<summary><b>可以自己部署一份吗？</b></summary>

可以。`npm run build` 会在 `dist/` 生成纯静态文件，放在任意域名的根路径下即可。见 [`docs/DEPLOY.md`](docs/DEPLOY.md)。
</details>

## 路线图

- [x] 第 1—16 卷：历史、数学、概率、计算、符号主义、机器学习、神经网络、训练、表示学习、视觉、自然语言处理、音频、生成模型、大语言模型、检索、强化学习
- [x] 公开预览门槛（`npm run validate:preview`）
- [x] 第 16 批：剩余的智能体工程主题、机器人，以及第一组因果主题
- [x] 第 17 批：其余因果主题、可解释性、不确定性、MLOps、分布式训练与推理服务
- [x] 第 18 批：部署与效率、机器学习运维、隐私、数据与指标、评测实践
- [x] 第 19 批：产业、科学、医疗与公共服务中的 AI 应用，应用落地，负责任 AI、公平性与隐私
- [x] 第 20 批：安全与防护、治理、对齐、进化与软计算、前沿
- [x] 200 篇给初学者的论文短导读
- [x] 每篇文章都有分步动图
- [x] 200 篇深入的论文导读，含实验条件与带答案的问题
- [ ] 人类领域专家审校

当前数字以 [`docs/coverage.json`](docs/coverage.json) 为准。完整版门槛 `npm run validate:release` 在全部目标达成前保持关闭。

## 参与贡献

最有用的贡献是纠错、核对资料和专家审阅。先读 [`CONTRIBUTING.md`](CONTRIBUTING.md) 和 [`AGENTS.md`](AGENTS.md)。

<a href="https://github.com/Horace-Maxwell/AI-Wiki/graphs/contributors"><img alt="贡献者" src="https://contrib.rocks/image?repo=Horace-Maxwell/AI-Wiki"></a>

## Star 历史

<a href="https://star-history.com/#Horace-Maxwell/AI-Wiki&Date"><img alt="Star 历史图" src="https://api.star-history.com/svg?repos=Horace-Maxwell/AI-Wiki&type=Date" width="600"></a>

## 致谢

使用 [Astro](https://astro.build)、[MDX](https://mdxjs.com)、[React](https://react.dev)、[KaTeX](https://katex.org) 和 [Pagefind](https://pagefind.app) 构建。文风参考 [blader/humanizer](https://github.com/blader/humanizer) 和 [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（MIT，固定版本在 `vendor/editorial/`）。感谢所有被引用的论文、书籍和公开课程讲义的作者。

## 许可

- **代码**（网站、脚本、测试、项目和示例程序）：[MIT](LICENSE)。
- **内容**（文章、插图、时间线及其他编辑数据）：[CC BY-SA 4.0](LICENSE-CONTENT.md)。
- 第三方材料保留各自的许可：[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 作者的其他项目

- **[FactPack](https://github.com/Horace-Maxwell/factpack)**：个人每日新闻简报助手
- **[Horosa Skill](https://github.com/Horace-Maxwell/horosa-skill)**：星阙术数 Skill
- **星阙 Horosa 工作站**：[Windows](https://github.com/Horace-Maxwell/Horosa-Web-App-comprehensively-improved-Windows) · [Mac](https://github.com/Horace-Maxwell/Horosa-Web-App-comprehensively-improved-MacOS)
- **[UI-Studio](https://github.com/Horace-Maxwell/UI-Studio)**：给编码智能体的完整界面设计流程，检查结果可核对

<div align="right"><a href="#readme-top">⬆ 回到顶部</a></div>
