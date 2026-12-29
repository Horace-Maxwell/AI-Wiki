import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'efficient-estimation-word-representations-vector',
  edition: 'arXiv 1301.3781v3',
  question: t(
    'What can you learn by hiding one word and ignoring the order of its neighbors?',
    '藏起一个词，再打乱邻词，还能学到什么？',
  ),
  baseline: t(
    'Read “please ___ the door”. The nearby words narrow the choice. To learn word vectors on much more text, the authors simplify an expensive neural language model. They keep the prediction task, share the lookup operation and remove the nonlinear hidden layer.',
    '读“请 ___ 门”。邻词缩小了选择范围。为了在更多文本上学词向量，作者简化了开销大的神经语言模型。保留预测任务，共享查表操作，去掉非线性隐层。',
  ),
  mechanism: t(
    'Continuous bag of words (CBOW) averages input vectors v from a context C to predict the middle word. Skip-gram reverses the task and predicts neighboring words separately from the center. Write u for an output vector and s for a candidate score before normalization. A hierarchical softmax can replace the flat choice by binary decisions on a path.',
    '连续词袋模型（CBOW）将上下文 C 的输入向量 v 取平均，预测中间的词。Skip-gram 反过来，从中心词分别预测邻词。u 表示输出向量，s 为归一化前的候选分数。层次 softmax 可以把一次平铺选择换成沿树路径进行的二元决策。',
  ),
  formula: String.raw`\begin{aligned}h_{\rm CBOW}&=\frac1{|C|}\sum_{j\in C}v_{w_j},\quad s_k=u_k^\top h\\L_{\rm SG}&=-\sum_{j\in C}\log p(w_j\mid w_t)\\\hat w&=\arg\max_{w\notin\{a,b,c\}}\cos(v_w,v_b-v_a+v_c)\end{aligned}`,
  walk: t(
    'Two scalar context values 2 and −1 give mean 0.5 regardless of order. Against a competitor with score zero, an output weight 2 gives score 1 and probability about 0.731. For analogy evaluation the last line instead searches for the direction of a vector offset.',
    '两个标量上下文值 2 和 −1 无论顺序如何，平均值都是 0.5。若对手分数为零，输出权重为 2，候选分数为 1，概率约 0.731。做类比评测时，最后一行改为寻找向量偏移所指的方向。',
  ),
  experiment: t(
    'Table 3 keeps training data and vector width at the same settings across architectures, with 640 coordinates. For semantic questions, Skip-gram reaches 55%. For syntactic questions it scores 59% while CBOW reaches 64%. The final column is a separate Microsoft Research task.',
    '表 3 各架构使用相同训练数据和相同的 640 维向量。语义题上 Skip-gram 达 55%。句法题上它为 59%，CBOW 为 64%。末列是另一项微软研究院任务。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Who wins on meaning alone?', '只看语义谁更好？'),
    metric: t('Semantic analogy accuracy', '语义类比准确率'),
    unit: '%',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('RNNLM', 'RNNLM'), 9.0],
      [t('NNLM', 'NNLM'), 23.0],
      [t('CBOW', 'CBOW'), 24.0],
      [t('Skip-gram', 'Skip-gram'), 55.0],
    ],
    pair: [0, 3],
    at: t('Table 3, 640-dimensional models, semantic column only', '表 3，640 维模型，只取语义列'),
  },
  interpretation: t(
    'Skip-gram leads CBOW by 31 percentage points on this column. On syntax CBOW leads by 5 points. Which model comes out ahead depends partly on the mix of questions.',
    '这一列 Skip-gram 比 CBOW 高 31 个百分点。句法题则是 CBOW 高 5 个百分点。最终哪种模型领先，部分取决于两类题目的比例。',
  ),
  caveat: t(
    'One vector has to cover every sense of a word. A vector analogy score can reward regularities in a chosen vocabulary without testing whether a system can use those words correctly in a sentence.',
    '同一个向量要容纳一个词的所有含义。向量类比分数可以奖励特定词表里的规律，却没有检查系统能否在句中正确使用这些词。',
  ),
  next: {
    title: 'Distributed Representations of Words and Phrases and their Compositionality',
    url: 'https://arxiv.org/pdf/1310.4546v1',
    guide: 'distributed-representations-words-phrases-their',
    where: t(
      'Distributed Representations of Words and Phrases, Section 2.2 and Table 1',
      '词与短语分布式表示，第 2.2 节与表 1',
    ),
    lesson: t(
      'Keep the center-to-context direction and change the output training rule. The later negative sampling experiment separates the choice of task from the cost of scoring the vocabulary.',
      '保留中心预测邻词的方向，换输出端的训练规则。后续负采样实验把任务选择与给词表打分的成本分开考察。',
    ),
  },
  checks: [
    [
      t(
        'If the same four context words appear in reverse order, what changes for this CBOW model?',
        '相同的四个上下文词顺序颠倒，这个 CBOW 模型会怎样？',
      ),
      t(
        'The average stays fixed. With unchanged output parameters the model makes the same prediction.',
        '平均值不变。若输出参数相同，预测就相同。',
      ),
    ],
    [
      t(
        'Does the analogy formula train the vectors in this experiment?',
        '本实验用类比公式训练向量吗？',
      ),
      t(
        'No. Context prediction supplies the learning signal. Analogy questions probe the geometry afterwards.',
        '没有。上下文预测提供学习信号，类比题事后检验几何结构。',
      ),
    ],
  ],
  locations: t(
    'Sections 3.1–3.2, Section 4.1 and Table 3 on p. 7.',
    '第 3.1–3.2 节、第 4.1 节与第 7 页表 3。',
  ),
  model: trace(
    'experiment',
    t('How does one neighbor affect a prediction?', '一个邻词如何影响预测？'),
    t('Other neighbor', '另一个邻词'),
    t(
      'Use two scalar neighbors. Fix one at 2. Compare a candidate of weight 2 with a zero-score alternative using a two-choice softmax.',
      '设两个标量邻词，一个固定为 2。用二选一的 softmax 比较权重为 2 的候选与分数为零的对手。',
    ),
    4,
    [-5.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0],
    {
      label: t('Context mean', '上下文均值'),
      tex: String.raw`\frac{2+@x}{2}`,
      compute: (x) => (2 + x) / 2,
    },
    { label: t('Score gap', '分数差'), tex: String.raw`2\cdot @a`, compute: (_x, a) => 2 * a },
    {
      label: t('Probability', '概率'),
      tex: String.raw`\frac1{1+\exp(-@b)}`,
      compute: (_x, _a, b) => 1 / (1 + Math.exp(-b)),
    },
  ),
} satisfies Review;
