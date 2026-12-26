import { t, type Review } from './review';

export default {
  id: 'training-compute-optimal-large-language',
  edition: 'arXiv 2203.15556v1',
  question: t(
    'You get four times the compute. Should you buy a model four times as big?',
    '训练算力预算翻了两番，模型也该做成四倍大吗？',
  ),
  baseline: t(
    'A larger model can learn more patterns. Spend the same training budget on it and each parameter gets fewer examples. To find a good trade, the authors ask which model reaches the lowest loss for each fixed amount of arithmetic.',
    '模型更大，能容纳的模式更多。训练预算不动，每个参数能见到的例子却少了。怎么取舍？作者固定运算量，找出损失最低的模型，再换几档预算重复比较。',
  ),
  mechanism: t(
    'Let N count parameters, D count training tokens and C count floating-point operations. A rough dense model budget counts a multiply and an add per weight per token, then about twice that work for backpropagation. The fitted exponents a and b say how fast each ingredient grows with C.',
    '设 N 为参数量，D 为训练词元数，C 为浮点运算量。粗算稠密模型，每个词元用到一个权重时算一次乘法和一次加法，反向传播再花约两倍的运算。拟合出的指数 a 和 b 描述 N 和 D 各自随 C 增长多快。',
  ),
  formula: String.raw`C\approx 6ND,\quad N_\star\propto C^a,\quad D_\star\propto C^b`,
  walk: t(
    'Start at a billion parameters and 20 billion tokens. The estimate is 6 × 10⁹ × 2 × 10¹⁰ = 1.2 × 10²⁰ operations. Quadruple just N, or double both N and D. Each costs about 4.8 × 10²⁰. Only the second preserves 20 tokens per parameter. With a = b = 0.5, the square root of four gives that factor of two.',
    '先取 10 亿参数和 200 亿词元，运算量约为 6 × 10⁹ × 2 × 10¹⁰ = 1.2 × 10²⁰。只把 N 变成四倍，或者把 N 和 D 各翻一倍，运算量都会变成约 4.8 × 10²⁰。只有后者维持每个参数 20 个词元。取 a = b = 0.5 时，四开平方正好等于二。',
  ),
  experiment: t(
    'The authors trained over 400 models on TPU v3 and v4 hardware, fitting the best points along training curves, comparing equal-compute runs and fitting a loss function. Table 2 gives (a, b) as (0.50, 0.50), (0.49, 0.51) and (0.46, 0.54). They then trained Chinchilla with 70 billion parameters and 1.4 trillion tokens on roughly the budget of the 280-billion-parameter Gopher.',
    '作者用 TPU v3 和 v4 训练了 400 多个模型，分别沿训练曲线找最优点、对照等计算量的实验、拟合损失函数。表 2 三组 (a, b) 依次为 (0.50, 0.50)、(0.49, 0.51) 和 (0.46, 0.54)。随后他们拿与 2,800 亿参数 Gopher 大致相当的预算，用 1.4 万亿词元训练了 700 亿参数的 Chinchilla。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Five worked examples before the exam', '考前先看五道示例'),
    metric: t('MMLU average accuracy', 'MMLU 平均准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('GPT-3', 'GPT-3'), 43.9],
      [t('Gopher', 'Gopher'), 60.0],
      [t('Chinchilla', 'Chinchilla'), 67.6],
    ],
    pair: [1, 2],
    at: t(
      'Table 6, 5-shot MMLU. Only Gopher and Chinchilla form the authors’ similar-budget comparison. GPT-3 is context.',
      '表 6，MMLU 五样本提示。作者在相近预算下比较的是 Gopher 和 Chinchilla。GPT-3 供参考。',
    ),
  },
  interpretation: t(
    'Table 6 and §4.2.2 put Chinchilla 7.6 percentage points above Gopher on this 57-subject test. The abstract of v1 says 67.5% for Chinchilla, one tenth below the results section. The chart uses the table so you can check both numbers in the same place.',
    '按表 6 和第 4.2.2 节，Chinchilla 在这项覆盖 57 个科目的测试里领先 Gopher 7.6 个百分点。第一版摘要写的是 67.5%，比结果部分低 0.1 个百分点。图上采用同一张表的数据，便于逐项核对。',
  ),
  caveat: t(
    'The large run tests one allocation. The optimizer also changes from Adam to AdamW. Even a convincing head-to-head win cannot isolate the exact best ratio. The 6ND shortcut also leaves out details such as attention costs that grow with the context length.',
    '大规模实验只试了这一种新分配，优化器也从 Adam 换成了 AdamW。即使这次对照胜出，也很难据此确定唯一的最优配比。6ND 还是个近似，忽略了随上下文变长而增加的注意力开销等细节。',
  ),
  next: {
    title: 'LLaMA: Open and Efficient Foundation Language Models',
    url: 'https://arxiv.org/pdf/2302.13971v1',
    where: t('Touvron et al., 2023, Introduction', 'Touvron 等，2023 年，引言'),
    lesson: t(
      'Imagine serving the model millions of times. A smaller network trained for longer may cost more up front and less for every answer. The deployment workload changes which budget to optimize.',
      '想象模型上线后要回答几百万次。把小网络多训练一阵，前期花费或许更高，每次回答却可能更便宜。部署后的调用量会改变你该优化哪一笔预算。',
    ),
  },
  checks: [
    [
      t(
        'At fixed C, if N doubles, what happens to D in the shortcut?',
        '按近似式，固定 C，把 N 翻倍，D 怎么变？',
      ),
      t(
        'D halves, so D/N falls to one quarter. Doubling both needs four times the compute.',
        'D 减半，D/N 降到原来的四分之一。二者同时翻倍需要四倍算力预算。',
      ),
    ],
    [
      t('Where does the number 20 come from in this run?', '这次实验里的 20 从哪来？'),
      t(
        'Divide 1.4 trillion tokens by 70 billion parameters. The exponents control growth rates. They alone do not give you 20.',
        '用 1.4 万亿个词元除以 700 亿个参数。指数只决定增长速度，光靠指数算不出 20。',
      ),
    ],
  ],
  locations: t(
    '§3 and Table 2 for fits, Table 3 for illustrative budgets, §4.1 for training changes, abstract and Table 6 for the score discrepancy, §5 for limits.',
    '拟合见第 3 节和表 2，预算示例见表 3，训练改动见第 4.1 节，分数差异对照摘要与表 6，局限见第 5 节。',
  ),
} satisfies Review;
