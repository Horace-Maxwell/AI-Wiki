import { t, type Review } from './review';

export default {
  id: 'lora-low-rank-adaptation-large',
  edition: 'arXiv 2106.09685v2',
  question: t(
    'How can a tiny file change a model that still needs hundreds of gigabytes?',
    '模型仍要占几百 GB，一个小文件怎么就能改变它？',
  ),
  baseline: t(
    'Suppose you want a translator and a summarizer. Saving two complete sets of tuned weights repeats a lot of information. A smaller file could describe just the change. But a difference between two big matrices is still a big matrix.',
    '你想要一个翻译模型和一个摘要模型。各存一套微调后的权重，许多信息就存了两遍。只保存改动听起来很省，可两张大矩阵相减，得到的还是一张大矩阵。',
  ),
  mechanism: t(
    'Freeze the original matrix W. Send the input x through a narrow side path. A reads r numbers from x, then B expands them to the output width. Even with millions of entries, the correction can only point along combinations of the r columns of B. The factor α/r sets its size.',
    '固定原来的矩阵 W，给输入 x 另开一条窄路。A 从 x 读出 r 个数，B 再把它们展开到输出宽度。即使改动覆盖上百万个元素，输出的改变量也只能由 B 的 r 个列向量组合出来。α/r 控制改动幅度。',
  ),
  formula: String.raw`y=Wx+\frac{\alpha}{r}B(Ax),\quad \operatorname{rank}(BA)\le r`,
  walk: t(
    'Let W be 4 × 4, A = [1, −1, 0, 0] and B = [2, 0, 1, 0]ᵀ. Set α = r = 1. For x = [3, 1, 5, 4]ᵀ, the side path reads 2 and adds [4, 0, 2, 0]ᵀ. That uses 8 trainable numbers in place of 16. For a square matrix of width d, count dr + rd against d².',
    '设 W 为 4 × 4，A = [1, −1, 0, 0]，B = [2, 0, 1, 0]ᵀ，取 α = r = 1。输入 x = [3, 1, 5, 4]ᵀ 时，窄路读出 2，给输出加上 [4, 0, 2, 0]ᵀ。只需训练 8 个数，全量训练要 16 个。换成宽度为 d 的方阵，就比较 dr + rd 和 d²。',
  ),
  experiment: t(
    'Table 4 uses GPT-3 with 175 billion parameters. The authors ran their experiments on Tesla V100 GPUs. In the matched MultiNLI validation split, examples come from familiar genres. The model must decide whether a premise supports, contradicts or leaves a second sentence undecided. The row labels below count the weights being trained.',
    '表 4 使用 1,750 亿参数的 GPT-3。作者在 Tesla V100 上做实验。MultiNLI 的匹配验证集取材于训练时见过的文体。模型读完前提，要判断它能推出第二句话、与之矛盾，还是无法判断。下图行名中的数字指参与训练的参数量。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What changed on sentence pairs?', '判断句子关系，改动多少参数才够？'),
    metric: t('MNLI-m validation accuracy', 'MNLI-m 验证准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Full 175B', '全量 1750 亿'), 89.5],
      [t('BitFit 14.2M', 'BitFit 1420 万'), 91.0],
      [t('LoRA 4.7M', 'LoRA 470 万'), 91.7],
      [t('LoRA 37.7M', 'LoRA 3770 万'), 91.6],
    ],
    pair: [0, 2],
    at: t(
      'Table 4, GPT-3. Parameter counts are rounded. The authors estimate typical variation across seeds around 0.1 points on MNLI-m.',
      '表 4，GPT-3。参数量取近似值。作者估计更换随机种子时，MNLI-m 的典型波动约为 0.1 个百分点。',
    ),
  },
  interpretation: t(
    'The smaller LoRA row gains 1.8 points over full tuning here. Now change the question to translating text into SQL. On WikiSQL that same row gets 73.4%, just below 73.8% for full tuning. The bigger LoRA row gets 74.0%. Choose the task before choosing the winner.',
    '在这项任务上，小号 LoRA 比全量微调高 1.8 个百分点。换成把文字转为 SQL 呢？同一行在 WikiSQL 上拿到 73.4%，略低于全量微调的 73.8%，大号 LoRA 则为 74.0%。任务一换，名次也会变。',
  ),
  caveat: t(
    'Keep two budgets separate. The roughly 35 MB example in §4.2 covers a rank-4 change to query and value projections. It still needs the roughly 350 GB base. It describes storage for one task and does not specify the 4.7M row above. Merging the change into W simplifies inference but ties that copy to one task.',
    '要分开算两笔账。第 4.2 节里约 35 MB 的例子用秩 4 改动查询和值投影，部署时仍需要约 350 GB 的底座。这个数字描述单个任务的存储开销，不能直接套在上面的 470 万参数那一行。把改动合入 W 能简化推理，但这份权重就绑定了一个任务。',
  ),
  next: {
    title: 'QLoRA: Efficient Finetuning of Quantized LLMs',
    url: 'https://arxiv.org/pdf/2305.14314v1',
    where: t('Dettmers et al., 2023, §3', 'Dettmers 等，2023 年，第 3 节'),
    lesson: t(
      'What if even the frozen matrix will not fit? QLoRA stores the base in 4 bits and dequantizes blocks for computation while learning the low-rank path. Storage precision and multiplication precision can differ.',
      '如果连冻结的矩阵也装不下呢？QLoRA 用 4 位存放底座，计算时将数据块反量化，同时训练低秩支路。存储精度和乘法精度可以不同。',
    ),
  },
  checks: [
    [
      t(
        'Why initialize B to zero but give A random entries?',
        '为什么让 B 从零开始，却随机初始化 A？',
      ),
      t(
        'The initial correction is zero. With an upstream gradient g, the gradient for B is proportional to g(Ax)ᵀ and can be nonzero. If both matrices start at zero, both data gradients vanish.',
        '开始时改动为零。设上游梯度为 g，B 的梯度正比于 g(Ax)ᵀ，有机会非零。若两个矩阵都从零开始，数据给两者的梯度都会消失。',
      ),
    ],
    [
      t(
        'For d = 1,024 and r = 8, what fraction of a square layer do you train?',
        'd = 1,024、r = 8 时，训练的参数量相当于原方阵的几分之几？',
      ),
      t(
        '2dr/d² = 16/1,024 = 1/64. Activations, the frozen weights and optimizer state have separate costs.',
        '2dr/d² = 16/1,024 = 1/64。激活、冻结权重和优化器状态还要另计。',
      ),
    ],
  ],
  locations: t(
    'Figure 1, §4.1 and Eq. 3 for the side path. §4.2 and footnote 4 for storage. §5 and Table 4 with its caption for hardware and both tasks.',
    '图 1、第 4.1 节与式 3 说明支路。第 4.2 节和脚注 4 说明存储。硬件和两项任务见第 5 节及表 4 和表注。',
  ),
} satisfies Review;
