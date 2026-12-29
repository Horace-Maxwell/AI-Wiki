import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'language-models-are-unsupervised-multitask',
  edition: 'OpenAI report, 2019',
  question: t(
    'Did the model improve, or did a rule change the answer?',
    '进步的是模型，还是改变答案的规则？',
  ),
  baseline: t(
    'Ask a text predictor to finish a passage with exactly one word. It may prefer a common connecting word that would make sense in a longer continuation. The benchmark expects the passage to end. The GPT-2 report shows how much that small mismatch can matter.',
    '让文字预测器用恰好一个词补完一段话。它可能更偏爱在长续写里很自然的常见连接词。评测却期待文章就此结束。GPT-2 报告展示了这点错位能有多大影响。',
  ),
  mechanism: t(
    'A causal model assigns a sequence probability by multiplying next-token probabilities. Write the task and evidence into prefix c, keep the parameters fixed and score continuations. A decoding rule can restrict eligible answers to set A. If we condition on that set, each surviving probability is divided by the total retained mass. The ranking among survivors is unchanged.',
    '因果模型把下一词元概率相乘得到序列概率。将任务和证据写进前缀 c，固定参数，给续写打分。解码规则可以将候选限制为集合 A。若以该集合为条件，每个保留项的概率都除以保留总质量。幸存候选之间的次序不变。',
  ),
  formula: String.raw`\begin{aligned}p(y\mid c)&=\prod_t p(y_t\mid c,y_{<t})\\Z_A&=\sum_{w\in A}p(w\mid c)\\p_A(w\mid c)&=\frac{\mathbf1[w\in A]p(w\mid c)}{Z_A},\quad Z_A>0\end{aligned}`,
  walk: t(
    'A connector has probability 0.4, a name 0.3 and two other endings 0.2 and 0.1. Exclude the connector and the name wins. Renormalizing gives the name probability 0.5. No model weight has changed. This is a one-token teaching example.',
    '连接词概率 0.4，人名 0.3，另外两个结尾为 0.2 与 0.1。排除连接词，人名就胜出。重新归一化后人名概率为 0.5。模型权重没有改变。这是单词元教学例子。',
  ),
  experiment: t(
    'On LAMBADA final-word prediction the report gives 52.66% accuracy before applying a stop-word filter and 63.24% after it. The listed previous best was 59.23%. In a different format, a story followed by dialogue, the fixed model reached 55 F1 on the CoQA development set.',
    'LAMBADA 末词预测上，报告给出应用停用词过滤前准确率 52.66%，过滤后 63.24%。所列此前最佳为 59.23%。换成故事后接对话的形式，固定模型在 CoQA 开发集上得到 55 F1。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which result clears the earlier benchmark?', '哪项结果超过此前基准？'),
    metric: t('LAMBADA accuracy', 'LAMBADA 准确率'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('GPT-2 · raw', 'GPT-2 · 原始'), 52.66],
      [t('Previous best', '此前最佳'), 59.23],
      [t('GPT-2 · filtered', 'GPT-2 · 过滤'), 63.24],
    ],
    pair: [0, 2],
    at: t(
      'Section 3.3 and the language modeling results on p. 5, final-word accuracy',
      '第 3.3 节与第 5 页语言建模结果，末词准确率',
    ),
  },
  interpretation: t(
    'The filter changes the result by 10.58 percentage points. The earlier result lies between the two. A comparison should disclose which prediction rule is part of the system.',
    '过滤规则使结果相差 10.58 个百分点。此前成绩正好在两者之间。比较时需要交代系统包含哪种预测规则。',
  ),
  caveat: t(
    'No task-specific weight update still leaves choices about prompts, tokenization and decoding. The report gives only 4.1% correct on its Natural Questions setup. A cloze result cannot stand in for reliable factual recall.',
    '即使没有任务专用的权重更新，仍要选择提示、切词和解码方式。在报告的 Natural Questions 设置中只答对 4.1%。完形填空成绩无法代替可靠的事实回忆能力。',
  ),
  next: {
    title: 'Improving Language Understanding by Generative Pre-Training',
    url: 'https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf',
    guide: 'improving-language-understanding-generative-pre',
    where: t('Generative pretraining, Equation 5 and Table 5', '生成式预训练，公式 5 与表 5'),
    lesson: t(
      'The earlier classifier tunes pretrained parameters with labeled examples. Compare what gets updated there with the test-time change of candidate eligibility here.',
      '早期分类器用标注样本微调预训练参数。可以比较那里更新的内容与这里测试时对候选资格的改动。',
    ),
  },
  checks: [
    [
      t('Can filtering ever make the right answer impossible?', '过滤有可能让正确答案无法输出吗？'),
      t(
        'Yes. If the reference itself is excluded, its conditional probability becomes zero even when it was ranked first.',
        '会。如果参考答案本身被排除，即使它原来排第一，条件概率也会变成零。',
      ),
    ],
    [
      t(
        'Does the task require renormalization to find the winning word?',
        '只找胜出词必须重新归一化吗？',
      ),
      t(
        'No. Every retained score is divided by the same positive quantity. The argmax is identical among retained candidates.',
        '不必。保留分数都除以同一个正数。在保留候选中最大项相同。',
      ),
    ],
  ],
  locations: t(
    'Sections 3.3, 3.5 and 3.8 on pp. 5–7. Read the filter description beside the accuracy table.',
    '第 5–7 页第 3.3、3.5、3.8 节。将过滤描述与准确率表对读。',
  ),
  model: trace(
    'experiment',
    t('How much probability can a filter reassign?', '过滤能重新分配多少概率？'),
    t('Removed mass', '移除质量'),
    t(
      'A retained answer starts at 0.3. Vary the mass removed from other tokens up to 0.7. Track the probability gain after conditioning.',
      '保留答案原概率为 0.3。从其他词元移除最多 0.7 的质量，追踪条件化后的概率增量。',
    ),
    4,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
    { label: t('Kept mass', '保留质量'), tex: String.raw`1-@x`, compute: (x) => 1 - x },
    {
      label: t('Revised probability', '新概率'),
      tex: String.raw`0.3/@a`,
      compute: (_x, a) => 0.3 / a,
    },
    {
      label: t('Probability gain', '概率增量'),
      tex: String.raw`@b-0.3`,
      compute: (_x, _a, b) => b - 0.3,
    },
  ),
} satisfies Review;
