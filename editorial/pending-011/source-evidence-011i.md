# 011i：wav2vec 2.0与HuBERT限定研究及原创原型

2026-09-13，生产基线bab64222be49d65646f563fcfdd2dce6afab88f0。两题已有研究及两个原创程序，32项数学/梯度/边界检查通过；尚无本组MDX、图、候选或冻结，不计出版。正式533主题/1066正文，第11批33/50。

## 一手资料与实际范围

缓存/private/tmp/aiwiki-speech-ssl-011i。三PDF与layout文本清单source-downloads-011i.json；一个官方模块网页page-downloads-011i.json；官方仓库github-sources-011i.json及七个固定文件github-files-011i.json。检索、下载不等于全文核读；部分组合输出截断后仅补读必要段落，没有宣称整篇/整个仓库读完。

| 来源 | 实际读取 | 使用边界 |
|---|---|---|
| [wav2vec 2.0 NeurIPS2020论文](https://papers.nips.cc/paper_files/paper/2020/file/92d1e1eb1cd6f9fba3227870bb6d7f07-Paper.pdf) | 第2节架构、量化；第3节mask/对比/多样性/CTC；第4.1与4.2的数据和卷积/训练配置片段、LS-960归一化例外。实际视觉查看第3、4页式1—4及脚注2。作者行实际为Alexei Baevski、Henry Zhou、Abdelrahman Mohamed、Michael Auli | 不采用未逐项核验的榜单数字；不能把另一处文献的Yuhao Zhou直接替换所读PDF中的Henry。式1τ位置与脚注的entropy/perplexity区别见下文 |
| [HuBERT arXiv2106.07447v1](https://arxiv.org/pdf/2106.07447v1) | 方法A—E的簇标签、遮盖/未遮盖目标、ensemble、迭代和cosine头；实现中7层CNN/CTC；实验unit discovery的MFCC39维、100簇到隐层500簇片段。实际视觉查看第2、3页图1/式1—3和架构表 | 目标一致性优势是作者论证/实验范围，不是任意错误标签都无害。未复现实验表或把近似参数数目混成精确统一数 |
| [Robust wav2vec 2.0](https://arxiv.org/pdf/2104.01027v1) | 题名/作者、摘要/引言开头、第5节结论；未核查完整各数据表 | 仅作为pretrain/finetune/test域不同的研究脉络，不采用66%—73%数字。PDF侧栏写v1、2Apr2021而正文标题日期October12,2021，保留日期冲突，不用内部日期推断首发/修订史 |
| [PyTorch2.6 functional源码页](https://pytorch.org/docs/2.6/_modules/torch/nn/functional.html) | 提取文本1977—2040的完整gumbel_softmax函数、参数和hard说明 | 核对(logits+noise)/tau之后softmax以及hard前向/soft反向；未运行PyTorch或把“non-negative”当成τ=0可直接相除 |

原始论文图只在临时目录用于阅读，不作为网站插图。正文后续采用原创数学组织与计算图，未转载论文正文。

## 固定GitHub范围与许可

facebookresearch/fairseq，截止2026-09-04固定提交3d262bb25690e4eb2e7d3c1309b1e9c406ca4b99，提交时间2025-09-30T11:16:06Z；API当时返回archived=true。root README开头用途及部分论文/发行链接作定位；MIT LICENSE完整21行实际阅读。只参考数学/接口，不复制执行上游代码，不下载权重或训练数据。

七文件均成功缓存，具体核读范围：

- examples/wav2vec/README.md：前20行，区分2.0、跨语、自训练、Robust和模型预训练/微调表的开头；后续表未逐行审核。
- examples/hubert/README.md：模型表、Data preparation的伪标签文件/label_rate、预训练及CTC微调说明、greedy/语言模型解码分工与normalize一致性。未照抄运行命令。
- fairseq/modules/gumbel_vector_quantizer.py：91—95温度日程、147—205的权重投影、无噪声argmax诊断、平均softmax/perplexity、训练Gumbel/评估hard选择及group拼接；其它codebook抽样帮助函数未逐段读。
- fairseq/models/wav2vec/wav2vec2.py：499—525负例索引抽样片段、557—577余弦/温度与equal-vector过滤、814—837正例targets及extra diversity/feature penalty。不是完整forward路径或所有采样配置审查。
- fairseq/criterions/wav2vec_criterion.py：58—75，infonce分支F.cross_entropy与sum/none；未声称核完所有额外损失权重。
- fairseq/models/hubert/hubert.py：267—268 feat2tar_ratio，384—403的positive/negative cosine与相等过滤，409—419标签对齐/截断，477—532分类嵌入和masked/nomask路径，部分配置赋值。未核全任务/data loader。
- fairseq/criterions/hubert_criterion.py：1—135，默认masked1/nomask0、cross_entropy、sum、sample_size、额外损失及正确率处理；后续分布式指标部分未逐段审核。

## 不能照抄的公式与实现区别

1. wav2vec2 PDF式1将τ排在exp括号外，字面看会抵消；固定PyTorch源码明确先把logits+Gumbel除τ再softmax，原型按此正温度定义。
2. 论文式4是负熵，脚注与fixed fairseq采用归一化perplexity项。它们都鼓励均匀使用，但数值/梯度不同，不能将脚注equivalent说成逐点相等。原型额外展示两者并检查perplexity梯度。
3. code_perplexity用无噪声logits的argmax诊断，不等于实际带噪训练选择；平均概率的熵也不等于逐帧熵平均。本例按数学0log0定义，未加官方1e−7。
4. hard Gumbel的logit反向量是直通替代，不是硬前向的普通导数。测试分别验证soft模式有限差分及hard模式差异，避免假称硬映射可微。
5. HuBERT早期PDF式1/2没有负号，但称其为cross-entropy loss。原型使用最小化−log p，对应官方criterion；没有照抄缺失负号。
6. HuBERT类别嵌入与离线聚类中心不是同一对象。本二维例子仅取相同初值数值；完整C类softmax与fixed NCE形式在互异类别向量下对应，完全相等的跨类向量过滤边界不宣称一致。
7. 原型分区各自均值与官方sum/sample_size不可无条件等同。整数label-rate比是官方实数比的一小部分；不会自动完成词级或音素真值对齐。

## 实现和实际检查

preflight-011i/wav2vec2.py共164行，hubert.py共144行，两个完整JSON输出可复算。前者从供给logits/码本/context做Gumbel量化、直通VJP、对比/多样性梯度、mask并集及卷积几何；后者做离线Lloyd、可见邻域均值、cosine分类/梯度、投影更新、重聚类、标签率和条件熵。二者都不是完整神经预训练或真实ASR。

32项检查包含多组中心有限差分、手算、标签置换、不可见输入保护、空簇/空损失分区、相同负例过滤和非法形状/类型。首轮唯一错误是wav2vec2字符串温度抛TypeError而非约定ValueError；旧程序与输出保全revisions/temperature-type，改数值类型检查后32项通过，数值输出未变。不是改测试预期掩盖数学错误。

数学、复杂度、约定和简化见[DERIVATIONS](preflight-011i/DERIVATIONS.md)。context loss示例2.0768746823→.4643558174；HuBERT小投影1.9356025277→.7516308898且重聚类标签未改变；这些只支持对应有限计算。

下一步写两题四篇完整中英正文与元数据，解释全方法后明确局部实现边界；至少四类解释练习，避免英文句末引用贴连。随后计算图、候选验证/冻结和完整出版。当前没有011i正文/图，不增加533/1066的正式计数；200实质论文导读仍待另行编写，参考卡不计。
