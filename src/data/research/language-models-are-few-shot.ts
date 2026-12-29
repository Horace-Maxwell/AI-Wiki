import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'language-models-are-few-shot',
  edition: 'arXiv 2005.14165v4',
  question: t(
    'How can an example change the answer without changing a weight?',
    '权重一动不动，例子怎么改变答案？',
  ),
  baseline: t(
    'Show a model “Paris → France” and “Lima → Peru” before “Rome →”. Those pairs specify which relation to complete. Fine-tuning would take optimizer steps. In-context learning makes the examples part of the sequence the model reads for this prediction.',
    '在“罗马 →”前先给出“巴黎 → 法国”和“利马 → 秘鲁”。这两对词规定了该补全哪种关系。微调会让优化器更新参数。上下文学习把这些示例直接放进本次预测要读的序列。',
  ),
  mechanism: t(
    'A pretrained autoregressive model conditions on a demonstration prefix D, the new question q and earlier answer tokens. For candidate y, multiply conditional probabilities in order, or add their logs. A demonstration changes the conditional distribution at every step. This scoring illustration fixes the spelling and length convention. Generation in the paper depends on the task.',
    '预训练的自回归模型以示例前缀 D、新问题 q 和答案已有词元为条件。对候选答案 y，按顺序乘各步条件概率，也可以加对数。示例能改变每一步的条件分布。这里演示评分时固定拼写和长度口径，论文的生成方式则随任务而变。',
  ),
  formula: String.raw`\log p_\theta(y\mid D,q)=\sum_{t=1}^{m}\log p_\theta(y_t\mid D,q,y_{<t})`,
  walk: t(
    'Candidate A starts with probability 0.5 and continues with conditional probability 0.4. Its joint probability is 0.20. Candidate B starts with a different token at 0.3 and continues at 0.8, giving 0.24. A greedy choice of the first token would miss B. Raise A’s first probability to 0.65 and it wins with 0.26.',
    '两词元候选 A 首步概率为 0.5，给定首词元后次步为 0.4，联合概率是 0.20。B 从另一个词元开始，两步概率为 0.3 和 0.8，乘得 0.24。只贪心选首步概率最大的词元会错过 B。若把 A 的首步概率提到 0.65，它就以 0.26 胜出。',
  ),
  experiment: t(
    'Table 3.3 compares the same 175-billion-parameter GPT-3 on question answering without a retrieval system. The authors distinguish zero, one and several examples. They specify the TriviaQA wiki test server for the few-shot entry. Table 3.8 uses 32 demonstrations per SuperGLUE task at test time with no gradient update. Its composite score mixes task metrics.',
    '表 3.3 用同一个 1,750 亿参数的 GPT-3 做无检索问答，分别给零个、一个和多个示例。作者特别说明 TriviaQA 少样本结果来自 wiki 测试服务器。表 3.8 的 SuperGLUE 测试每项给 32 个示例，不更新梯度。综合分混合了不同任务指标。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What did extra examples buy on TriviaQA?', '多给例子，TriviaQA 有何变化？'),
    metric: t('Answer accuracy', '答案准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Zero', '零样本'), 64.3],
      [t('One', '单样本'), 68.0],
      [t('Few', '少样本'), 71.2],
    ],
    pair: [0, 2],
    at: t('Table 3.3, GPT-3 rows and TriviaQA column', '表 3.3 的 GPT-3 各行，TriviaQA 列'),
  },
  interpretation: t(
    'The spread is 6.9 percentage points. The 71.8 on SuperGLUE is a different score. On that test GPT-3 clears fine-tuned BERT-Large at 69.0 but trails the reported best of 89.0.',
    '两端相差 6.9 个百分点。SuperGLUE 的 71.8 是另一种分数。在那项测试里，GPT-3 超过了微调后的 BERT-Large 的 69.0，仍低于当时列出的最高分 89.0。',
  ),
  caveat: t(
    'Examples also consume context and can reveal answer format. Their effect alone cannot separate task learning, pattern completion and recall of overlapping training text. The paper checks for benchmark contamination.',
    '示例也会占用上下文、透露答案格式。只凭分数变化，难以区分学会任务、补全模式和回忆训练中的重叠文本。论文另查了基准污染。',
  ),
  next: {
    title: 'Measuring Massive Multitask Language Understanding',
    url: 'https://arxiv.org/pdf/2009.03300v1',
    guide: 'measuring-massive-multitask-language-understanding',
    where: t('MMLU, Section 4 and Table 1', 'MMLU 第 4 节与表 1'),
    lesson: t(
      'MMLU holds the answer format to four letters and examines accuracy by subject. Contrast that choice with generating the wording of a trivia answer.',
      'MMLU 把答案限制为四个字母，按学科看准确率。可与需要生成具体答案文字的知识问答对照。',
    ),
  },
  checks: [
    [
      t('Does one-shot mean one gradient step?', '单样本意味着更新一次梯度吗？'),
      t(
        'It counts demonstrations in the prompt. The pretrained weights remain fixed.',
        '数的是提示中的示例，预训练权重保持不变。',
      ),
    ],
    [
      t('Why do longer candidates need a scoring convention?', '较长候选为什么需要约定评分办法？'),
      t(
        'Each additional conditional probability is at most 1. A raw product can only stay flat or fall as the same prefix grows. Length normalization changes the ranking rule.',
        '每多乘一个条件概率，因子至多为 1。同一前缀越续越长，直接相乘只会持平或变小。长度归一化会改变排序规则。',
      ),
    ],
  ],
  locations: t(
    'Section 1, Tables 3.3 and 3.8, Sections 4–5 on overlap and limits.',
    '第 1 节，表 3.3、3.8，第 4–5 节的数据重叠与局限。',
  ),
  model: trace(
    'experiment',
    t('Can a better opening still lose?', '开头概率更大，整句仍会输吗？'),
    t('A, first probability', 'A 首步概率'),
    t(
      'Toy sequence scores. Candidate A has a variable first probability and then 0.4. B has factors 0.3 and 0.8. Compare just these two fixed-length paths.',
      '教学算例。候选 A 首步可调，次步为 0.4。B 的两项为 0.3 和 0.8。只比较这两条等长路径。',
    ),
    4,
    [0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7],
    {
      label: t('A joint score', 'A 联合分数'),
      tex: String.raw`@x\times0.4`,
      compute: (x) => x * 0.4,
    },
    {
      label: t('B joint score', 'B 联合分数'),
      tex: String.raw`0.3\times0.8`,
      compute: (_x, _a) => 0.3 * 0.8,
    },
    { label: t('A minus B', 'A 减 B'), tex: String.raw`@a-@b`, compute: (_x, a, b) => a - b },
  ),
} satisfies Review;
