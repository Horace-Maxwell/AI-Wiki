"""Record verified 014a publication and preserve earlier handoff/QA bytes."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014a'
def main():
 assert '4 passed' in (E/'e2e.txt').read_text() and 'Ran 5305 tests' in (E/'algorithms.txt').read_text()
 assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==654
 report='''# 014a：延迟交互与向量索引四题出版验收

2026-09-20；事实截点2026-09-04。新增延迟交互、近似最近邻、HNSW、乘积量化四题八篇，23公式对、16解释答案、四完整原创程序、16计算SVG、五新Source和一项精确复用。累计654主题/1308正文、1490来源、577Python+1Prolog，第14批4/50。

## 研究与教学

[逐篇来源/双语核对](../../editorial/pending-014/source-evidence-014a-drafts.md)记录ColBERT、HNSW两版本、PQ和Faiss共13方法页实看，HAL封面确认2011期刊与2013存档不同，PQ最新入口/固定v2字节一致。三作者仓库固定README前25行/许可前8行，hnswlib参数段另核；SBERT复用013j已经读到的范围。没有复制原论文图或执行上游代码，没有把下载当全文核验。

原创程序分别计算MaxSim/池化和padding反例，训练粗分区索引并检查过滤，真实增量构建HNSW分层图，训练乘积码本并查表。图来自实际程序数据。明确区分固定词元算子与上下文模型、邻居召回与人类相关性、ef与实际距离次数、出边剪枝与永久双向边、ADC精确重建距离与原向量近似距离，以及uint8实际字节与理想位数。没有声称复现ColBERT、hnswlib、Faiss生产性能或公共基准。

## 检查与保全

28原型、44实际MDX、9图、53联合、61正式候选通过；七项候选命令完成后冻结24payload，42候选与正式文件完全一致。独立手算、循环/穷举对照、层成员/出度、Lloyd失真非增与三角误差界均实际运行。

冻结前代码复核去掉ADC输入校验时隐藏的全库解码，并增加禁止重建的回归检查，stdout不变，原件保留。先修ID两次在创建settings前被拒绝，修为既有ID。两处英语图数字空格修正；字体回退下两手机标题越界后缩短并重新验图。正式测试patch.object的裸模块名未转换曾导致一项NameError；只修测试绑定，在全新stage重验通过。E2E正文查找词从只在审校出现的“互反”换成正文“死角”；类型检查在最终E2E生成后重跑。没有冻结后改文章，所有失败/修订保留。

[逐题质量表](../../editorial/pending-014/quality-review-014a.json)与[联合记录](../../editorial/pending-014/source-evidence-014a-integrated.md)绑定实际检查范围。23公式、16答案及两语言论证逐节对照；这是单AI作者技术检查，不是独立人工同行评审。

## 最终网站检查

5305算法回归（43.243秒）、60Vitest、169类型文件及2KaTeX守卫通过；1308篇搜索索引、1378HTML链接及5528显示公式通过。四条完整双语E2E在38.9秒通过：正文/别名搜索、同题语言切换、先修跳转、测验、复制回调、公式/代码局部滚动与390/768/1536布局。

| 项目 | 证据 |
|---|---|
| 页面身份/非空/框架错误 | 四题中英路由、h1及正文断言通过，无错误遮罩 |
| 交互及错误 | 搜索返回当前题，切换语言保持主题，测验反馈及复制回调通过，无未处理页面错误 |
| 视觉 | 每题中文手机、英文桌面、中文390图共12张最终截图逐张实看；8独立图实看，24响应式及字体组合检查通过 |
| 预览 | 原4323进程目录正确，首页与八文共9路由HTTP200；静态Chrome独占4325，无新增用户标签 |

Browser plugin not available，使用已安装Chrome与仓库Playwright。保留确认的浅色、蓝色强调、目录和阅读结构，没有改共享布局。截图范围未见裁切，不等于全篇逐像素审查；未重跑不变收藏/进度，不测试其他浏览器。复制回调为替身，不声称真实系统剪贴板读写。

相对基线e5ae0dffa4b919a3b983d1c4d54a659c350482f5，所有旧正文/冻结/纠错/来源对象及恢复payload保全。见[保全](../../editorial/pending-014/preservation-014a-publication.json)与[最终验收](../../editorial/pending-014/publication-validation-014a.json)。私有备份和准确SHA的CI另核，空CI不等于通过。

## 剩余范围

仍缺346主题/692正文、200实质论文导读、配套深化及整版验收。接着写向量数据库、分块、查询扩展、RAG、RAG评估、GraphRAG、检索反馈七题；八PDF/四固定公开项目已缓存，尚未方法核读，见[014b接续](../../editorial/pending-014/intake-014b.md)。
'''
 with (R/'docs/research/014-vector-index-publication.md').open('x') as f:f.write(report)
 p=R/'README.md';s=p.read_text();assert s.count('650 个主题的 1,300 篇')==1;p.write_text(s.replace('650 个主题的 1,300 篇','654 个主题的 1,308 篇'))
 summary='第14批延迟交互、ANN、HNSW与乘积量化新增四题八篇、23公式对、16解释习题、五新来源（另一项精确复用）和16SVG，本批4/50。61正式候选后冻结24payload；5305算法、60Vitest、169类型文件、1308索引、1378HTML/5528公式及四双语E2E通过，12最终页面图实看。见[出版验收](research/014-vector-index-publication.md)。当前654主题/1308正文，仍缺346主题/692正文、200实质导读与配套深化；接续RAG工程七题。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第13批神经检索、双编码器');a=s[:i]
 for x,y in [('650','654'),('1,300','1,308'),('573','577'),('第13批50/50 |','第13批50/50，第14批4/50 |')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 handoff='''# 014a四题已出版；接续RAG工程七题

累计654主题/1308正文、1490Sources、577Python+1Prolog，第14批4/50。四题八篇、23公式对、16答案对、五新来源另一精确复用、16SVG。28原型/44实际MDX/9图/53联合/61正式候选通过，冻结24payload，42候选与生产一致。最终5305算法、60Vitest、169类型文件、四双语E2E通过；12最终页面图、8独立图实看，24图响应式组合通过。见[验收](../../docs/research/014-vector-index-publication.md)。

禁止重跑014a configure/assemble/integrate/prepare/publish覆盖冻结与证据。原型初测通过，但代码复核去掉ADC校验隐藏解码并新增防重建检查；输出未变，原件保留。先修ID纠正；两手机标题fallback溢出及数字空格修复保留。首次正式61项中patch.object(pq,...)裸模块未被生成器绑定导致一项NameError，保全后只修测试；fresh stage-014a-reviewed七命令全通过再apply。正文查找词改用实际存在的死角，最终E2E后类型169文件重跑。无冻结后改稿。

四程序demo返回JSON；ANN为engineering，其余concept；公式6/5/6/6。HNSW按v4真实增量图，M4/efC20/cap12，剪枝只改局部出表、不保证永久互反；PQ为真实码本训练，uint8未打包；late为设定词元算子，不冒称ColBERT训练。正式算法统一article_module，包括patch.object裸模块参数。图复用vector-index→finetuning及既有链。

下一组见[intake-014b.md](intake-014b.md)：vector-databases、chunking、query-expansion、rag、rag-evaluation、graph-rag、retrieval-feedback。八PDF与四项目固定README/许可已缓存，尚未读首页/方法/许可内容；已有IIR2009 Source原对象另存existing-sources.json。先核论点再写，不能用下载代替研究或用模板抽取冒称生成模型。

本轮基线e5ae0dffa4b919a3b983d1c4d54a659c350482f5，旧内容/来源/纠错保全。预览4323复用9路径200；静态Chrome4325，不新增用户标签。私有备份准确SHA及CI提交后核，空CI非成功。仍缺346主题/692正文、200实质导读及配套深化和整版验收。

---

'''
 p=P/'NEXT.md';p.write_text(handoff+p.read_text())
 p=R/'docs/QA.md';p.write_text('''# 2026-09-20：014a延迟交互与向量索引四题

四题八篇、23公式对、16解释答案、五新来源另一复用、四完整程序与16计算SVG。28原型/44实际MDX/9图/53联合/61正式候选后冻结；5305算法、60Vitest、169类型文件/2KaTeX守卫、1308索引、1378HTML/5528公式与四双语E2E通过。12最终页面图、8独立图实看，24图响应式组合通过。

ADC隐藏解码校验、先修ID、图标题/空格、正式测试模块绑定和E2E查找词的初稿/失败/修后证据均保全；无冻结后文章改动。单AI作者检查，非独立人工审校或整版完成。见[验收](research/014-vector-index-publication.md)，私有远端与CI另按准确SHA核验。

---

'''+p.read_text())
 print('654-topic progress saved; prior QA and handoff retained.')
if __name__=='__main__':main()
