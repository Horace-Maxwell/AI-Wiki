import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'dense-passage-retrieval-open-domain',
  edition: 'arXiv 2004.04906v1',
  question: t(
    'If a passage contains the answer, why can a reader still fail?',
    '检索到含答案的段落，为什么还会答错？',
  ),
  baseline: t(
    'A question about an author’s birthplace may use none of the words in “grew up near”. BM25 rewards overlapping terms. Dense Passage Retrieval learns which question and passage vectors should point together. The reader still has to choose the right span.',
    '询问作者出生地时，提问用词可能与“在某地附近长大”毫无重合。BM25 奖励词项重合。稠密段落检索学习哪些问题和段落的向量应当匹配。后面的阅读器还得选对答案片段。',
  ),
  mechanism: t(
    'Encode a question and each passage separately with two BERT encoders. Score the two 768-dimensional outputs by dot product s. For a question, give the positive passage the numerator and include both it and selected negatives in the denominator. Other questions’ positive passages can supply negatives in the batch. Independent encoding lets the system index the corpus once.',
    '两套 BERT 编码器分别处理问题与段落。两个 768 维输出做点积得到分数 s。正段落占分子，分母包括它和选出的负段落。同批其他问题的正段落也可充当负例。独立编码使语料库能预先建立索引。',
  ),
  formula: String.raw`\ell(q)=-\log\frac{e^{s(q,p^+)}}{\sum_{p\in\mathcal{B}_q}e^{s(q,p)}}`,
  walk: t(
    'With one negative, subtract its logit from both scores. A positive lead of 2 gives probability 1/(1 + exp(−2)) ≈ 0.881 and loss 0.127 nats. At a tie the loss is log 2. A second true answer mislabeled negative pushes the training signal in the wrong direction.',
    '只有一个负例时，两边同时减去它的分数。正例领先 2 时，概率为 1/(1 + exp(−2)) ≈ 0.881，损失为 0.127 纳特。平手时损失为 log 2。若另一个正确答案误作负例，训练信号就会推错方向。',
  ),
  experiment: t(
    'The authors index roughly 21 million passages of 100 words. Table 2 tests whether an answer occurs in the first 20 passages for each Natural Questions test query. Select the single-dataset DPR training rows. Table 5 evaluates a reader’s final answer by exact match, a stricter outcome.',
    '作者为约 2,100 万个各含 100 词的段落建索引。表 2 在 Natural Questions 测试集逐题检查，前 20 段中是否出现答案。这里选单数据集训练的 DPR。表 5 另看阅读器最终回答与标准答案是否精确匹配，要求更高。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which retriever puts the answer in reach?', '哪种检索能把答案送到眼前？'),
    metric: t('Top-20 retrieval accuracy', '前 20 段命中率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('BM25', 'BM25'), 59.1],
      [t('BM25 + DPR', 'BM25 + DPR'), 76.6],
      [t('DPR', 'DPR'), 78.4],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, Natural Questions test, single-dataset training',
      '表 2，Natural Questions 测试集，单数据集训练',
    ),
  },
  interpretation: t(
    'The retriever gains 19.3 points over BM25. Exact match with the reader moves from 32.6 to 41.5, a gain of 8.9 points. Finding a string and choosing the right answer are different events.',
    '检索命中率比 BM25 高 19.3 个百分点。接上阅读器，精确匹配率从 32.6 升到 41.5，只多 8.9 个百分点。找到字符串和选对答案是两件事。',
  ),
  caveat: t(
    'For SQuAD the corresponding retrieval comparison reverses, 68.8 for BM25 versus 63.2 for DPR. Lexical overlap can be useful. Query throughput also leaves out the expense of rebuilding an index when the passage encoder changes.',
    '换到 SQuAD，检索排序反转，BM25 为 68.8，DPR 为 63.2。词面重合有时很有用。只算查询吞吐量还漏掉了更换段落编码器时重建索引的成本。',
  ),
  next: {
    title: 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks',
    url: 'https://arxiv.org/pdf/2005.11401v1',
    guide: 'retrieval-augmented-generation-knowledge-intensive',
    where: t('RAG, pp. 2–3, the two marginalizations', 'RAG 第 2–3 页，两种边缘化方式'),
    lesson: t(
      'RAG uses DPR to retrieve candidate texts and combines a generator’s probabilities across them. Check whether the document can change at every output token.',
      'RAG 用 DPR 找候选文本，再跨文档合并生成器的概率。留意每个输出词元能否换一篇文档。',
    ),
  },
  checks: [
    [
      t('Does adding 3 to every logit change this loss?', '所有分数都加 3，损失会变吗？'),
      t(
        'No. The common multiplier exp(3) cancels in the ratio.',
        '不变，分子分母共有的 exp(3) 会约掉。',
      ),
    ],
    [
      t(
        'Can top-100 retrieval accuracy fall below top-20 on an unchanged ranking?',
        '同一排序里，前 100 命中率会低于前 20 吗？',
      ),
      t(
        'No. The first 20 are a subset. A reader with a fixed budget can still fare worse if given distracting text.',
        '不会。前 20 段是子集。但阅读预算有限，干扰段落仍可能让最终回答更差。',
      ),
    ],
  ],
  locations: t(
    'Pages 3–5 on encoding, negatives and corpus construction. Tables 2 and 5, Section 5.5.',
    '第 3–5 页的编码、负例与语料构造，表 2、5，第 5.5 节。',
  ),
  model: trace(
    'experiment',
    t('How much does a close rival cost?', '一个难分的对手会增加多少损失？'),
    t('Positive score minus negative', '正例分数减负例分数'),
    t(
      'One question, one positive and one negative. The dial sets their dot-product difference. Loss is in natural logarithm units.',
      '一个问题、一正一负。滑块改变两者点积之差。损失按自然对数计算。',
    ),
    6,
    [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    {
      label: t('Relative rival mass', '负例与正例之比'),
      tex: String.raw`e^{-@x}`,
      compute: (x) => Math.exp(-x),
    },
    {
      label: t('Positive probability', '正例概率'),
      tex: String.raw`\frac{1}{1+@a}`,
      compute: (_x, a) => 1 / (1 + a),
    },
    {
      label: t('Loss in nats', '损失（纳特）'),
      tex: String.raw`-\ln @b`,
      compute: (_x, _a, b) => -Math.log(b),
    },
  ),
} satisfies Review;
