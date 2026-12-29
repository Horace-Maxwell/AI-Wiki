import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-probabilistic-language-model',
  edition: 'JMLR, 2003',
  question: t(
    'How can a sentence help predict a different sentence the model has never read?',
    '一句话怎么帮模型预测没见过的另一句话？',
  ),
  baseline: t(
    'Imagine training on “the kitten drank milk” and seeing “the puppy drank” at test time. A literal count for the full phrase may be absent. If kitten and puppy learn similar coordinates from many contexts, an update on one history can help the other.',
    '训练时读过“小猫 喝了 牛奶”，测试时读到“小狗 喝了”。完整短语可能一次都没数到。如果小猫和小狗从大量语境里学得相近的坐标，对一种历史的更新也可能帮到另一种。',
  ),
  mechanism: t(
    'Look up each of the previous n − 1 words in a shared table C and concatenate the m-dimensional vectors in order. A hidden layer mixes this input x. Each vocabulary item receives a score z, optionally including a direct linear path W. Softmax normalizes scores. Maximizing the log probability of the next word trains both the table and the predictor.',
    '在共享表 C 中查前 n − 1 个词，按顺序拼接每个 m 维向量。隐层混合输入 x。每个候选词得到分数 z，可选用直接线性通路 W。用 softmax 归一化。最大化下一词的对数概率，同时训练查找表和预测器。',
  ),
  formula: String.raw`\begin{aligned}x&=[C(w_{t-n+1});\ldots;C(w_{t-1})]\\z&=b+Wx+U\tanh(d+Hx)\\p_i&=\frac{e^{z_i}}{\sum_j e^{z_j}},\quad {\rm PPL}=\exp\!\left(-\frac1T\sum_t\log p_{w_t}\right)\end{aligned}`,
  walk: t(
    'If two observed next words receive probabilities 0.5 and 0.125, their geometric mean is 0.25. Perplexity is its reciprocal, 4. Improving only the second probability to 0.5 cuts perplexity to 2.',
    '若两个实际出现的下一词概率分别是 0.5 和 0.125，几何平均是 0.25。困惑度取倒数得 4。只把第二项概率提高到 0.5，困惑度就降为 2。',
  ),
  experiment: t(
    'In Table 1, Brown corpus models MLP7 and MLP5 share 50 hidden units and 30-dimensional word vectors. The order rises from 3 to 5. MLP6 also mixes in a count-based model. On AP News in Table 2 a mixed network scores 109 versus 117 for the order-5 Kneser–Ney backoff model.',
    '表 1 的布朗语料实验中，MLP7 与 MLP5 同为 50 个隐单元、30 维词向量。阶数从 3 升到 5。MLP6 还混入计数模型。表 2 的美联社新闻上，混合网络为 109，5 阶 Kneser–Ney 回退模型为 117。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much do context and mixing change surprise?',
      '上下文与混合各使意外程度改变多少？',
    ),
    metric: t('Brown test perplexity', '布朗语料测试困惑度'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('MLP7 · n = 3', 'MLP7 · n = 3'), 293.0],
      [t('MLP5 · n = 5', 'MLP5 · n = 5'), 279.0],
      [t('MLP6 · mix', 'MLP6 · 混合'), 259.0],
      [t('MLP10 · mix', 'MLP10 · 混合'), 252.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, Brown corpus, test column. MLP10 changes hidden size and the direct connection.',
      '表 1，布朗语料测试列。MLP10 还改变了隐层大小与直连。',
    ),
  },
  interpretation: t(
    'The extra two history positions reduce perplexity by 14 between MLP7 and MLP5. MLP6 reduces it by another 20 with mixing. Crediting the entire gap to longer context would conflate these changes.',
    '从 MLP7 到 MLP5，多两个历史位置使困惑度低 14。混合后的 MLP6 又低 20。将全部差距归于更长上下文会混淆这些改动。',
  ),
  caveat: t(
    'A single entry per word must serve different senses. Full softmax scores the whole vocabulary for every example. Perplexities require a common test distribution, tokenization and unknown-word policy for a meaningful comparison.',
    '一个词的多个词义共用一个表项。完整 softmax 对每个样本都要给整个词表打分。比较困惑度需要相同的测试分布、切词方式和未知词处理规则。',
  ),
  next: {
    title: 'Efficient Estimation of Word Representations in Vector Space',
    url: 'https://arxiv.org/pdf/1301.3781v3',
    guide: 'efficient-estimation-word-representations-vector',
    where: t(
      'Efficient Estimation of Word Representations, CBOW and Skip-gram in Section 3',
      '高效词表示论文，第 3 节的 CBOW 与 Skip-gram',
    ),
    lesson: t(
      'Replace the ordered concatenation with a pooled context and remove the nonlinear hidden layer. The faster training objective emphasizes useful word vectors, changing what the reported evaluations measure.',
      '把有序拼接换成上下文汇总，去掉非线性隐层。更快的训练目标强调词向量的实用性，评测所衡量的内容随之改变。',
    ),
  },
  checks: [
    [
      t('With n = 5 and m = 30, how wide is x?', 'n = 5、m = 30 时 x 有多宽？'),
      t(
        'Four earlier words contribute 30 coordinates each, so the input has 120 coordinates.',
        '四个前词各提供 30 个坐标，输入共 120 维。',
      ),
    ],
    [
      t('What happens if every candidate score increases by 10?', '所有候选的分数都加 10 会怎样？'),
      t(
        'Every exponential is multiplied by the same factor, which cancels. Probabilities and perplexity stay fixed.',
        '各指数项都乘同一个因子，归一化时抵消。概率和困惑度不变。',
      ),
    ],
  ],
  locations: t(
    'Network diagram and softmax on p. 6 of the PDF, Section 4.2 and Tables 1–2 on pp. 13–14.',
    'PDF 第 6 页的网络图与 softmax，第 4.2 节及第 13–14 页表 1–2。',
  ),
  model: trace(
    'experiment',
    t('Which word dominates the average surprise?', '哪个词更影响平均意外程度？'),
    t('Second probability', '第二项概率'),
    t(
      'Evaluate two positions. Fix the probability of the first correct answer at 0.5 and vary the second. Use natural logarithms.',
      '只评两个位置。第一个正确答案的概率固定为 0.5，调第二个。使用自然对数。',
    ),
    4,
    [0.01, 0.025, 0.05, 0.1, 0.125, 0.25, 0.5, 0.75, 1.0],
    {
      label: t('Second loss', '第二项损失'),
      tex: String.raw`-\ln(@x)`,
      compute: (x) => -Math.log(x),
    },
    {
      label: t('Mean loss', '平均损失'),
      tex: String.raw`\frac{@a-\ln(0.5)}{2}`,
      compute: (_x, a) => (a - Math.log(0.5)) / 2,
    },
    {
      label: t('Perplexity', '困惑度'),
      tex: String.raw`\exp(@b)`,
      compute: (_x, _a, b) => Math.exp(b),
    },
  ),
} satisfies Review;
