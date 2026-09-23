# 014d：推荐架构、序列、目标与覆盖五题出版验收

2026-09-23，事实截点2026-09-04。新增双塔推荐、序列推荐、排序目标、冷启动、推荐多样性五题十篇；31公式对、20解释问答对、五原创程序、20计算SVG，7新来源另3项精确复用。累计672主题/1344正文、1512来源、595Python+1Prolog，第14批22/50。

## 独立问题与核读边界

双塔实际训练两座非线性编码器，检验独立编码缓存和不同训练分母；序列程序学习平滑后缀转移，不冒称SASRec/FPMC；排序程序训练同一评分器的三种目标，区分分级RankNet类偏好与BPR假设；冷启动用四类身份新旧划分和属性交叉岭基线，不冒称LightFM；多样性真实运行MMR，区分求和/均值和不同覆盖分母。

[研究](../../editorial/pending-014/source-evidence-014d.md)明确九份已缓存PDF中实际读取的文本段落与七页实看图。CEUR地址未返回PDF，改为明确的LightFM arXiv v1；早期MMR括号歧义通过同作者TIPSTER定义核清；Ziegler原ILS是配对和，本文平均量另行声明。三GitHub固定截点版本只读选定README行和许可开头，无上游执行/图文代码复制。DPR、Pazzani与Burges旧Source对象保持原值，Burges新增核读位置另存审校。

两种语言的定义、假设、31对公式、程序、数值、例子与20问答逐节核对。编号公式复制工具只复制数学块，不翻译正文或替代审校。[逐题质量](../../editorial/pending-014/quality-review-014d.json)记录单AI作者检查，非独立人工同行评审。训练成绩、合成留出和真实部署效果严格区分，原论文基准未复现。

## 验证与保全

41原型、61实际MDX、10图数值/几何、71联合和81正式候选检查通过；这些阶段存在重叠，不能相加当作独立算法数。全新隔离候选七条命令通过后才冻结30payload，51候选文件与生产一致。首次cold demo的NumPy整数JSON失败已保存原件/日志并加回归；合图脚本误用证据文件名，在任何正文变动前停止，空checkpoint和临时报告已保全，修正后重新合图/校验。没有冻结后正文修改。

全量5584算法测试、60Vitest、172类型文件和2KaTeX守卫通过；静态构建1414HTML，搜索索引1344正文，内部链接及5728显示公式通过。check/build串行，最终构建之后才检查链接、搜索和页面。

## 页面与交互

五条完整双语E2E通过：路由/h1/正文非空、无框架遮罩、别名/正文检索、同题语言切换、先修跳转、测验、复制回调、390/768/1536布局及公式/代码局部滚动；无相关控制台或未处理页面错误。每题中文手机首页、英文桌面首页、中文手机图，合计15张最终截图实际查看。另有10张独立图实看、30尺寸语言组合检查，见[联合记录](../../editorial/pending-014/source-evidence-014d-integrated.md)。

Browser plugin not available，使用已有Chrome和仓库Playwright。复用4323、核监听目录及11路由HTTP200；静态E2E独占4325，未增加用户标签。保持浅色/蓝色强调/目录阅读布局，无共享UI改动。截图范围未见裁切，不宣称逐像素检查完整长文；不变收藏/进度流程和其他浏览器未重跑；复制回调采用替身，不冒称读写系统剪贴板。

主要命令：`npm run check`、`npm run lint:prose`、`npm test`、`npm run build`、`node --import tsx scripts/validate-content.ts --report`、`.venv/bin/python scripts/check-links.py`、`AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/recommendation-advanced.spec.ts`。

相对0a7e9f902d0fda71aa6332aa6a54714f56e38522保全旧正文、冻结、来源及恢复payload；见[保全](../../editorial/pending-014/preservation-014d-publication.json)和[最终验收](../../editorial/pending-014/publication-validation-014d.json)。私有GitHub和准确提交CI另查，空CI记录不等于通过。

## 未完成目标

仍缺328主题/656正文、200实质论文导读、配套深化及整版验收，不能宣称完整版。下一组六题为知识图谱基础与表示，见[014e](../../editorial/pending-014/intake-014e.md)，只做问题规划，未核读方法或写作。用户20%停止线有效：任一已知Codex账户窗口剩余≤20%保存续做并暂停。最近已知周余89%，五小时未知。
