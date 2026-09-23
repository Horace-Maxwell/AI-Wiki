"""Record verified 014b publication without rewriting earlier QA or handoff history."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014b'
def main():
 assert '7 passed' in (E/'e2e.txt').read_text() and 'Ran 5409 tests' in (E/'algorithms.txt').read_text()
 assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==661
 report='''# 014b：检索与RAG工程七题出版验收

写作、程序、构建与页面测试2026-09-20；最终截图实看和验收2026-09-23。事实截点2026-09-04。新增向量数据库、分块、查询扩展、RAG、RAG评估、GraphRAG、检索反馈七题十四篇，37公式对、28解释答案、七原创程序、28计算SVG、8新Source及3项精确复用。累计661主题/1322正文、1498来源、584Python+1Prolog，第14批11/50。

## 内容与核验范围

[研究记录](../../editorial/pending-014/source-evidence-014b.md)逐项区分八份PDF限定方法文本、三张实际看过的公式页、IIR新增第9章片段和DPR/Faiss既有核读。四GitHub项目只读固定README选定行与许可开头，没有复制运行上游代码，也没有把下载当全文核验。旧Source对象保持原值。

正文分别解释记录生命周期与索引、原文偏移与模型词元预算、词汇扩展与漂移、两种潜在文档边际化、支持与事实/引用、社区与跨组证据、反馈更新与留出评估。RAG程序确实训练有限生成表，但没有文本编码器或真实语料检索；GraphRAG程序穷举小图分区并聚合来源，不冒称Leiden或LLM抽取复现。评估程序使用原创有限命题标签，不冒称通用语义裁判。每篇四类练习有解释答案，两种语言逐节对应。

## 检查与保全

50原型、78实际MDX、12数值/图、90联合及104正式候选检查通过；全新候选目录七命令通过后才冻结42payload，69候选文件与生产一致。初版测试纠正了分词数量、排序预期，并保留改动前例子；代码复核为零计数/零背景权重的EM补出NaN回归，再修正责任除法和零计数对数似然。正文明确额外历史数组空间。先修ID误写在注册前拒绝并修正。所有原件与失败日志保留。

初版42响应式组合已通过，但实看发现RAG图缺少“两个文档先验各半”条件，及两处中文句号孤行；保全初稿后修图，再验12数值与42组合，并重新实看14张选定图。最终正文无冻结后变更。[逐题质量](../../editorial/pending-014/quality-review-014b.json)、[草稿检查](../../editorial/pending-014/source-evidence-014b-drafts.md)及[联合记录](../../editorial/pending-014/source-evidence-014b-integrated.md)记录实际范围。这是单AI作者检查，不是独立人工同行评审。

## 页面与交互

5409算法回归（49.979秒）、60Vitest、170类型文件及2KaTeX守卫通过；1322正文搜索索引、1392HTML内部链接与5602显示公式通过。7条完整双语E2E通过（1.3分钟），覆盖别名/正文搜索、同题语言切换、先修跳转、测验、复制回调、公式/代码局部滚动及390/768/1536布局。

| 检查 | 结果与证据 |
|---|---|
| 页面身份、非空与错误遮罩 | 七题中英路由、h1、正文及无框架遮罩断言通过 |
| 交互 | 搜索到当前主题，语言切换保持主题，测验与复制回调有预期反馈 |
| 运行错误 | E2E未见未处理页面错误；独立图工具额外检查控制台、HTTP与字体回退 |
| 视觉 | 每题中文手机、英文桌面和中文手机图，共21张最终截图实际查看；14张独立图实看，42响应式组合通过 |
| 预览 | 已核4323进程属于本仓库，首页和十四正文共15路径HTTP200；静态E2E独占4325，无新增用户标签 |

Browser plugin not available，使用已有Chrome及仓库Playwright。保留浅色背景、蓝色强调、目录与技术阅读布局，没有改共享UI。截图范围未见裁切；不宣称逐像素检查了整篇长文。不变收藏与进度流程未重跑，未验证其他浏览器；复制回调采用替身，不声称系统剪贴板已实际读写。

主要命令：`npm run check`、`npm run lint:prose`、`npm test`、`npm run build`、`node --import tsx scripts/validate-content.ts --report`、`.venv/bin/python scripts/check-links.py`、`AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/rag-systems.spec.ts`。check与build串行，搜索和E2E使用最终构建。

相对基线f45679fa6750c04b11baee3b5d3e1e2c705ae99e保全旧正文、冻结、来源、纠错和恢复payload，见[保全](../../editorial/pending-014/preservation-014b-publication.json)与[最终验收](../../editorial/pending-014/publication-validation-014b.json)。私有远端与CI另按准确提交SHA核查，空CI不等于通过。

## 继续建设

仍缺339主题/678正文、200实质论文导读、配套深化和整版验收。下一组六题为推荐系统、协同过滤、推荐矩阵分解、隐式反馈、内容推荐、因子分解机，见[014c接续](../../editorial/pending-014/intake-014c.md)。用户要求账户任一已知用量窗口剩余20%时暂停并保持续做；2026-09-23查询每周剩余98%，五小时窗口未返回。
'''
 with (R/'docs/research/014-rag-systems-publication.md').open('x') as f:f.write(report)
 p=R/'README.md';s=p.read_text();assert s.count('654 个主题的 1,308 篇')==1;p.write_text(s.replace('654 个主题的 1,308 篇','661 个主题的 1,322 篇'))
 summary='第14批向量数据库、分块、查询扩展、RAG、RAG评估、GraphRAG及检索反馈新增七题十四篇、37公式对、28解释习题、8新来源（3项精确复用）与28SVG，本批11/50。104正式候选后冻结42payload；5409算法、60Vitest、170类型文件、1322索引、1392HTML/5602公式及7双语E2E通过，21最终页面图实看。见[出版验收](research/014-rag-systems-publication.md)。当前661主题/1322正文，仍缺339主题/678正文、200实质导读与配套深化；接续推荐系统六题。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第14批延迟交互、ANN');a=s[:i]
 for x,y in [('654','661'),('1,308','1,322'),('577','584'),('第14批4/50','第14批11/50'),('2026-09-06—2026-09-20','2026-09-06—2026-09-23')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 handoff='''# 014b七题验收完成；接续推荐系统六题

累计661主题/1322正文、1498Sources、584Python+1Prolog，第14批11/50。七题十四篇、37公式对、28答案对、8新来源另3精确复用、28SVG。50原型/78实际MDX/12图/90联合/104正式候选通过，42冻结payload、69候选与生产一致；5409算法、60Vitest、170类型文件、7双语E2E通过。21最终页面图和14独立图实际查看，42响应式组合通过。见[验收](../../docs/research/014-rag-systems-publication.md)。

禁止重跑014b configure/assemble/integrate/prepare/publish覆盖冻结证据。EM零计数/零噪声NaN的失败和修复已保全；初版分词/排序预期、查询扩展反例设计、先修ID及图条件/换行修订均保留。正文没有冻结后变更。来源核读限于记录的物理页/文本，不冒称全文、原论文基准或人工同行评审。

下一组见[intake-014c.md](intake-014c.md)：推荐系统、协同过滤、推荐矩阵分解、隐式反馈、内容推荐与因子分解机。暂只有来源发现线索，尚未方法研究/写稿。基线f45679fa6750c04b11baee3b5d3e1e2c705ae99e全部旧内容保全，私有远端与CI另按准确SHA核。额度规则继续有效：任一已知Codex账户窗口剩余≤20%保存并暂停；2026-09-23每周余98%，五小时未知。

---

'''
 p=P/'NEXT.md';p.write_text(handoff+p.read_text())
 p=R/'docs/QA.md';p.write_text('# 2026-09-23：014b检索与RAG工程七题\n\n'+summary.replace('(research/','(research/')+'\n\n初稿失败及EM数值边界修复均保全，图补等先验条件并修换行；无冻结后正文改动。写作/自动检查9月20日，最终截图实看与验收9月23日。单AI技术检查，非独立人工审校或整版完成。\n\n---\n\n'+p.read_text())
 print('661-topic progress saved; previous QA and handoff retained.')
if __name__=='__main__':main()
