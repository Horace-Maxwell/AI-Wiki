"""Record verified 014c counts while retaining earlier QA and handoff history."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014c'
def main():
 assert '6 passed' in (E/'e2e.txt').read_text() and 'Ran 5503 tests' in (E/'algorithms.txt').read_text()
 assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==667
 report='''# 014c：推荐系统基础六题出版验收

2026-09-23；事实截点2026-09-04。新增推荐系统、协同过滤、推荐矩阵分解、隐式反馈、内容推荐、因子分解机六题十二篇。32公式对、24带解释问答对、六原创Python程序、24计算SVG及7新来源；累计667主题/1334正文、1505来源、590Python+1Prolog，第14批17/50。

## 内容与证据

六篇各自回答流程、邻域、观察评分因子、全对置信目标、属性画像与特征交互的问题。ALS确实求解偏置/潜因子，FM确实训练交互；规则排序不冒称学习模型。候选召回上限、评分缺失与零的区别、两个ALS目标、两种冷启动、非概率分数及二阶/三阶区别都有明确例子。每篇两语言逐节核对，四类练习给出解释答案。合成留出和训练结果不代表行业性能。

[来源记录](../../editorial/pending-014/source-evidence-014c-drafts.md)区分六份PDF的实际文本范围与六张实际查看的来源页。四个GitHub固定版本只读明示README范围与许可开头，未复制/执行上游代码；没有以下载冒充全文核验。正文和图由单AI作者编写与技术检查，不是独立人工同行评审。逐题证据见[质量表](../../editorial/pending-014/quality-review-014c.json)。

## 检查与保全

47原型、71实际MDX、11数值/图形、82联合和94正式候选检查通过。这些是有重叠的阶段检查，不能相加冒充独立算法数。全新隔离候选的七命令通过后，冻结36payload，60候选文件与生产一致。

[修订记录](../../editorial/pending-014/revisions-014c.md)保留两个列表输入兼容性修复、集合花括号的MDX表达式问题及一次范围过宽替换造成的代码SyntaxError；恢复已测代码后通过。实看图示又将矩阵分解的“二阶潜因子”纠正为“二维潜因子”，避免与二阶FM混淆。所有旧输入、日志和图保留，无冻结后正文变更。

全量5503算法测试、60Vitest、171类型文件和2KaTeX守卫通过。最终静态构建产生1404HTML，索引1334正文，内部链接与5666显示公式通过。check/build串行；搜索与浏览器验收使用最终构建。

## 浏览器验收

六条完整双语流程通过，覆盖当前题身份、非空正文、无框架遮罩、别名和正文搜索、同题语言切换、先修跳转、测验反馈、复制回调，以及390/768/1536布局的局部公式/代码滚动。没有相关控制台或页面错误。每题中文手机首页、英文桌面首页及中文手机图，共18张最终截图实际查看。

独立图36尺寸/语言组合通过；初版12张选定图实看，修订后矩阵分解两图重看，其余11张当前选定图与已看图逐字节相同。实际范围见[联合记录](../../editorial/pending-014/source-evidence-014c-integrated.md)。图有真实数值、正负轴和实验条件，截图范围无裁切；不宣称逐像素读过整篇长文。

Browser plugin not available，采用已有Chrome及仓库Playwright。复用4323预览、核对进程工作目录与13路由HTTP200；静态E2E使用4325，不新增用户标签。沿用浅色/蓝色强调/目录阅读布局，没有修改共享UI。未重跑未改动的收藏/进度流程或其他浏览器；复制使用回调替身，不声称核验系统剪贴板读写。

主要命令：`npm run check`、`npm run lint:prose`、`npm test`、`npm run build`、`node --import tsx scripts/validate-content.ts --report`、`.venv/bin/python scripts/check-links.py`、`AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/recommendation.spec.ts`。

相对c9c3605c72f88017f76f326dadcc448d49d90ec9的[保全](../../editorial/pending-014/preservation-014c-publication.json)与[验收](../../editorial/pending-014/publication-validation-014c.json)绑定实际文件。GitHub仍为PRIVATE，私有推送和CI须另核准确提交SHA；没有CI记录不能称CI通过。

## 待办

仍缺333主题/666正文、200实质论文导读、配套深化与整版验收。下一组五题见[014d](../../editorial/pending-014/intake-014d.md)，当前只规划问题，未进行方法核读或写作。用户20%停止线继续有效：任一已知Codex账户窗口剩余≤20%保存续做并暂停；最新查询周余95%，五小时未知。
'''
 with (R/'docs/research/014-recommendation-publication.md').open('x') as f:f.write(report)
 p=R/'README.md';s=p.read_text();assert s.count('661 个主题的 1,322 篇')==1;p.write_text(s.replace('661 个主题的 1,322 篇','667 个主题的 1,334 篇'))
 summary='第14批推荐系统、协同过滤、推荐矩阵分解、隐式反馈、内容推荐及因子分解机新增六题十二篇、32公式对、24解释习题、7新来源与24SVG，本批17/50。94正式候选后冻结36payload；5503算法、60Vitest、171类型文件、1334索引、1404HTML/5666公式和六双语E2E通过，18最终页面图实看。见[出版验收](research/014-recommendation-publication.md)。当前667主题/1334正文，仍缺333主题/666正文、200实质导读及配套深化；接续推荐架构与评估五题。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第14批向量数据库、分块');a=s[:i]
 for x,y in [('661','667'),('1,322','1,334'),('584','590'),('第14批11/50','第14批17/50')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 handoff='''# 014c六题验收完成；接续推荐架构与评估五题

累计667主题/1334正文、1505Sources、590Python+1Prolog，第14批17/50。六题十二篇、32公式对、24答案对、7新来源、24SVG。47原型/71实际MDX/11图/82联合/94正式候选通过，36冻结payload、60候选与生产一致；5503算法、60Vitest、171类型文件与六双语E2E通过。18最终文章截图实看，独立图36组合通过；12选定图实看后复看修订的矩阵分解图，其余11张与当前字节相同。见[验收](../../docs/research/014-recommendation-publication.md)。

禁止重跑014c configure/assemble/integrate/prepare/publish覆盖冻结。列表输入兼容性、MDX集合表达式及一次错误替换的SyntaxError原件已保全；“二维潜因子”与“二阶FM”修订也保留。无冻结后正文变更。来源仅记录实际物理页/README段落/许可开头，不冒称全文、上游执行、原论文基准或独立人工审校。

基线c9c3605c72f88017f76f326dadcc448d49d90ec9，旧内容/来源/恢复payload均保全。复用4323，静态E2E4325；私有远端和CI另核准确SHA。下一组[intake-014d.md](intake-014d.md)含two-tower-models、sequential-recommendation、ranking-objectives、cold-start、recommendation-diversity，只有问题规划，未方法核读。仍缺333题/666正文、200实质导读与配套深化。

额度停止线：任一已知Codex账户窗口剩余≤20%时，保存续做并将goal标paused；当前2026-09-23周余95%，五小时未返回。默认单代理，按来源重叠分组，高效写作但不省略必要核验。

---

'''
 p=P/'NEXT.md';p.write_text(handoff+p.read_text())
 p=R/'docs/QA.md';p.write_text('# 2026-09-23：014c推荐系统基础六题\n\n'+summary+'\n\n单AI作者核读/编写/检查，非独立人工审校或整版完成；实际范围与失败保全见验收记录。\n\n---\n\n'+p.read_text())
 print('667-topic progress recorded; prior handoff and QA retained.')
if __name__=='__main__':main()
