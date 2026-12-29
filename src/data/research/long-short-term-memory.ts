import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'long-short-term-memory',
  edition: 'Neural Computation 1997',
  fullText: 'https://deeplearning.cs.cmu.edu/S23/document/readings/LSTM.pdf',
  question: t(
    'How can a network keep a clue alive through a hundred distractions?',
    '隔着一百步干扰，网络怎样保住一条线索？',
  ),
  baseline: t(
    'Imagine reading a colored marker and reporting it only when a bell rings much later. A recurrent network must retain the clue and also send a training signal back to where the clue arrived. Multiplying a slightly shrinking derivative many times can erase that signal.',
    '先读到一个颜色标记，很久以后铃响时才报告颜色。循环网络既要保留线索，也要将训练信号送回最初读到线索的位置。一个略小于一的导数连乘多次，可能抹掉信号。',
  ),
  mechanism: t(
    'The original LSTM gives a memory cell an additive state with a fixed unit self-connection. An input gate i controls writing a candidate g and an output gate o controls exposure through h. Follow only the direct state path while holding the write contributions fixed. Its derivative is one. The familiar learned forget gate is absent from this original rule.',
    '初代 LSTM 让记忆单元以加法更新状态，自连接权重固定为一。输入门 i 控制候选值 g 的写入，输出门 o 控制通过 h 读出的量。先固定各次写入，只沿状态直连通路看，导数为一。这个原始规则还没有后来常见的可学习遗忘门。',
  ),
  formula: String.raw`\begin{aligned}s_t&=s_{t-1}+i_tg_t,\quad y_t=o_t h(s_t)\\\left.\frac{\partial s_t}{\partial s_{t-1}}\right|_{\rm direct}&=1\\\frac{\partial u_T}{\partial u_0}&=a^T\quad\text{for }u_t=au_{t-1}\end{aligned}`,
  walk: t(
    'With no further writes, a stored value of 0.6 stays at 0.6 even when the output gate hides it. A simple linear recurrence with a = 0.95 retains only about 0.00592 of the original derivative over 100 steps. The direct LSTM path keeps a factor of 1.',
    '若不再写入，存入的 0.6 保持为 0.6，即使输出门暂时遮住它。普通线性循环取 a = 0.95，经过 100 步，导数只剩起初的约 0.00592。LSTM 直连路径的因子仍是 1。',
  ),
  experiment: t(
    'Table 2 reports task 2a with a delay of 100. LSTM succeeds in all reported trials and averages 5,040 training sequences until success. The CH baseline succeeds in 33% and lists 32,400 sequences. Table 7 separately tests adding marked numbers over long sequences.',
    '表 2 的任务 2a 设延迟为 100。LSTM 在所报试验中全部成功，平均要看 5,040 个训练序列。CH 基线成功率为 33%，列出 32,400 个序列。表 7 另测在长序列中把标出的数字相加。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Who learns across the long delay?', '谁能跨过这段长延迟学会任务？'),
    metric: t('Successful trials', '成功试验比例'),
    unit: '%',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('RTRL', 'RTRL'), 0.0],
      [t('BPTT', 'BPTT'), 0.0],
      [t('CH', 'CH'), 33.0],
      [t('LSTM', 'LSTM'), 100.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 2, task 2a, delay 100 only. Learning rates and weight counts differ.',
      '表 2，任务 2a，只取延迟 100。学习率与权重数不同。',
    ),
  },
  interpretation: t(
    'In this experiment backpropagation through time (BPTT) and real-time recurrent learning (RTRL) did not meet the success criterion. This is a count of successful training runs. It says nothing directly about the fraction of individual tokens predicted correctly.',
    '这里时间反向传播（BPTT）与实时循环学习（RTRL）未达到成功标准。统计的是学会任务的训练轮次占比，不能直接当作单个词元的预测准确率。',
  ),
  caveat: t(
    'A direct derivative of one does not guarantee every parameter gradient survives. Gates can saturate, writes can interfere and the original update uses truncated dependencies. The benchmarks are deliberately constructed sequence tasks.',
    '一条直连导数为一无法保证所有参数梯度都保留。门会饱和，写入会相互干扰，原始更新还截断了部分依赖。基准是特意构造的序列任务。',
  ),
  next: {
    title: 'On the difficulty of training recurrent neural networks',
    url: 'https://proceedings.mlr.press/v28/pascanu13.pdf',
    guide: 'difficulty-training-recurrent-neural-networks',
    where: t(
      'On the Difficulty of Training Recurrent Neural Networks, Jacobian products and Table 1',
      '《训练循环神经网络的困难》中的雅可比连乘与表 1',
    ),
    lesson: t(
      'Compare altering the state path with clipping an already computed gradient. A norm cap controls a large update but cannot amplify a signal that has faded to zero.',
      '比较修改状态通路与裁剪已算出的梯度。范数上限能控制过大更新，却不能放大已衰减到零的信号。',
    ),
  },
  checks: [
    [
      t(
        'Can a closed output gate hide a memory without deleting it?',
        '关闭输出门能否隐藏记忆而不删掉它？',
      ),
      t(
        'Yes. It scales the exposed output. If the write term is also zero the internal additive state persists.',
        '可以。它缩放外部读出。如果写入项也为零，内部加法状态就保持。',
      ),
    ],
    [
      t('What changes if a is slightly larger than one?', '若 a 略大于一，会发生什么？'),
      t(
        'Repeated multiplication grows exponentially in the scalar example. Preserving information and avoiding explosion are related constraints.',
        '在标量例子中，重复相乘会指数增长。保留信息与避免爆炸是相关的约束。',
      ),
    ],
  ],
  locations: t(
    'Constant error discussion and memory cells in Sections 3–4, Tables 2 and 7, Section 6.1.',
    '第 3–4 节的恒定误差讨论与记忆单元、表 2 和表 7、第 6.1 节。',
  ),
  model: trace(
    'experiment',
    t('How much of a gradient survives 100 steps?', '100 步后梯度还剩多少？'),
    t('Per-step multiplier', '每步乘数'),
    t(
      'Track a scalar self-connection with no other paths. Compose two 50-step segments. The value 1 models the original cell’s direct connection.',
      '跟踪没有其他通路的标量自连接。将两段 50 步接起来。取 1 模拟原始单元的直连。',
    ),
    3,
    [0.9, 0.92, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.0, 1.01, 1.02],
    { label: t('After 10 steps', '10 步后'), tex: String.raw`@x^{10}`, compute: (x) => x ** 10 },
    { label: t('After 50 steps', '50 步后'), tex: String.raw`@a^5`, compute: (_x, a) => a ** 5 },
    {
      label: t('After 100 steps', '100 步后'),
      tex: String.raw`@b^2`,
      compute: (_x, _a, b) => b ** 2,
    },
  ),
} satisfies Review;
