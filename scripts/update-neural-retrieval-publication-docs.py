"""Record verified 013j publication; preserve all earlier progress and QA history."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013j'
def main():
 assert '5 passed' in (E/'e2e.txt').read_text() and 'Ran 5244 tests' in (E/'algorithms.txt').read_text()
 assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==650
 report='''# 013j：神经检索、融合与重排五题出版验收

2026-09-20；事实截点2026-09-04。新增稠密检索、双编码器、神经稀疏检索、混合检索、交叉编码重排五题十篇，27公式对、20解释答案、五原创完整程序、20计算SVG及六固定版本新来源。累计650主题/1300正文、1485来源、573Python+1Prolog，第13批50/50。仍为预览版，不是全套完成。

## 研究与内容

[研究和逐篇核对](../../editorial/pending-013/source-evidence-013j-drafts.md)记录六原论文12方法页实看，DPR融合段和作者身份另核。三作者仓库固定README前30行/许可前10行用于任务/许可头对照，未审全部许可或复制执行上游代码。DPR首稿七作者与最终版不同，SPLADE两篇的作者、求和/最大值、正则和训练变化分别记录。

五题分别解释表示与搜索错误、多正例梯度与缓存、词表坐标与稀疏代理、分数尺度与排名融合、联合交互与候选上限。双编码、稀疏映射、联合MLP三个真实微型训练例均只检查训练回代；另两例使用设定向量/评分隔离算子。本文没有声称DPR/SPLADE/BERT模型或公共基准复现。

[逐篇质量表](../../editorial/pending-013/quality-review-013j.json)绑定两语SHA。27公式对、20答案对、术语、条件、结果与引用逐节自查；单AI作者技术检查，不是独立人工同行评审。索引比较次数与真实CPU工作、FLOPS代理与非零乘积、候选覆盖与返回排名、训练拟合与泛化均明确区分。

## 计算与保全

35原型首次通过；55实际MDX、10图、65图文联合和75正式候选检查通过。七项阶段命令完成后才apply，冻结30payload，51候选与正式文件一致。梯度检查使用独立有限差分；包括极端值归一、假负例符号、sum/max重复词元、稀疏成本反例、RRF缺失/重复规则与候选上限。

冻结前修正了不存在的先修ID、一项英文测验干扰项和正文集合花括号：后者被literal检查发现会变成MDX表达式，已改成字面量并保存12原稿与失败证据。修后重跑全部适用检查。程序和公式未因排版改变，无冻结后改稿。

## 最终网站验收

5244算法回归（46.577秒）、60Vitest、168类型文件及2KaTeX守卫通过；1300篇搜索索引、1370HTML链接和5482显示公式通过。五条完整双语E2E通过，覆盖正文/别名搜索、同题语言切换、先修导航、测验、复制回调、公式/代码局部滚动与390/768/1536布局。

| 检查 | 实际证据 |
|---|---|
| 页面身份、非空、无框架错误遮罩 | 五题中英路由及h1/正文断言通过 |
| 控制台与交互 | E2E无未处理页面错误；搜索找到当前题、语言切换保留主题、测验反馈与复制回调断言通过 |
| 截图与响应式 | 每题中文手机、英文桌面、中文390图，共15张最终图逐张实看；独立图10张实看、30组合几何通过 |
| 预览 | 4323原进程目录和11条HTTP200核实；静态验收独占4325，无新增用户标签 |

Browser plugin not available，使用已安装Chrome与仓库Playwright。截图所见范围无裁切；未做全篇逐像素人工审查、其他浏览器或真实系统剪贴板测试。复制采用回调替身，不变的收藏/进度本轮未重跑。界面沿用确认的浅色、蓝色强调、目录与阅读布局，没有重新设计。

原文件、纠错、数据对象和恢复payload相对于f292df12ef6125172b528f8f16526bb356741226保全，见[保全报告](../../editorial/pending-013/preservation-013j-publication.json)与[最终验收](../../editorial/pending-013/publication-validation-013j.json)。远端PRIVATE与准确提交SHA另核；没有CI运行不代表CI成功。

## 接续

仍缺350主题/700正文、200实质论文导读、配套深化和整版验收。下一组后期交互、ANN、HNSW和乘积量化见[014a接续](../../editorial/pending-014/intake-014a.md)。资料下载不等于方法核读；保留PQ旧站404及HAL成功结果。
'''
 with (R/'docs/research/013-neural-retrieval-publication.md').open('x') as f:f.write(report)
 p=R/'README.md';s=p.read_text();assert s.count('645 个主题的 1,290 篇')==1;p.write_text(s.replace('645 个主题的 1,290 篇','650 个主题的 1,300 篇'))
 summary='第13批神经检索、双编码器、神经稀疏、混合检索与交叉重排新增五题十篇、27公式对、20解释习题、六新来源和20SVG，本批50/50。75正式候选后冻结30payload；5244算法、60Vitest、168类型文件、1300索引、1370HTML/5482公式及五双语E2E通过，15最终页面图实看。见[出版验收](research/013-neural-retrieval-publication.md)。当前650主题/1300正文，仍缺350主题/700正文、200实质导读与配套深化；开始第14批检索索引四题。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第13批信息检索、倒排索引');a=s[:i]
 for x,y in [('645','650'),('1,290','1,300'),('568','573'),('第13批45/50','第13批50/50')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 handoff='''# 第13批50题已出版；转入第14批

013j新增五题十篇、27公式对、20答案对、六新来源、五原创程序与20SVG。累计650主题/1300正文、1485Sources、573Python+1Prolog。35原型/55实际MDX/10图/65联合/75正式候选通过；冻结30payload，51候选等于正式文件。最终5244算法、60Vitest、168类型文件、五双语E2E通过，15最终页面图及10独立图实看，30响应式组合通过。见[验收](../../docs/research/013-neural-retrieval-publication.md)。

禁止重跑013j configure/assemble/integrate/prepare/publish覆盖冻结和证据。冻结前保留修正先修loss-functions、测验一项英文干扰项及正文集合字面量（原花括号会被MDX执行）。35原型首次通过，无程序错误掩盖、无冻结后改稿。六原论文12方法页实看；DPR首稿七作者，SPLADE v2含Carlos Lassance。三项目README30/许可10仅限定阅读。

程序demo返回JSON；dense/hybrid为设定算子实验，bi/sparse/cross为真实小训练集回代，不称公共基准复现。kind按settings（两engineering、三concept），公式5/6/6/5/5。正式测试绑定article_module；图复用neural-retrieval→finetuning等既有链。最终输出JSON规范化，所有旧正文与纠错相对f292df12ef6125172b528f8f16526bb356741226保全。

下一步转[第14批NEXT](../pending-014/NEXT.md)与[014a四题](../pending-014/intake-014a.md)。五PDF和三固定作者仓库已缓存，尚未方法核读；PQ旧站404已保存，HAL存档成功但首页版本待核。继续late-interaction、ann-search、hnsw、product-quantization，随后向量数据库/RAG。还缺350主题、200实质导读、配套深化和整版验收。

4323健康预览复用，静态E2E独占4325，不新开标签。私有备份与CI需提交后核准确SHA，空CI不是成功。

---

'''
 p=P/'NEXT.md';p.write_text(handoff+p.read_text())
 p=R/'docs/QA.md';p.write_text('''# 2026-09-20：013j神经检索五题

五题十篇、27公式对、20解释答案、六新来源、五原创程序与20计算SVG。35原型/55实际MDX/10图/65联合/75正式候选通过后冻结；5244算法、60Vitest、168类型文件/2KaTeX守卫、1300索引、1370HTML/5482公式、五双语E2E通过。15最终页面图及10独立图实看，30图响应式组合通过。

初始先修ID、测验英译和正文集合MDX表达式均在冻结前保全修正，适用检查重跑；无冻结后变更。三真实微型训练只报告训练回代，两设定算子例不冒称神经模型输出。单AI作者自查，非人工独立审校或整版完成。见[验收](research/013-neural-retrieval-publication.md)，远端备份与CI另核准确SHA。

---

'''+p.read_text())
 print('650-topic progress and batch13 completion recorded; earlier histories retained.')
if __name__=='__main__':main()
