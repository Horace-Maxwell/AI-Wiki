import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'distributed-representations-words-phrases-their',
  edition: 'arXiv 1310.4546v1',
  question: t(
    'Why show a model words that never appeared beside the center word in this window?',
    '为什么给模型看这扇窗口里根本没出现的词？',
  ),
  baseline: t(
    'A full vocabulary prediction asks which of many thousands of words is the right neighbor. Negative sampling gives the model a smaller exercise. Raise the score of a pair seen in the text and lower the scores of pairs made by drawing random alternatives. The sampled negatives can include plausible neighbors.',
    '完整词表预测要从成千上万的词里挑出邻词。负采样给模型一道小题。提高文中出现的词对分数，降低随机抽取替代词所组成的词对分数。抽中的负例也可能是合理邻词。',
  ),
  mechanism: t(
    'Let s be the dot product of input and output vectors. Apply a sigmoid σ to a positive score and to the negation of each of k noise scores. Maximize their summed log probabilities. The proposed noise distribution raises unigram frequency f to the power 3/4. Separately, subsampling drops many common training tokens before windows are formed.',
    '设 s 为输入向量与输出向量的点积。对正例分数及 k 个噪声分数的相反数分别应用 sigmoid 函数 σ，最大化对数概率之和。噪声分布对一元频率 f 取 3/4 次方。另一个步骤是下采样，在构造窗口前丢掉不少高频训练词。',
  ),
  formula: String.raw`\begin{aligned}P_n(w)&=\frac{f(w)^{3/4}}{\sum_v f(v)^{3/4}}\\J&=\log\sigma(s_+)+\sum_{i=1}^k\log\sigma(-s_i)\\\partial_{s_i}J&=-\sigma(s_i)\end{aligned}`,
  walk: t(
    'If one word is 16 times as frequent, the sampling odds become 8 to 1. A negative pair at score 0 pushes down with derivative −0.5. At score −3 the magnitude shrinks to about 0.047. Already easy negatives demand little change.',
    '一个词的频率若是另一个的 16 倍，抽样比变为 8 比 1。负例分数为 0 时，向下推动的导数为 −0.5。分数为 −3 时幅度缩至约 0.047。已经容易分辨的负例只需很小改动。',
  ),
  experiment: t(
    'On a billion-word corpus Table 1 compares 300-dimensional Skip-gram variants. With five negatives the reported time drops from 38 to 14 minutes after subsampling at threshold 0.00001. Total analogy accuracy moves from 59% to 60%. With 15 negatives it stays at 61%.',
    '表 1 在十亿词语料上比较 300 维 Skip-gram 变体。每次取五个负例时，按阈值 0.00001 下采样，报告的时间从 38 分钟降至 14 分钟。类比总准确率从 59% 升至 60%。用 15 个负例时两者均为 61%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How many minutes did each training run take?', '每次训练用了多少分钟？'),
    metric: t('Training time', '训练时间'),
    unit: ' min',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('NEG-5', 'NEG-5'), 38.0],
      [t('NEG-15', 'NEG-15'), 97.0],
      [t('NEG-15 · subsampled', 'NEG-15 · 下采样'), 36.0],
      [t('NEG-5 · subsampled', 'NEG-5 · 下采样'), 14.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, 300 dimensions, matched rows with and without subsampling',
      '表 1，300 维，有无下采样的对应行',
    ),
  },
  interpretation: t(
    'Keeping k at 5 saves 24 minutes with subsampling. Table 3’s jump from 19% to 47% on phrase analogies belongs to the hierarchical Huffman model. The five-negative model moves from 24% to 27% there.',
    '固定 k 为 5，下采样节省 24 分钟。表 3 短语类比从 19% 跃至 47% 的是层次霍夫曼模型。五负例模型在该表从 24% 变为 27%。',
  ),
  caveat: t(
    'Binary pair scores do not form a normalized next-word distribution. Subsampling also changes which words end up near one another, so the time saving comes with a different training sample.',
    '词对的二元分数不能组成归一化的下一词分布。下采样还会改变哪些词最终相邻，因此省时也伴随训练样本变化。',
  ),
  next: {
    title: 'GloVe: Global Vectors for Word Representation',
    url: 'https://aclanthology.org/D14-1162.pdf',
    guide: 'glove',
    where: t('GloVe, Equations 8 and 9 and Table 2', 'GloVe，公式 8、9 与表 2'),
    lesson: t(
      'GloVe fits a weighted objective over stored co-occurrence counts. Compare how each approach decides which frequent and rare pairs receive most of the training effort.',
      'GloVe 对存下的共现计数拟合加权目标。可以对照两种方法怎样决定高频和低频词对各得到多少训练机会。',
    ),
  },
  checks: [
    [
      t(
        'If a noise word is a real neighbor elsewhere, is sampling broken?',
        '噪声词在别处真是邻词，说明采样坏了吗？',
      ),
      t(
        'The label identifies a draw from a noise process. It makes no universal statement that two words cannot occur together.',
        '标签标明该次抽样来自噪声过程，并未断言两个词绝不共现。',
      ),
    ],
    [
      t(
        'What happens to the per-negative gradient if k doubles and its score is fixed?',
        '若 k 加倍而某个负例分数固定，该项梯度怎样变？',
      ),
      t(
        'That term stays the same. More terms contribute to the total gradient on the shared center vector.',
        '该项不变。只是有更多项共同影响中心向量的总梯度。',
      ),
    ],
  ],
  locations: t(
    'Sections 2.2–2.3 and the word and phrase results in Tables 1 and 3 on pp. 5–6.',
    '第 2.2–2.3 节与第 5–6 页表 1、表 3 的词和短语结果。',
  ),
  model: trace(
    'experiment',
    t('Which negative pair pushes hardest?', '哪个负例推得最用力？'),
    t('Negative score', '负例分数'),
    t(
      'Vary one negative score. The positive term stays fixed. Read the gradient of the maximized objective with respect to this score.',
      '调节一个负例分数，正例项固定。看最大化目标对这个分数的梯度。',
    ),
    5,
    [-5.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0],
    { label: t('Odds', '赔率'), tex: String.raw`\exp(@x)`, compute: (x) => Math.exp(x) },
    {
      label: t('Sigmoid', '逻辑函数'),
      tex: String.raw`\frac{@a}{1+@a}`,
      compute: (_x, a) => a / (1 + a),
    },
    { label: t('Score gradient', '分数梯度'), tex: String.raw`-@b`, compute: (_x, _a, b) => -b },
  ),
} satisfies Review;
