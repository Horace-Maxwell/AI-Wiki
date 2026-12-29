import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'probabilistic-relevance-framework',
  edition: 'Foundations and Trends in Information Retrieval 2009',
  question: t(
    'Should the tenth mention of a word count as much as the first?',
    '一个词第十次出现，应该和第一次同样重要吗？',
  ),
  baseline: t(
    'A short note mentioning a query term twice may be highly focused. A long manual can mention it ten times by accident. BM25 connects evidence from word rarity, repetition and document length. Its design lets repeated mentions add evidence at a decreasing rate.',
    '短便笺里查询词出现两次，可能已经很切题。长手册里偶然提到十次也不奇怪。BM25 结合词的稀有度、重复次数与文档长度。重复出现仍会增加证据，但增量逐渐减小。',
  ),
  mechanism: t(
    'For a term with frequency f, compare document length L with the collection mean. The parameter b sets how much that ratio changes the effective count. A positive k₁ sets the half-saturation point for the adjusted count. Multiply the saturation fraction by the term’s relevance weight w and sum over distinct query terms. This version omits a common scaling factor used by some implementations.',
    '设某词频次 f，将文长 L 与集合平均文长比较。参数 b 控制这个比值对有效计数的影响。正数 k₁ 决定调整计数达到半饱和的点。将饱和比例乘该词的相关性权重 w，再对不同查询词求和。此版本略去部分实现采用的公共比例因子。',
  ),
  formula: String.raw`\begin{aligned}B&=1-b+bL/\bar L,\quad f'=f/B\\S(d,q)&=\sum_{t\in q} w_t\frac{f'_t}{k_1+f'_t}\\{\rm IDF}_t&=\log\frac{N-n_t+0.5}{n_t+0.5}\end{aligned}`,
  walk: t(
    'One possible rarity weight is the displayed inverse document frequency (IDF) for N documents, nₜ containing the term. For an average-length document with k₁ = 1.5, three mentions use 3/4.5 of that weight. At double length and b = 0.75 the effective count is 3/1.75 and the fraction falls to about 0.533.',
    '一种可用的稀有度权重是所示逆文档频率（IDF），N 为文档总数，nₜ 为含词文档数。平均长度文档、k₁ = 1.5 时，三次出现用到权重的 3/4.5。若文长翻倍且 b = 0.75，有效计数为 3/1.75，比例降到约 0.533。',
  ),
  experiment: t(
    'This review develops the probabilistic relevance framework and synthesizes earlier retrieval experiments. Section 3.5 describes values between 1.2 and 2 for k₁ and between 0.5 and 0.8 for b as often reasonable. Section 3.6.1 combines evidence across fields before saturating it.',
    '这篇综述推导概率相关性框架并总结早期检索实验。第 3.5 节称 k₁ 在 1.2 与 2 之间、b 在 0.5 与 0.8 之间往往合理。第 3.6.1 节先合并各字段证据，再施加饱和函数。',
  ),
  comparison: {
    kind: 'example',
    title: t('How much of the available term weight is used?', '词权重已经用掉多少？'),
    metric: t('Saturation fraction', '饱和比例'),
    unit: '',
    precision: 4,
    direction: 'neutral',
    rows: [
      [t('1 mention', '1 次'), 0.4],
      [t('2 mentions', '2 次'), 0.5714],
      [t('3 mentions', '3 次'), 0.6667],
      [t('6 mentions', '6 次'), 0.8],
      [t('12 mentions', '12 次'), 0.8889],
    ],
    pair: [0, 4],
    at: t(
      'Equation 3.14, unit positive weight, average length and k₁ = 1.5',
      '公式 3.14，正权重为一，平均文长，k₁ = 1.5',
    ),
  },
  interpretation: t(
    'Doubling from three to six adds about 0.1333. Doubling again adds only 0.0889. If title and body saturated independently, one word could collect the ceiling twice. Combining fields first avoids that artifact.',
    '三次翻到六次增加约 0.1333。再翻倍只增加 0.0889。若标题与正文各自饱和，同一个词可能领两次上限。先合并字段可避免这种现象。',
  ),
  caveat: t(
    'The basic form does not encode word order or synonyms. The illustrated IDF can be negative for common terms. Tokenization, the IDF variant and length handling matter when reproducing a ranker.',
    '基本形式没有编码词序或同义词。示例 IDF 对常见词可能为负。复现排序器需要交代切词、IDF 变体与长度处理。',
  ),
  next: {
    title: 'Dense Passage Retrieval for Open-Domain Question Answering',
    url: 'https://arxiv.org/pdf/2004.04906v1',
    guide: 'dense-passage-retrieval-open-domain',
    where: t(
      'Dense Passage Retrieval, dot-product scoring and the BM25 baseline',
      '稠密段落检索，点积评分与 BM25 基线',
    ),
    lesson: t(
      'Try a query and a relevant passage with no shared content word. A lexical scorer may miss their connection. A learned embedding can connect paraphrases, but it can also blur a rare exact identifier.',
      '试试查询和相关段落没有共同实词的情况。词面评分可能漏掉关联。学习的嵌入能连接意译，但也可能模糊罕见的精确标识。',
    ),
  },
  checks: [
    [
      t('At b = 0, what remains of length normalization?', 'b = 0 时长度归一化还剩什么？'),
      t(
        'B equals one regardless of document length. Frequency saturation still operates.',
        '不论文长，B 都为一。词频饱和仍然起作用。',
      ),
    ],
    [
      t(
        'Can the optional numerator factor k₁ + 1 change the ranking?',
        '可选分子因子 k₁ + 1 能改变排序吗？',
      ),
      t(
        'If it multiplies every term of every candidate by the same positive constant, rank is unchanged. Mixing those scores with another ranker may require retuning the scale.',
        '若每篇候选的每一项都乘同一个正常数，排名不变。若与另一排序器混合，可能要重新调整尺度。',
      ),
    ],
  ],
  locations: t(
    'Sections 3.4.2 and 3.5, Equations 3.13–3.14 and field weighting in Section 3.6.1.',
    '第 3.4.2 和 3.5 节、公式 3.13–3.14 与第 3.6.1 节字段加权。',
  ),
  model: trace(
    'argument',
    t(
      'What if the same three mentions occur in a longer document?',
      '同样出现三次，文档更长会怎样？',
    ),
    t('Relative length', '相对文长'),
    t(
      'Fix b = 0.75, k₁ = 1.5, frequency 3 and term weight 1. Vary the ratio of document length to average length.',
      '固定 b = 0.75、k₁ = 1.5、词频 3 与词权重 1。改变文长相对平均值的比例。',
    ),
    6,
    [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0],
    {
      label: t('Length factor', '文长因子'),
      tex: String.raw`0.25+0.75\cdot @x`,
      compute: (x) => 0.25 + 0.75 * x,
    },
    { label: t('Adjusted count', '调整后计数'), tex: String.raw`3/@a`, compute: (_x, a) => 3 / a },
    {
      label: t('Term score', '词分数'),
      tex: String.raw`\frac{@b}{1.5+@b}`,
      compute: (_x, _a, b) => b / (1.5 + b),
    },
  ),
} satisfies Review;
