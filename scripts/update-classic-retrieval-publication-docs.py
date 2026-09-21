"""Record verified classic retrieval progress, retaining prior QA and handoff bytes."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013i'
def main():
 assert '5 passed' in (E/'e2e.txt').read_text();assert 'Ran 5169 tests' in (E/'algorithms.txt').read_text();assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==645
 report='''# 013i：经典检索五题出版验收

2026-09-20，事实截点2026-09-04。新增信息检索、倒排索引、布尔检索、BM25、向量空间检索五题十篇，含23公式对、20解释答案、五完整原创程序、20计算SVG与七新来源。累计645主题/1290正文、1479来源、568Python+1Prolog，第13批45/50。

## 研究与教学

[研究记录](../../editorial/pending-013/research-reading-013i.md)记录IIR2009-04-01在线草稿和Robertson/Zaragoza2009的13方法页图、6页额外文字、五官方HTML限定段落，以及Pyserini固定README25行/许可9行。未重新分发书/PDF、复制图文或执行上游代码；其他神经检索材料仅缓存和身份定位，不冒称读过方法。

五程序共享九条原创文档作为背景，分别演示需求级相关性与候选召回、位置倒排/间隔编码、布尔解析/执行计划、明确约定BM25、词项余弦排序。目标和公式独立，未重算TF-IDF旧文章。词频、文档频率与位置、字节与Python对象开销、比较次数与延迟、数学补集与Lucene语法、N8非空字段与N9文档、概率与检索分数逐项分开。23公式对、20答案对和双语论证逐节自查，见[稿件检查](../../editorial/pending-013/source-evidence-013i-drafts.md)与[质量表](../../editorial/pending-013/quality-review-013i.json)。

## 实际检查与修订

35最终原型、55实际MDX、10图、65联合、75正式候选检查通过，七项阶段命令完成后冻结30payload，51候选与生产完全一致。初测1项向量有限极值归一失败，修为先按最大绝对分量缩放，原程序/生成器/测试/stdout及失败日志全保留。配置器错误先修ID在创建文件前拒绝；缩放公式的记号混用在冻结前澄清并保留原稿。JSON整数键按实际序列化语义比较，原生位置API仍独立测试整数键。无冻结后改稿。

最终5169算法回归（60.309秒）、60Vitest、167类型文件与2KaTeX守卫通过；内容、文案、1290篇搜索索引、1360HTML链接及5428显示公式检查通过。五条完整中英E2E通过，覆盖正文/别名搜索、同题语言切换、先修导航、测验、代码复制回调、公式/代码局部滚动及390/768/1536布局。

15张最终页面截图逐张查看（各题中文手机、英文桌面、中文390图），10张独立图实看，30种独立图响应式组合通过；所示范围无裁切，不声称全篇逐像素人工验收。剪贴板使用回调替身，未重复不变收藏/进度。原型与论文界限明确，无公共基准复现、神经训练或独立人工同行评审。

复用4323预览，五题双语及首页11路径确认200；静态Chrome验收独占4325，无新增用户标签。基线606fb5a98203da32a7cbc299933c2713d067665c；[保全报告](../../editorial/pending-013/preservation-013i-publication.json)与[最终验收](../../editorial/pending-013/publication-validation-013i.json)绑定实际字节。私有备份及CI按准确提交另核，空CI列表不等于成功。

## 剩余范围

仍缺355主题/710正文、200实质论文导读、配套深化与整版验收。本批最后五题是稠密/神经稀疏/混合检索、交叉编码重排、双编码器；见[接续清单](../../editorial/pending-013/intake-013j.md)。六固定PDF首页已做身份定位，方法尚未核读，不能用缓存冒充完成研究。
'''
 with (R/'docs/research/013-classic-retrieval-publication.md').open('x') as f:f.write(report)
 p=R/'README.md';s=p.read_text();assert s.count('640 个主题的 1,280 篇')==1;p.write_text(s.replace('640 个主题的 1,280 篇','645 个主题的 1,290 篇'))
 summary='第13批信息检索、倒排索引、布尔检索、BM25与向量空间检索新增五题十篇、23公式对、20解释习题、七新来源和20计算SVG，本批45/50。75正式候选后冻结30payload；5169算法、60Vitest、167类型文件、1290索引、1360HTML/5428公式及五双语E2E通过，15最终页面图实看。见[出版验收](research/013-classic-retrieval-publication.md)。当前645主题/1290正文，仍缺355主题/710正文、200实质导读与配套深化；接续本批神经检索/融合/重排五题。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第13批幻觉、校准、蒸馏');a=s[:i]
 for x,y in [('640','645'),('1,280','1,290'),('568Python','568Python'),('563','568'),('第13批40/50','第13批45/50')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 handoff='''# 013i经典检索五题已出版；接续本批最后五题

累计645主题/1290正文、568Python+1Prolog、1479Sources，第13批45/50。见[验收](../../docs/research/013-classic-retrieval-publication.md)。五题十篇、23公式对、20答案对、七新来源与20SVG；35原型/55实际MDX/10图/65联合/75正式候选通过，冻结30payload，51候选与生产完全一致。最终5169算法、60Vitest、167类型文件、五双语E2E通过，15最终页面图与10独立图实看。

禁止重跑013i write/configure/refine/assemble/integrate/prepare/publish覆盖冻结与证据。初始极大/极小向量范数失败已稳定缩放修复；原件、stdout和失败日志保留。先修inner-product错误在写settings前被拒绝，改为inner-products。向量缩放等式记号在冻结前澄清；无冻结后改稿。位置查询原生整数键与JSON字符串键通过显式序列化语义对齐，未修改API或跳过原生测试。

程序均demo()返回可JSON序列化对象；信息检索engineering，其余concept，公式4/4/4/6/5按settings。图绘制链classic-retrieval→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp。正式算法绑定article_module，避免与局部m冲突；含整数键的demo在输出/资产测试先做JSON往返。

下一组见[intake-013j.md](intake-013j.md)：dense-retrieval、sparse-neural-retrieval、hybrid-search、cross-encoder-reranking、bi-encoders。PDF及固定作者仓库缓存沿用013i，后五题尚未方法核读或写稿；六PDF1各前七非空行仅做身份定位，见research-inputs-013j/discovery.json。DPR首稿作者不要照抄后版；SPLADE首篇/v2需分别核pooling和正则。优先真实微型计算和共享语料比较，不把设定分数冒充神经训练。

本轮基线606fb5a98203da32a7cbc299933c2713d067665c。预览4323复用11路径200，静态Chrome4325，无新增用户标签。私有备份及CI必须提交后核准确SHA，空列表不是成功。仍缺355主题/710正文、200实质导读、配套深化和整版验收。

---

'''
 p=P/'NEXT.md';p.write_text(handoff+p.read_text())
 p=R/'docs/QA.md';p.write_text('''# 2026-09-20：013i经典检索五题

五题十篇、23公式对、20答案对、五原创程序、20SVG与七新来源。35最终原型、55实际MDX、10图、65联合及75正式候选通过后冻结30payload，51候选与生产一致。5169算法、60Vitest、167类型文件与2KaTeX守卫、1290索引、1360HTML/5428公式及五双语E2E通过。15最终页面图、10独立图实看，30图响应式组合通过。

初始向量极值范数失败与稳定缩放修复保留；先修ID拒绝、缩放公式记号修订均在冻结前处理。整数docID键按实际JSON语义绑定，原生函数仍独立测试。无冻结后改稿，无Lucene精确复现或公共基准成绩声称。单AI作者检查，非独立人工审校/整版完成。见[验收](research/013-classic-retrieval-publication.md)。私有远端及CI另按准确SHA核验。

---

'''+p.read_text())
 print('Verified645-topic documentation updated; prior histories retained.')
if __name__=='__main__':main()
