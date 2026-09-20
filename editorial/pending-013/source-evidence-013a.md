# 013a：训练预算、数据混合、去重的限定核读

2026-09-20，单AI作者。三题六篇草稿，不计出版。现有生产600/1200；本组不是模型基准复现、人工专家审校或完整版。

| 主题 | 原始来源与实际范围 | 本稿采用 | 不作的扩大解释 |
|---|---|---|---|
| compute-optimal-training | 复用012j Kaplan v1 PDF7表1与6N/token条件；Hoffmann v1 PDF6式2/3为既有读取，本轮新增实看PDF7、式4和3.4 | C≈6ND、正系数曲面、约束最优式、三种估计不完全相同 | 不混用两论文拟合系数；2NI全生命周期项为原创教学成本模型，不称论文复现或真实服务报价 |
| data-mixtures | 新DoReMi NeurIPS2023 PDF3/4实看：§2、式1、算法1及其说明；GPT3会议版新增读§2.2文本150—178 | 三模型分工、参考超额、先逐词元截断、指数更新/平滑/平均；GPT3仅作构造多来源训练集实例 | 不把均值截断与逐token截断混用；教学参考是已知伯努利oracle、重训同容量，不证明向大模型迁移 |
| data-deduplication | Lee ACL2022实看PDF3/4/5：§4—4.2、§5开头；Kandpal ICML2022实看PDF3/6、另读§6文本486—497 | 子串/文档重复、MinHash候选、编辑相似过滤、连通分量、验证/测试优先；风险缓解有具体条件 | 不把小型1-gram/Jaccard实现写成原论文5-gram/编辑过滤复现；去重不是形式化隐私保证 |

八张本轮源页图片真正用view_image查看，记录哈希于source-visual-reading-013a.json；源PDF/图片不分发。PDF下载见pdf-downloads-013a.json，仅下载不等于阅读。Kaplan原对象和Hoffmann/GPT3旧Source精确复用；补读页放新主题sourceChecks/locator，不更改旧对象note或accessed。

## GitHub借鉴与许可范围

github-sources-013a.json固定作者公开项目：DoReMi为7cde52d1848737aa967ecbdb9e643cf334de160d；去重为4e9888ac3f95dc4f6169867a04c4c19df02dafe3。本轮读DoReMi README开头的流程/用途说明及MIT开头，未把截断输出中的全部安装节算已读；去重README前38行说明ExactSubstr Rust与NearDup结果发布、后缀数组处理字节流及大数据约束，核看Apache2开头。不执行安装脚本、不复制实现或第三方图，不采用README性能数字。本篇三个程序、数据与推导均原创组织。

## 数学与程序边界

- compute_budget.py：教学正系数损失、N/D≥1、C=6ND。60000预算最优N=400/9、D=225、L=2.2；Ncap20→D500/L2.296919，Dcap100→N100/L2.3，两上限同时生效只用12000且剩48000。四倍预算N/D各二倍。全生命周期加2NI，I500→N22.212918589/D283.521810808，训练37787.0814与推理22212.9186。明确D数处理词元，上限并不由独特文本量自动推出；微小剩余7e-12为舍入。
- data_mixtures.py：目标p=.9/.5，共享一个logit，固定混合的解析q为加权p。已知oracle代替真实参考训练，总体精确期望代替minibatch。q=.7时，mean excess .116322/.087177与逐token截断后的.226183/.255413排序相反。raw权重均值约.137943/.862057；excess约.488451/.511549。后者改善第一域、恶化第二域，等权总体还略逊均匀基线，不能包装成普遍增益。
- data_dedup.py：原文5组、可选正规化4组。7教学记录、120真随机排列、seed13、20段×6行；本例11候选/11验证/零漏检仅为实测。A-B=.75、B-C=.75、A-C=.5；连通分量优先valid会删直接只相似.5的c，审计链保留。强制哈希碰撞仍核对文本；短于n的空shingle集合拒绝MinHash。全对参考的truth表示阈值判定，不是语义真重复标签。

## 已有失败与修正保全

初次20原型检查通过。增加零权重+极大分数的边界后，直接exp缩放使有效权重全下溢，出现NaN；preflight-revisions-013a/zero-weight-stability保留旧程序、旧stdout、旧测试和真实失败日志。改为仅对正支持集作稳定log权重更新，20检查重新通过。同期把候选过滤测试的低相似示例改为共享一个元素、J=1/3，避免用不相交集合暗示无碰撞MinHash也会匹配；未改去重实现。

配置最初拒绝不存在的related ID ai-systems，未写settings/草稿；原配置和原因在preflight-revisions-013a/catalogue-id，改为存在的model-evaluation后通过。目录守卫没有被削弱。

最终32实际MDX检查=20算法+12双语/结构/输出检查，六稿生产schema、MDX/KaTeX、literal正文、文案及三别名均通过。尚无图或正式候选，不能拿原型成功替代后续出版与完整页面验收。
