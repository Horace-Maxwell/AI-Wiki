import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'distilling-knowledge-neural-network',
  edition: 'arXiv 1503.02531v1',
  question: t(
    'What is there to learn from a teacher’s second choice?',
    '老师的第二选择里有什么值得学？',
  ),
  baseline: t(
    'A label says that a picture shows a 3. A good model may also indicate that the shape resembles an 8 more than a 1. A student trained only against the correct label never sees how the teacher ranked those alternatives. Distillation transfers some of that structure.',
    '标签只说图片里是 3。好模型还可能指出它的形状比起 1 更像 8。只学正确标签的学生看不到教师怎么排列其他选项。蒸馏将部分这种结构传给学生。',
  ),
  mechanism: t(
    'Divide logits z by temperature T before softmax. Increasing T flattens the distribution, making small alternatives easier to inspect. Train the student distribution p against the teacher q at the same temperature, alongside a hard-label loss at temperature one. In a conventional weighted form the T squared factor offsets the approximate shrinking of soft-target gradients at high temperature.',
    '先把分数 z 除以温度 T 再做 softmax。提高 T 会使分布变平，便于看清小概率备选。用相同温度的教师 q 训练学生分布 p，同时在温度一使用硬标签损失。常见的加权写法中，T 的平方因子抵消高温下软目标梯度近似缩小的趋势。',
  ),
  formula: String.raw`\begin{aligned}p_i(T)&=\frac{\exp(z_i/T)}{\sum_j\exp(z_j/T)}\\H(q,p)&=-\sum_i q_i\log p_i\\L&=(1-\alpha)H(y,p(1))+\alpha T^2H(q(T),p(T))\end{aligned}`,
  walk: t(
    'Use teacher logits 4, 2 and 0. At T = 1 the runner-up gets about 0.117 probability. At T = 2 it gets about 0.245. The highest score still wins. The student now receives more signal about the relative standing of the alternatives.',
    '教师分数取 4、2、0。T = 1 时第二名概率约 0.117。T = 2 时约为 0.245。最高分仍然胜出。学生能接收到更多关于备选相对位置的信号。',
  ),
  experiment: t(
    'On MNIST the small network makes 146 test mistakes without regularization and 74 when also matching the large model’s targets at T = 20. The teacher makes 67. The speech recognition experiment in Table 1 instead compares frame accuracy and word error rate.',
    '在 MNIST 上，小网络不加正则时测试错 146 次，另学大模型在 T = 20 的软目标后错 74 次。教师错 67 次。表 1 的语音识别实验则比较帧准确率与词错误率。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How close does one student come to ten teachers?', '一个学生离十模型集成有多近？'),
    metric: t('Speech test frame accuracy', '语音测试帧准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Baseline', '基线'), 58.9],
      [t('10-model ensemble', '十模型集成'), 61.1],
      [t('Distilled model', '蒸馏模型'), 60.8],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, speech frame accuracy, one distilled model versus the ensemble',
      '表 1，语音帧准确率，单个蒸馏模型与集成比较',
    ),
  },
  interpretation: t(
    'The student gains 1.9 percentage points over baseline and trails the ensemble by 0.3. Word error rate moves only from 10.9% to 10.7%. The downstream decoding metric does not follow frame accuracy point for point.',
    '学生比基线高 1.9 个百分点，比集成低 0.3 个点。词错误率只从 10.9% 降至 10.7%。下游解码指标与帧准确率的变化幅度不同。',
  ),
  caveat: t(
    'The student can inherit teacher errors. Table 5’s 3% speech-data result concerns the data used to train a new model. The soft targets already carry information from previous training. Count the teacher’s cost when assessing data efficiency.',
    '学生可能继承教师错误。表 5 的 3% 语音数据结果指训练新模型使用的数据。软目标本身已经携带早先训练的信息。衡量数据效率时应计入教师成本。',
  ),
  next: {
    title: 'Dropout: A Simple Way to Prevent Neural Networks from Overfitting',
    url: 'https://jmlr.org/papers/volume15/srivastava14a/srivastava14a.pdf',
    guide: 'dropout',
    where: t('Dropout, the scaled test network in Figure 2', '随机失活，图 2 中的测试时缩放网络'),
    lesson: t(
      'Both approaches seek inexpensive inference from many predictions. Dropout shares parameters during training. Distillation gives the student a separate optimization problem on teacher outputs.',
      '两者都希望把众多预测转成低成本推理。随机失活在训练中共享参数。蒸馏则用教师输出为学生另设优化问题。',
    ),
  },
  checks: [
    [
      t(
        'Does higher temperature always increase the probability of every wrong class?',
        '温度越高，每个错误类别的概率都会上升吗？',
      ),
      t(
        'No. Very high temperatures approach a uniform distribution. A wrong class already above the uniform share can lose mass.',
        '不会。极高温度会趋向均匀分布。原来占比高于均匀水平的错误类别可能失去概率质量。',
      ),
    ],
    [
      t(
        'Does raising temperature change the largest logit’s identity?',
        '提高温度会改变最高分属于哪一类吗？',
      ),
      t(
        'Dividing by the same positive number preserves order. The probabilities change while the ranking stays fixed.',
        '除以同一个正数保留次序。概率会变，排名不变。',
      ),
    ],
  ],
  locations: t(
    'Section 2 on temperature and gradients, Section 3 on MNIST, Tables 1 and 5.',
    '第 2 节的温度与梯度、第 3 节的 MNIST、表 1 与表 5。',
  ),
  model: trace(
    'experiment',
    t('How visible is the runner-up to the student?', '学生能多清楚地看到第二名？'),
    t('Temperature T', '温度 T'),
    t(
      'Teacher logits are 4, 2 and 0. Divide all exponentials by the middle one. The three relative weights are exp(2/T), 1 and exp(−2/T).',
      '教师分数为 4、2、0。各指数项同除以中间项，三个相对权重为 exp(2/T)、1 与 exp(−2/T)。',
    ),
    4,
    [0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 8.0, 10.0, 20.0],
    { label: t('Scaled gap', '缩放分差'), tex: String.raw`2/@x`, compute: (x) => 2 / x },
    {
      label: t('Relative total', '相对总权重'),
      tex: String.raw`e^{@a}+1+e^{-@a}`,
      compute: (_x, a) => Math.exp(a) + 1 + Math.exp(-a),
    },
    {
      label: t('Second probability', '第二名概率'),
      tex: String.raw`1/@b`,
      compute: (_x, _a, b) => 1 / b,
    },
  ),
} satisfies Review;
