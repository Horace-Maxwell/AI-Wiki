import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'scaling-laws-neural-language-models',
  edition: 'arXiv 2001.08361v1',
  question: t(
    'If training compute grows tenfold, how much should the model grow?',
    '训练算力预算翻十倍，模型该长多大？',
  ),
  baseline: t(
    'Use twice as many weights on the same text, or read twice as much with the same network? A loss measured after one fixed training schedule cannot answer that question. Kaplan and colleagues follow the lowest loss attainable across many training curves at each budget.',
    '同一批文本用两倍权重去学，还是同一个网络多读一倍文本？只看固定训练日程结束时的损失，分不清哪种更合算。Kaplan 等人在每档预算下寻找多条训练曲线中能达到的最低损失。',
  ),
  mechanism: t(
    'Let N count parameters outside embeddings and D count tokens. A dense forward and backward pass costs roughly 6ND floating-point operations over the run. Separately, with other resources plentiful, the fitted test loss scales as N to the power −0.076 or D to −0.095. The compute-efficient frontier adjusts for batch size. Its fitted allocation assigns exponents 0.73 and 0.27 to N and processed tokens.',
    'N 是不含嵌入的参数量，D 是词元数。稠密网络整次训练的前向和反向约需 6ND 次浮点运算。在其他资源充足时，单独拟合的测试损失分别与 N 的 −0.076 次方、D 的 −0.095 次方成正比。计算效率前沿还校正了批量大小，拟合后给 N 和处理词元数的指数分别为 0.73 和 0.27。',
  ),
  formula: String.raw`\begin{aligned}C&\approx 6ND\\ N_{\rm opt}&\propto C_{\rm min}^{0.73}\\D_{\rm opt}&\propto C_{\rm min}^{0.27}\end{aligned}`,
  walk: t(
    'Compare two budgets by division. The unknown constant cancels. A factor of 10 gives 10^0.73 ≈ 5.37 times the parameters and 10^0.27 ≈ 1.86 times the tokens. Their product is 10 because the exponents add to 1. They describe growth rates, not percentages of a bill.',
    '把两档预算相除，未知常数消去。预算变为 10 倍，参数变为 10^0.73 ≈ 5.37 倍，词元变为 10^0.27 ≈ 1.86 倍。两项相乘是 10，因为指数之和为 1。它们描述增长速度，不能当成账单的百分比。',
  ),
  experiment: t(
    'The study trains autoregressive Transformers on WebText2 and reserves about 660 million tokens for testing. It measures mean next-token cross-entropy in nats over contexts of 1,024 tokens. Figure 14 uses estimated efficient compute. Its horizontal axis accounts for the batch-size correction. No GPU price enters the fit.',
    '研究在 WebText2 上训练自回归 Transformer，留出约 6.6 亿词元测试。在 1,024 个词元的上下文中，按自然对数计算下一词元的平均交叉熵。图 14 横轴为校正批量后的有效计算量，拟合里没有 GPU 价格。',
  ),
  comparison: {
    kind: 'example',
    title: t('How does the fitted model size change?', '拟合给出怎样的模型规模？'),
    metric: t('Parameter multiplier', '参数倍数'),
    unit: '×',
    precision: 3,
    direction: 'neutral',
    rows: [
      [t('1× compute', '1 倍计算量'), 1.0],
      [t('2× compute', '2 倍计算量'), 1.659],
      [t('4× compute', '4 倍计算量'), 2.751],
      [t('10× compute', '10 倍计算量'), 5.37],
    ],
    pair: [0, 3],
    at: t('Figure 14 exponent applied to relative budgets', '用图 14 的指数计算相对预算'),
  },
  interpretation: t(
    'The chart evaluates a fit. The separate overfitting observation in Section 1.1 asks how much data offsets an eightfold increase in size. Its roughly fivefold answer holds a different quantity fixed.',
    '图表是拟合式的计算结果。第 1.1 节另问，模型扩大八倍，需要多少数据来抑制过拟合？约五倍的回答固定了另一种条件。',
  ),
  caveat: t(
    'A smooth loss curve need not predict factual accuracy. Extrapolation also depends on data repetition, the optimizer schedule and the range of model sizes explored.',
    '平滑的损失曲线未必预测事实准确率。外推还依赖数据重复、优化器日程和测过的模型规模。',
  ),
  next: {
    title: 'Training Compute-Optimal Large Language Models',
    url: 'https://arxiv.org/pdf/2203.15556v1',
    guide: 'training-compute-optimal-large-language',
    where: t('Chinchilla, Figures 1–3 and Table 2', 'Chinchilla，图 1–3、表 2'),
    lesson: t(
      'Hoffmann and colleagues refit using several approaches. The first two give parameter exponents of 0.50 and 0.49. Repeat the budget calculation with 0.50 and watch the two growth factors meet.',
      'Hoffmann 等人换了几种办法重新拟合。前两种给出的参数指数是 0.50 和 0.49。换成 0.50 重算，会发现两个增长倍数相等。',
    ),
  },
  checks: [
    [
      t('What if both quantities double?', '参数量与词元数同时翻倍呢？'),
      t(
        'The dense estimate rises fourfold. The constant 6 cancels in the ratio.',
        '稠密估算增加到四倍。求比值时常数 6 消去。',
      ),
    ],
    [
      t('Does 0.73 predict the loss drop?', '0.73 能预测损失降幅吗？'),
      t(
        'It predicts the change in parameter count along a frontier. Loss has its own fitted exponent and assumptions.',
        '它预测沿前沿移动时参数量的变化。损失另有拟合指数和适用条件。',
      ),
    ],
  ],
  locations: t(
    'Sections 1.1 and 2, Equations 1.1–1.3, Figures 13–14 and Appendix C.',
    '第 1.1、2 节，公式 1.1–1.3，图 13–14，附录 C。',
  ),
  model: trace(
    'experiment',
    t('How would you spend more compute?', '多出来的计算量怎样分？'),
    t('Compute multiplier', '计算量倍数'),
    t(
      'Normalize the starting budget, model size and token count to 1. Follow the fitted powers, then multiply the two growth factors.',
      '起点预算、模型规模、词元数都设为 1。分别按拟合幂次增长，再把两个倍数相乘。',
    ),
    4,
    [1.0, 2.0, 4.0, 8.0, 10.0, 16.0, 32.0, 64.0, 100.0],
    {
      label: t('Parameter factor', '参数倍数'),
      tex: String.raw`@x^{0.73}`,
      compute: (x) => x ** 0.73,
    },
    {
      label: t('Token factor', '词元倍数'),
      tex: String.raw`@x^{0.27}`,
      compute: (x, _a) => x ** 0.27,
    },
    {
      label: t('Reconstructed budget', '还原预算'),
      tex: String.raw`@a\cdot @b`,
      compute: (_x, a, b) => a * b,
    },
  ),
} satisfies Review;
