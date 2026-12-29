import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'bleu-method-automatic-evaluation-machine',
  edition: 'ACL, 2002',
  question: t(
    'Can a translator score well by repeating one correct word?',
    '把一个译对的词反复说，能得高分吗？',
  ),
  baseline: t(
    'Suppose a reference reads “dogs chase birds” and the candidate says “dogs dogs dogs”. Every candidate word occurs somewhere in the reference. BLEU limits the credit for dogs to the number of times a single reference actually uses it. Longer matching chunks also reward local word order.',
    '参考译文是“狗 追 鸟”，候选却写“狗 狗 狗”。候选中的每个词在参考里都出现过。BLEU 对“狗”的奖励最多给到单篇参考实际使用的次数。匹配较长片段还能奖励局部语序。',
  ),
  mechanism: t(
    'For each sentence and n-gram, cap the candidate count at the largest reference count. Pool clipped counts and total candidate counts over the corpus to obtain precision pₙ. Take a weighted geometric mean, usually through order 4. Penalize short output using total candidate length c and effective reference length r, formed by summing closest reference lengths.',
    '逐句逐个 n 元组，将候选计数截到各参考计数的最大值。跨语料汇总截断计数和候选总计数，求精确率 pₙ。再取加权几何平均，通常算到 4 元组。对过短输出施加惩罚，c 为候选总长，r 是逐句选最接近的参考长度再相加。',
  ),
  formula: String.raw`\begin{aligned}C_{\rm clip}(g)&=\min(C(g),\max_j C_j(g))\\{\rm BP}&=\exp(\min(0,1-r/c)),\quad c>0\\{\rm BLEU}&={\rm BP}\exp\!\left(\sum_n w_n\log p_n\right),\quad\sum_n w_n=1\end{aligned}`,
  walk: t(
    'The repeated candidate earns unigram precision 1/3 and zero bigram matches. With positive weight on bigrams, unsmoothed BLEU is zero by the limiting rule. For the control below fix the geometric mean at 0.5 and isolate length. At c = 8 and r = 10 the score falls to about 0.389.',
    '重复的候选一元精确率只有 1/3，二元匹配为零。只要二元权重为正，未平滑的 BLEU 按极限取零。下方固定几何平均为 0.5，单看长度。c = 8、r = 10 时分数降至约 0.389。',
  ),
  experiment: t(
    'Table 1 uses 500 Chinese-to-English news sentences and two references. Three systems and two human translators receive aggregate scores. Across those five outputs the reported correlations with monolingual and bilingual judgments are 0.99 and 0.96 respectively.',
    '表 1 使用 500 句汉译英新闻和两份参考。三个系统和两位译者分别得到汇总分数。在这五组输出间，与单语、双语评审结果的相关系数分别为 0.99 和 0.96。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How far apart were the five translations?', '五组译文相差多少？'),
    metric: t('Corpus BLEU on the 0–1 scale', '语料 BLEU，范围 0–1'),
    unit: '',
    precision: 4,
    direction: 'higher',
    rows: [
      [t('S1', 'S1'), 0.0527],
      [t('S2', 'S2'), 0.0829],
      [t('S3', 'S3'), 0.093],
      [t('H1', 'H1'), 0.1934],
      [t('H2', 'H2'), 0.2571],
    ],
    pair: [0, 4],
    at: t(
      'Table 1, 500 sentences, two references, S for system and H for human',
      '表 1，500 句，两份参考，S 为系统，H 为人工',
    ),
  },
  interpretation: t(
    'S3 leads S2 by 0.0101. Changing the reference count can shift scores much more. One human translation scored 0.2571 against two references and 0.3468 against four.',
    'S3 领先 S2 0.0101。改变参考数量可能造成更大波动。一份人工译文对两份参考得 0.2571，对四份参考则得 0.3468。',
  ),
  caveat: t(
    'A correct paraphrase can share few phrases. The five aggregate points say little about a single sentence or a subtle factual reversal. Keep tokenization, smoothing, references and scale fixed across runs and inspect examples.',
    '正确的意译也可能很少重合。五个汇总点很难说明单句质量或细微的事实颠倒。比较时固定切词、平滑、参考与分数尺度，并查看译例。',
  ),
  next: {
    title: 'The Mathematics of Statistical Machine Translation: Parameter Estimation',
    url: 'https://aclanthology.org/J93-2003.pdf',
    guide: 'mathematics-statistical-machine-translation',
    where: t(
      'Statistical machine translation, Section 5 and Figure 15',
      '统计机器翻译，第 5 节与图 15',
    ),
    lesson: t(
      'A model can assign probabilities to many valid word choices. A finite reference set may credit only a few of them. Compare what the model predicts with what the metric counts.',
      '模型能给许多合理选词分配概率，有限参考可能只认可其中几种。对照模型在预测什么、指标在数什么。',
    ),
  },
  checks: [
    [
      t('Can a long translation earn a brevity bonus?', '译得很长会拿到长度奖励吗？'),
      t(
        'The penalty saturates at 1. Extra unmatched words still increase precision denominators.',
        '惩罚因子最多为 1。多出的不匹配词还会增大精确率分母。',
      ),
    ],
    [
      t(
        'Two references contain a word twice and three times. How many of five copies count?',
        '两份参考中某词出现两次和三次，候选的五次能算几次？',
      ),
      t(
        'Three. Use the maximum per reference, so copies cannot be accumulated across alternative translations.',
        '三次。取单份参考的最大次数，不能把不同译法里的次数累加。',
      ),
    ],
  ],
  locations: t(
    'Section 2, corpus clipping and brevity penalty on pp. 3–5, Table 1 on p. 6 and Section 5.',
    '第 2 节，第 3–5 页语料截断与长度惩罚，第 6 页表 1 和第 5 节。',
  ),
  model: trace(
    'experiment',
    t('Where does the length penalty stop?', '长度惩罚在哪里停止？'),
    t('Candidate length', '候选长度'),
    t(
      'Use effective reference length 10. Hold the precision mean at 0.5 to isolate the penalty. Real edits usually change both factors.',
      '有效参考长度为 10。固定精确率几何平均为 0.5，单看惩罚。实际改动通常影响两项。',
    ),
    4,
    [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0],
    {
      label: t('Log penalty', '对数惩罚'),
      tex: String.raw`\min(0,1-10/@x)`,
      compute: (x) => Math.min(0, 1 - 10 / x),
    },
    {
      label: t('Length factor', '长度因子'),
      tex: String.raw`\exp(@a)`,
      compute: (_x, a) => Math.exp(a),
    },
    {
      label: t('BLEU', 'BLEU 分数'),
      tex: String.raw`0.5\cdot @b`,
      compute: (_x, _a, b) => 0.5 * b,
    },
  ),
} satisfies Review;
