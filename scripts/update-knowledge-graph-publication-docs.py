"""Record final 014e acceptance after the six E2E flows and18 page captures."""
from pathlib import Path
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'
E = P/'publication-evidence-014e'


def main():
    assert '6 passed' in (E/'e2e.txt').read_text()
    assert 'Ran 5675 tests' in (E/'algorithms.txt').read_text()
    assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics'] == 678
    target = R/'docs/research/014-knowledge-graphs-publication.md'; assert not target.exists()
    text = '''# 014e：知识图谱六题出版验收

2026-09-23，事实截点2026-09-04。新增知识图谱、RDF/SPARQL、实体链接、知识图谱补全、TransE、知识图谱嵌入六题十二篇；37公式对、24解释问答对、六原创程序、24SVG、八新来源。累计678题/1356正文、1520Sources、601Python+1Prolog，第14批28/50。

## 内容与来源

每题回答不同问题：身份/证据、查询绑定、候选消歧、补全协议、平移训练、关系算子表达能力。原始来源实际核读范围见[研究](../../editorial/pending-014/source-evidence-014e.md)，逐题论证/双语/答案见[正文核查](../../editorial/pending-014/source-evidence-014e-drafts.md)。六论文及固定RDF/SPARQL标准提供八新Source；Semantics仅缓存，未据此加主张。四GitHub固定版本只读选定README与许可开头；ComplEx上游非商业限制已识别，没有复制代码或数据。

程序真实执行来源配对、BGP连接、别名TF-IDF、两跳评分和过滤评估、TransE间隔训练、DistMult/ComplEx逻辑训练。均为原创合成教学实现；没有把协议子集说成完整SPARQL、阈值拒绝说成NIL判定、训练成绩说成泛化、手工特征说成原论文模型。三模型全参数梯度、原生复数展开、自环累加、独立笛卡尔连接和边界输入已检查。单AI作者自查，非独立人工同行评审，见[逐题质量](../../editorial/pending-014/quality-review-014e.json)。

## 发现、修正和保全

初始TransE别名大小写重复，在冻结前修正；五篇英文数字空格修订保留原稿。目检发现TransE几何箭头可能被理解为连续路径，改为从共享头分别指向两尾，并加方向测试，原SVG/renderer/截图均保留。初次正式候选的91项测试通过，但完整内容校验发现六题各只有一条登记学习目标；补成两条具体能力目标，保留旧契约/元数据及失败日志，重新跑65实际MDX检查和全新隔离目录七项验证后才冻结36payload。旧报告只证明各自历史版本，不刷新旧SHA冒充通过。

41原型、65实际MDX、14图数值/几何、79联合、91正式候选检查有重叠，不能相加作独立算法计数。修正后60候选文件与生产完全一致。相对基线8ddc43efe25a31a31bc8a8284061de8c204ff6fb，旧生产正文/来源/冻结及恢复payload保全；已有12草稿仅可逆插图，契约/元数据只追加经核学习目标，见[保全](../../editorial/pending-014/preservation-014e-publication.json)。

## 最终验证与页面

全量5675算法、60Vitest、173类型文件及2KaTeX守卫通过。check/build串行；最终构建1426HTML，1356正文进入搜索索引，内部链接及5802显示公式检查通过。

六条完整双语E2E通过：页面身份/非空、公式、别名和正文词检索、同题语言切换、先修跳转、测验、复制回调、390/768/1536布局、公式/代码局部滚动；没有相关控制台错误或框架遮罩。每题中文手机首页、英文桌面首页、中文手机图，18张最终截图实际查看。另有12张当前独立图实看与36响应式组合，详见[图文记录](../../editorial/pending-014/source-evidence-014e-integrated.md)。修订后五张最终独立图重新目检，其余七张与已看字节相同。

Browser plugin not available，使用已有Chrome和仓库Playwright。复用4323（核监听目录、13路由HTTP200），最终静态测试独占4325，不增加用户标签。浅底蓝色强调与现有技术阅读布局保持一致；未声明全长逐像素审查。其他浏览器、未变收藏/进度流程未重跑；复制回调用替身，不冒称实读系统剪贴板。主要命令：npm run check/test/lint:prose/build；validate-content.ts --report；check-links.py；test:e2e -- tests/e2e/knowledge-graphs.spec.ts。

最终文件和检查日志绑定见[验收](../../editorial/pending-014/publication-validation-014e.json)。私有远端与准确提交CI另核，空CI记录不等于成功。

## 后续

仍缺322题/644正文、200实质论文导读、配套深化和整版验收。下一组为检索指标、搜索相关性标注两题，见[intake-014f](../../editorial/pending-014/intake-014f.md)，目前仅规划，未核读新资料或写正文。任一已知Codex账户窗口剩余≤20%保存并暂停goal；最近周余85%，五小时未返回。
'''
    with target.open('x') as f: f.write(text)
    p = R/'README.md'; s = p.read_text(); assert s.count('672 个主题的 1,344 篇') == 1
    p.write_text(s.replace('672 个主题的 1,344 篇', '678 个主题的 1,356 篇'))
    summary = '第14批知识图谱、RDF/SPARQL、实体链接、图谱补全、TransE与知识图谱嵌入新增六题十二篇、37公式对、24问答对、8新来源与24SVG，本批28/50。91正式候选通过后冻结36payload；5675算法、60Vitest、173类型文件、1356索引、1426HTML/5802公式与六双语E2E通过，18最终页面图实看。见[出版验收](research/014-knowledge-graphs-publication.md)。当前678题/1356正文，仍缺322题/644正文、200实质导读及配套深化；接续检索指标与相关性标注两题。'
    p = R/'docs/PROGRESS.md'; s = p.read_text(); split = s.index('第14批双塔、序列推荐')
    first = s[:split]
    for a, b in [('672', '678'), ('1,344', '1,356'), ('595', '601'), ('第14批22/50', '第14批28/50')]: first = first.replace(a, b)
    p.write_text(first+summary+'\n\n'+s[split:])
    p = R/'docs/QA.md'; p.write_text('# 2026-09-23：014e知识图谱六题\n\n'+summary+'\n\n单AI作者检查，非独立人工审校；别名、英文空格、图形方向和学习目标修订保留原件/失败证据。\n\n---\n\n'+p.read_text())
    handoff = '''# 014e六题验收完成；接续检索指标与标注

累计678题/1356正文、1520Sources、601Python+1Prolog，第14批28/50。本组六题十二篇、37公式对、24问答对、8新来源、24SVG。91正式候选后冻结36payload，60候选文件等于生产；5675算法、60Vitest、173类型文件、六双语E2E通过，18最终页面截图实看。旧正文/来源/冻结和恢复payload保全，12已有草稿只可逆插图，契约/元数据只追加具体目标。见[出版验收](../../docs/research/014-knowledge-graphs-publication.md)。

禁止重跑014e configure/materialize/assemble/prepare/integrate/publish覆盖已冻结版本。别名重复、数字空格、TransE箭头方向，以及初次stage缺学习目标的原件与失败日志均保全。当前候选证据是checkpoint-014e-integrated-objectives.json和stage-validation-014e.json；早期preflight/drafts/figures/integrated的设置/元数据哈希只证明历史输入。最终六目标均有两条可检验能力。没有冻结后正文修改；所有研究仅实际页/节，Semantics只缓存、上游代码未执行/复制。

基线8ddc43efe25a31a31bc8a8284061de8c204ff6fb。已用原4323预览核13条路由，最终静态4325；私有远端与准确提交CI另查。下一组[intake-014f.md](intake-014f.md)：retrieval-metrics、search-relevance-judgments，只做问题规划，未核新资料或写作。仍缺322题/644正文、200实质导读及配套深化/整版验收。

用户额度停止线有效：任一已知账户窗口余量≤20%保存并暂停goal。最近周余85%，五小时未返回。默认单代理，继续完整目标，不把阶段验收当成整版完成。

---

'''
    p = P/'NEXT.md'; p.write_text(handoff+p.read_text())
    print('678-topic publication documentation recorded; previous histories retained.')


if __name__ == '__main__': main()
