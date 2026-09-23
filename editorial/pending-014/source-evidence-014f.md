# 014f：检索指标与相关性标注的实际核读

2026-09-23，单AI作者研究/自查，不是人工或独立同行审校。基线a1bc2abf95aeee229d699ca408064ccfe0ddb41b；出版数仍678题/1356正文。缓存取得不等于读过；原资料只在临时缓存，不复制进仓库。取回记录与哈希见本目录pdf-downloads/page-downloads/github-sources/github-measure-files-014f.json，输入在research-inputs-014f。

## 已读范围与支持的论点

| 来源 | 实际读取/查看 | 采用与边界 |
|---|---|---|
| IIR 08eval.pdf，2009年4月在线稿 | 物理PDF1前18行；2、3、9、10、13整页提取文本；实看13页公式 | 信息需求不等于查询词；调参/测试分离；AP分母包含未返回已知正例；MAP查询平均；式8.9指数增益与log2(1+rank)。没有全文审阅、复用习题或教材历史数字。 |
| Järvelin/Kekäläinen RN2002·2 | PDF1前30行身份；6、7、8、9、10整页文本；实看6页式2 | 线性等级增益，首位单列、后续除log2(rank)；理想由相关文档基数构造，逐位归一化。题名为Cumulated gain-based indicators of IR performance，不能冒充读过ACM期刊题名版本。未采用转引的经验阈值/数值结论。 |
| Overview of TREC 2024 | PDF1前18行，4、5整页文本 | §2.1.3主观性、二元/分级、池化、未标注假设；§2.2指标和等查询权重。2024是题名/会议年，出版年未独立确认，Source不填year。转引的经验比例与系统排序稳定性不冒称直接核查。 |
| NIST历史reljudge_eng短页 | 全文与创建日期2000-08-01 | 历史二元工作准则、pooling、判断与语料匹配；不能推广成所有TREC赛道。创建日期不填成论文出版年。 |
| trec_eval m_recip_rank.c | 固定SHA完整短文件 | 首个达到相关阈值的位置倒数；不据此保证本原创程序与整个工具兼容。源码只读、未复制/执行。 |

一次大输出请求被工具截断，没有计入核读；随后分别重读RN的6/8、7/9/10和IIR的2/3。PDF图片在/private/tmp/aiwiki-retrieval-evaluation-014f/{dcg-page6,iir-page13}.png，实际通过view_image查看。RN的web打开被Anubis拒绝，但CLI缓存是可解析的26页PDF，故不是“论文不可用”；转换时ICC配置警告未阻止两张可见页面。

## GitHub参考与许可边界

- usnistgov/trec_eval固定ba38899cbd4de0fb699b47f39b64ef1c107e4a5c：README前150行（包括查询缺失/相关信息说明），完整LICENSE.md，另完整m_recip_rank.c。根许可与后者文件头的非商业文字不同，未自行断言已解除限制；仅链接和核指标定义，不复制上游实现。
- terrierteam/ir_measures固定64b5afd5cd14f7d8323f9b24a1bfd12afdd1e776：README前150行Python/API输入、逐查询/汇总、CLI覆盖诊断；LICENSE.txt前35行Apache2.0开头。借鉴显式查询输入和报告覆盖的教学方式，未运行、复制或承诺完整许可审计。
- 当前ir-measur.es Measures页面用于发现RR及gain/discount参数线索；网页输出包含AP等节及检索片段，未读完整文档。它是动态latest，未当作事实截点内的新版本证据，也未进入正文来源对象。
- NIST Voorhees2000页只读摘要及元数据；没有取得/核读论文正文，未以它支持系统排名稳定性的泛化结论，不登记本组Source。

## 两份原创实验及实际结果

Python3.12.4标准库，19项原型测试通过，stdout与tests-initial.txt保存在preflight-014f。输入是原创合成文档，不是TREC或上游样例。测试使用手算、全部24种排序的独立AP/IDCG参照、缺失/重复/空输入、严格未知策略、聚合查询保留、池化单调性、回调访问范围与仲裁原始标签保留。

- metrics：A的P@2/Recall@2均0.5，AP5/6，RR1，指数nDCG@2=0.9173194127。反向b/a指数0.7098097414、线性0.7967075810（均log2(rank+1)）；不是RN原始折扣。B召回/AP均0.2；两查询MAP31/60、宏召回0.35、微召回2/7、MRR1。无正例时AP/Recall/nDCG显式None，RR0，MAP排除且报告符合条件的数量。完整声明查询集缺run按空处理。
- judgments：浅池a/b，深池增加c，增加新系统后再选e/f；原排序不变，未知计零P@2=0、压缩排序=1、补齐标签=0.5。原始top2覆盖从0到1。三配对判断的两种一致率均2/3，c的1/0分歧按明示准则解为1并保留理由。完整oracle只为思想实验服务，pool不能偷看标签；未实现kappa、实标平台或人类实验。

## 草稿与修订

settings-014f.json有两题各两条具体目标，5个来源候选。drafts-014f中四篇完整正文、11对公式、8对解释问答、两语同一程序。metadata.review仍written，未冻结/出版；自动扫描不能代替逐段审查。

初次configure因不存在的data-annotation目录ID在写入前失败；原脚本与原因保存在contract-revisions-014f/initial，改为data-labeling。首次实际MDX27项中1项失败：precision-recall只有目录，未出版正文。已保留旧配置/元数据/两语稿于draft-revisions-014f/navigation，正文链接与先修改接model-evaluation。第二次27项通过，源码、公式、答案不变。初始schema/prose通过只绑定初稿；最终当前文件另做新检查，不刷新旧报告哈希。

后续需原创图的实际浏览器核对、图文整合后的当前MDX、正式候选/保全/冻结、整站构建与双语页面验证。未完成这些步骤前不增加出版计数。
