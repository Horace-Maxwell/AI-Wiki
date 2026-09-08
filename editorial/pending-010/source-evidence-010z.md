# 010z：分词、词形与 n-gram 的限定来源证据

访问及本记录日期：2026-09-08；事实截点仍为 2026-09-04。原来的 `nlp-discovery-010z.json` 保留当时只定位入口的范围；本记录追加实际取得和核读的资料，不追溯改写发现阶段。下载状态、字节数和 SHA 分别在 `source-downloads-010z.json`、`pinned-source-downloads-010z.json`、`api-source-downloads-010z.json`。下载成功不等于通读。

## 固定版本与实际使用

| 来源 | 本轮核读位置 | 支持与缺口 |
|---|---|---|
| [NLTK Book ch03](https://github.com/nltk/nltk_book/blob/02d0f6225ca2b56b8e43dcc5728cfed1359a3efa/book/ch03.rst) | 固定 RST 1637—1660、1706—1768；先前 live HTML 的词干、词形、正则分词小节摘读仅作导航补充 | 词干/词形区别与分词政策；未通读整章。旧版本默认词性例子不能证明 WordNet 普遍不会处理该词；不采用速度、准确率或旧语料数字 |
| [CPython v3.12.4 re 文档](https://github.com/python/cpython/blob/v3.12.4/Doc/library/re.rst) | 固定 RST 624—642 | str 的 `\w` 是 Unicode 字母数字与下划线，ASCII/bytes 模式另论；不将正则词字符当语言学词或字素 |
| [Porter 规则说明](https://snowballstem.org/algorithms/porter/stemmer.html)及[固定网站模板](https://github.com/snowballstem/snowball-website/blob/a5c23fcf6cb8c34f450d5080d888e65bc4681c1b/algorithms/porter/stemmer.tt) | 从 THE ALGORITHM 到 Now, turning 的定义与全部 1980 步骤；本地无脚本 HTML 文本提取 1—174、174—225、344—360，另少量代码注释 | 核对 C/V、m、最长匹配、1a—5b；网站固定版本规则块与 live 页经空白规整比较一致。未执行上游代码，不采用“首次正确实现”等归属宣传 |
| [NLTK WordNet wrapper](https://github.com/nltk/nltk/blob/4e17ea390c526ec9cb9e5ef5eb3733ac118dbb8d/nltk/stem/wordnet.py) | 整个 wrapper，约 1—105 行 | `_morphy` 所有候选、`morphy` 首个、`lemmatize` 默认名词并选最短或回传输入；未读取完整 WordNet 算法或词库，未运行 NLTK |
| [NLTK Porter](https://github.com/nltk/nltk/blob/4e17ea390c526ec9cb9e5ef5eb3733ac118dbb8d/nltk/stem/porter.py) | 86—126、651—673 | 默认 NLTK_EXTENSIONS、例外表及非 ORIGINAL 模式的短词保护；不把本项目 1980 规则与该默认变体等同。未通读其余实现 |
| [SLP3 chapter 3](https://web.stanford.edu/~jurafsky/slp3/3.pdf) | PDF 版本头 August 19, 2026；本地 `pdftotext -layout` 122—220、420—483 | Markov 近似、计数 MLE、BOS/EOS 与困惑度定义。共 26 页文件未通读，也未进行 PDF 视觉审校；此处行号是本地文本提取位置。没有采用高级平滑、基准或历史归属细节 |
| [NLTK LM models](https://github.com/nltk/nltk/blob/4e17ea390c526ec9cb9e5ef5eb3733ac118dbb8d/nltk/lm/models.py) 与 [API](https://github.com/nltk/nltk/blob/4e17ea390c526ec9cb9e5ef5eb3733ac118dbb8d/nltk/lm/api.py) | models 14—55；API 144—195 | MLE、Lidstone 的加性公式；logscore 使用底 2、entropy 为所传事件平均、PP 为 2 的 entropy 次方。本项目使用自然对数，事件范围显式含一次 EOS；未检查或执行上游完整管线 |

Book 固定提交日期为 2026-06-03；NLTK 3.9.2 标签对应代码提交 `4e17ea390c526ec9cb9e5ef5eb3733ac118dbb8d`，提交时间 2025-10-01T06:19:02Z。Snowball 网站固定提交时间 2026-08-20T22:42:04Z，数据提交 `a0ec0d0a2839ec885878868de20fcb63209d92b0` 为 2026-06-09T01:24:45Z，均早于截点。Snowball 算法仓库提交 `5f0b93ea7353433231dd645a08a865156d27ae49`（2026-09-04）只核对元数据，没有据此声称读取实现。

## 官方数据计算与原创范围

[Porter vocabulary](https://github.com/snowballstem/snowball-data/blob/a0ec0d0a2839ec885878868de20fcb63209d92b0/porter/voc.txt) 和 [output](https://github.com/snowballstem/snowball-data/blob/a0ec0d0a2839ec885878868de20fcb63209d92b0/porter/output.txt) 作为逐对离线参考，未手工逐行阅读。42,589 个支持输入无差异，14 个输入在程序接受域外；完整结果、程序 SHA 与数据 SHA 在 `preflight-010z/porter-reference.json`。标准库原创检查器不执行上游脚本。

三种分词政策、加权词典与金标准、有限词形表、四句 n-gram 语料、程序及测试均由本项目原创组织。Porter 后缀规则属于明确标识的算法实现，不宣称发明该方法；没有复制上游实现、页面图或长段文字。未核全文许可的资料仅作为参考链接；下载缓存和参考语料不随仓库分发。

## 主题分工与下一步

tokenization 解释边界、单位、还原与词典路径；stemming-lemmatization 从既定 token 出发解释归并、词性和歧义；ngram-models 从既定 token 序列建立有限历史概率。与 normalization 的字符变换、linguistic-structure 的结构分析、后续 BPE/高级平滑文章区分。正式正文需要各自完整推导、条件、复杂度、四个解释答案与双语核对；原型测试不是正文审校。
