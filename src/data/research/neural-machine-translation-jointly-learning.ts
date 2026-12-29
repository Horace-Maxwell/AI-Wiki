import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-machine-translation-jointly-learning',
  edition: 'ICLR, 2015 · arXiv 1409.0473v7',
  fullText: 'https://arxiv.org/pdf/1409.0473v7',
  question: t(
    'When translating the next word, where should the decoder look back?',
    '翻译下一个词时，解码器该回头看哪里？',
  ),
  baseline: t(
    'A single summary has to preserve names, dates and their order until the last word is translated. Here the decoder can revisit a row of source annotations. Translating a number might emphasize a different row position from translating the verb beside it.',
    '一份摘要得把人名、日期和顺序保留到末词译完。这里解码器能反复查看一排源词注释。翻译数字和翻译它旁边的动词，重点可能落在不同位置。',
  ),
  mechanism: t(
    'A bidirectional encoder joins left and right hidden states in annotation hⱼ. At output step i, a small learned network scores each annotation against the previous decoder state s. Apply softmax across source positions and mix the annotations into context cᵢ. Gradients from predicting the translation also train the scoring network.',
    '双向编码器将左右隐状态拼成注释 hⱼ。输出第 i 步时，一个小网络根据上一步解码状态 s 给各注释打分。沿源位置做 softmax，再将注释混合成上下文 cᵢ。翻译预测传来的梯度也训练这个打分网络。',
  ),
  formula: String.raw`\begin{aligned}e_{ij}&=a(s_{i-1},h_j)\\\alpha_{ij}&=\frac{\exp(e_{ij})}{\sum_k\exp(e_{ik})}\\c_i&=\sum_j\alpha_{ij}h_j,\quad s_i=f(s_{i-1},y_{i-1},c_i)\end{aligned}`,
  walk: t(
    'Take two annotations with scalar values 2 and 8. Tied scores give context 5. If the second score exceeds the first by log 3, it earns three quarters of the weight and the context becomes 6.5. A later output can choose a different mixture.',
    '取标量注释 2 和 8。得分相同，上下文为 5。若第二项高出 log 3，权重就占四分之三，上下文变为 6.5。下个输出可以另选一组混合权重。',
  ),
  experiment: t(
    'On English-to-French translation, RNNencdec uses a fixed vector while RNNsearch uses attention. The suffix 50 is the maximum training sentence length. On all test sentences the longer-trained attention model reaches 28.45 BLEU, below Moses at 33.30. On the subset without unknown words it reaches 36.15 versus 35.63 for Moses.',
    '在英译法任务上，RNNencdec 使用定长向量，RNNsearch 使用注意力。后缀 50 是训练句长上限。全部测试句上，训练更久的注意力模型为 28.45 BLEU，低于 Moses 的 33.30。在无未知词子集上则为 36.15，Moses 为 35.63。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'What changes under the same training length cap?',
      '训练句长上限相同，结果如何变化？',
    ),
    metric: t('All-sentence BLEU', '全句集 BLEU'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('RNNencdec-50', 'RNNencdec-50'), 17.82],
      [t('RNNsearch-50', 'RNNsearch-50'), 26.75],
      [t('RNNsearch-50 · longer', 'RNNsearch-50 · 加练'), 28.45],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, all test sentences, 50-word training cap, last row trained longer',
      '表 1，全部测试句，训练上限 50 词，末行训练更久',
    ),
  },
  interpretation: t(
    'The first two rows differ by 8.93 BLEU. The longer run adds 1.70. Excluding unknowns selects a different population and can reverse the ranking against the phrase-based system.',
    '前两行差 8.93 BLEU。延长训练又增加 1.70。剔除未知词选出了另一批句子，甚至能颠倒与短语系统的排名。',
  ),
  caveat: t(
    'Scoring every source position at every output costs a number of comparisons proportional to both lengths multiplied together. The 30,000-word vocabularies limit coverage. Moses also used additional French text.',
    '每次输出都给全部源位置打分，比较次数与两端长度之积成正比。每种语言 30,000 词的词表限制覆盖。Moses 还使用了额外法语文本。',
  ),
  next: {
    title: 'The Mathematics of Statistical Machine Translation: Parameter Estimation',
    url: 'https://aclanthology.org/J93-2003.pdf',
    guide: 'mathematics-statistical-machine-translation',
    where: t(
      'Statistical machine translation, Model 1 on PDF pp. 8–11',
      '统计机器翻译，PDF 第 8–11 页的模型 1',
    ),
    lesson: t(
      'An alignment posterior in Model 1 distributes credit for generating an observed word. Here the soft weights mix features to predict a word. Similar-looking rows can play different probabilistic roles.',
      '模型 1 的对齐后验给生成已观察词的各来源分配贡献。这里的软权重混合特征，用于预测一个词。外观相似的行可以有不同的概率含义。',
    ),
  },
  checks: [
    [
      t(
        'Does every source word get total weight one across the translation?',
        '整段翻译中，每个源词的权重总和都是一吗？',
      ),
      t(
        'Each output row sums to one across sources. A source column can be revisited or nearly ignored.',
        '每个输出行沿源位置求和为一。某个源列可以反复被看，也可能几乎被忽略。',
      ),
    ],
    [
      t('What if both scores increase by the same amount?', '两个得分一起增加同样的量会怎样？'),
      t(
        'The softmax ratio is unchanged. Only the difference matters for this two-position mixture.',
        'softmax 比例不变。两位置混合只看差值。',
      ),
    ],
  ],
  locations: t(
    'Section 3.1, Table 1 on p. 7 and Section 6.1 on translation performance.',
    '第 3.1 节、第 7 页表 1 与讨论翻译表现的第 6.1 节。',
  ),
  model: trace(
    'experiment',
    t('How does a score gap move the context?', '得分差怎样移动上下文？'),
    t('Second score', '第二项得分'),
    t(
      'Hold annotations at 2 and 8. Keep the first score at zero and vary the second. Watch the mixture approach an endpoint.',
      '注释固定为 2 和 8。第一项得分为零，调第二项，观察混合结果如何靠近端点。',
    ),
    5,
    [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    {
      label: t('Relative weight', '相对权重'),
      tex: String.raw`e^{@x}`,
      compute: (x) => Math.exp(x),
    },
    {
      label: t('Second share', '第二项占比'),
      tex: String.raw`\frac{@a}{1+@a}`,
      compute: (_x, a) => a / (1 + a),
    },
    {
      label: t('Context', '上下文'),
      tex: String.raw`2+6\cdot @b`,
      compute: (_x, _a, b) => 2 + 6 * b,
    },
  ),
} satisfies Review;
