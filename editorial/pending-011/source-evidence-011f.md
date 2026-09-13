# 011f：中文NLP、语言生成评测与计算语用学研究

2026-09-13。当前正式520主题/1,040正文；下列只属于新研究与原型。单AI作者，不是人工同行评审。事实截点仍2026-09-04，缓存及访问日期为本次实际日期。七篇PDF与三个公开GitHub项目使用仓库内显式缓存工具获取；缓存不等于全文阅读，不执行上游代码、不下载数据或权重。

## 独立任务与来源映射

| 主题 | 阅读位置与支持范围 | 借鉴点 / 明确缺口 |
|---|---|---|
| chinese-nlp | Thomas Emerson，2005，SIGHAN《The Second International Chinese Word Segmentation Bakeoff》，[原论文](https://aclanthology.org/I05-3017.pdf)：开篇词边界、§2.1字符编码与各语料标注规范、评测P/R/F及OOV定义；布局文本27—39、75—107、348—353 | 中文词边界依赖规范，转码与标注都影响评测；没有引用各系统成绩、语料规模或未经独立核查的区间 |
| chinese-nlp | Zijun Sun等八位作者，ACL2021，2065—2075，[ChineseBERT](https://aclanthology.org/2021.acl-long.161.pdf)：摘要、开篇乐/还多音义，物理第4页/2068实际视觉查看，glyph/pinyin/fusion与§4.2字/整词遮盖 | 字形、拼音、上下文信息互补；词元输入单位与遮盖组不是一回事。不声称复现预训练或SOTA数字 |
| language-evaluation | Matt Post，WMT2018，[A Call for Clarity in Reporting BLEU Scores](https://aclanthology.org/W18-6319.pdf)：摘要、§2.1/2.2参数/参考预处理、§2.5及§3.3报告工具；布局63—96、249—285 | 借鉴配置签名与原始输出评测。网页DOI为W18-6319，缓存PDF页脚却印W18-64019；只引用实际URL，保留版本差异，不采用可疑页脚DOI |
| language-evaluation | Maja Popović，WMT2015，[chrF](https://aclanthology.org/W15-3049.pdf)：物理第1页/392，§2方程1及相邻定义实际视觉核读 | 对各阶字符P/R先算术平均，再计算Fβ；β在公式中平方。自定有效阶、空输入、Unicode与0—1标尺，不冒称与全部chrF/SacreBLEU版本一致；不引用相关性榜单 |
| language-evaluation | Philipp Koehn，2004，[Statistical Significance Tests for Machine Translation Evaluation](https://aclanthology.org/W04-3250.pdf)：§2.2充分性/流畅性；§5抽样假设，§6相同抽样索引比较两系统，布局350—362 | 借鉴配对重采样；原创例子枚举有限经验分布，正差比例不称p值/真实胜率，不照抄把有限样本正差率直接当真实性保证的解释。公式OCR损坏，未使用其BLEU/t分布公式 |
| computational-pragmatics | Michael C. Frank、Noah D. Goodman，2012，[作者稿](https://web.stanford.edu/~ngoodman/papers/FrankGoodman-Science2012.pdf)：摘要、物理2—3页式1/2与实验任务说明；第3页实际视觉核对 | 听者Bayes推断、说者按适用对象数量的倒数选择词；明确使用多页作者稿，不误称这是正式Science单页排版，不采用人的拟合相关值 |
| computational-pragmatics | Noah D. Goodman、Michael C. Frank，2016，[正式作者存档](https://langcog.stanford.edu/papers_new/goodman-2016-tics.pdf)：物理2—3页/819—820式1—4；第3页实际视觉核对，Box1效用及末尾Outstanding Questions局部文本 | 字面听者→理性说者→语用听者。代价在Box1以有符号效用项加上，例子采用减去非负成本的明确约定。递归层数、备选话语及假设不是普遍心理定律；不涵盖全部隐喻/讽刺扩展 |

缓存目录：`/private/tmp/aiwiki-chinese-evaluation-pragmatics-011f`；清单与SHA为`source-downloads-011f.json`和`source-downloads-011f-significance.json`。四张实际查看的PDF方法/公式截图与原PDF在同一临时缓存；仓库保留URL、读取位置及指纹，原版权文件不再分发。首次大块文本输出被截断，随后分别补读chrF、ChineseBERT方法、RSA及重采样位置；未把被截断的全文输出当全文核读。

## 官方项目的具体参考范围

- [ShannonAI/ChineseBert](https://github.com/ShannonAI/ChineseBert/tree/67f45cda50e75053ca3143bb8fadc3748cdfd13e)：2022-06-20固定提交；README1—26行的任务/结构及完整21行MIT（ShannonAI2021）已读。仅参考如何区分字符、字形、拼音；未运行其安装、下载或训练。
- [mjpost/sacrebleu](https://github.com/mjpost/sacrebleu/tree/c596d9d2072a8f84200574a7a5c56c618e8d37e8)：2026-08-20固定提交；README1—26、187—207、215—247、407—453行已读。包括chrF选项、签名、配对抽样与论文定位；Apache2.0文件存在，仅核标题/部分文本，不声称完整许可复用审查。没有复制源码或调用上游实现。
- [michael-franke/probLang](https://github.com/michael-franke/probLang/tree/bb088ff26511caef5e2ab4846a6e6608576094c6)：2017-03-15固定旧提交，完整7行README仅列Gregory Scontras和Michael Henry Tessler及课程链接；根目录本次未发现许可文件。只作为早期课程组织线索，不能用旧README证明当前课程作者、内容或软件状态；方法证据来自上面两篇论文。未执行Jekyll命令。

`github-sources-011f.json`记录固定版本及原始文本指纹。公开README不是整个项目审计，软件许可也不自动覆盖数据、权重、课程图片。链接参考不等于抄写、安装或授权外部动作。

## 避免继承上游错误

1. ChineseBERT物理第4页实际显示24×24×3后写成2352维，乘积应1728；相邻示意图还有不同尺寸线索。此处不擅自裁定实现尺寸、不复制该参数，只讲特征来源与融合；若以后实现该模型，需再读准确代码版本。
2. SacreBLEU所读README第446行把Type-I错误描述成“真零假设未被拒绝”。本项目不采用此句；第一类错误指拒绝真零假设。教学程序没有用正差比例做零假设p值。
3. chrF方程使用β²，邻文的“β times”不应机械解释成分母只放β。采用实际方程并独立手算。
4. RSA代价的符号约定必须说明。本例cost≥0且效用减cost，不能直接抄Box1的加号再输入正成本。

## 原型边界

`preflight-011f/chinese.py`只接受给定中文划分，比较词跨度/内边界指标，再枚举独立字符选择后的整词闭包；不是分词器、pinyin模型、字形网络或ChineseBERT训练算法，也未实现80/10/10替换。两套虚构划分展示标注粒度，不能称SIGHAN具体官方gold。

`language_evaluation.py`实现单参考、明确空值/有效阶的字符重合分数，比较句平均与先汇总计数，再用同一索引枚举两系统的经验重采样。没有学习评测器、人工标注或外部API；分数高不保证含义正确。差值比例/区间只描述有限经验分布。

`pragmatics.py`输入显式二值语义、严格正先验、话语代价与理性系数，输出三层有限RSA。0系数取真实备选上的极限；不可能语句返回零分布及显式状态。限制先验下界/参数范围以免数值下溢假装逻辑不可能。不是自动读心、自然语言解析或真人实验。
