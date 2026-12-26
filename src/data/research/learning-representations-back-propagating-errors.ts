import { t, type Review } from './review';

export default {
  id: 'learning-representations-back-propagating-errors',
  edition: 'Nature 323, 533–536 (1986)',
  fullText: 'https://www.cs.toronto.edu/~hinton/absps/naturebp.pdf',
  question: t('Who gives a hidden neuron its target?', '隐藏神经元的标准答案从哪里来？'),
  baseline: t(
    'Suppose the label says whether a string of bits reads the same backwards. A single linear score cannot do it. Hold the middle bits fixed and symmetric. The endpoints 00 and 11 must both pass, while 01 and 10 must both fail. Both pairs have the same midpoint. No straight boundary can put their midpoints on opposite sides.',
    '假设任务是判断一串二进制数字正读倒读是否相同。单个线性分数做不到。先固定一段对称的中间部分。两端为 00 和 11 时都应通过，为 01 和 10 时都应失败。两组点连线的中点恰好重合，直线无法把同一个中点分到两侧。',
  ),
  mechanism: t(
    'The teacher supplies only the final target. During the forward pass a unit j receives a weighted sum zⱼ and emits a sigmoid activation hⱼ. During the backward pass it adds the error signals δₖ from every child k, weighted by the outgoing connections. Here δ means the derivative of loss E with respect to a pre-activation. This is the chain rule, with one term per outgoing edge.',
    '老师只提供最终目标。前向计算时，单元 j 收到加权和 zⱼ，经 sigmoid 函数输出 hⱼ。反向计算时，它沿每条出边取回下游单元 k 的误差信号 δₖ，乘对应权重再求和。δ 表示损失 E 对激活前输入的导数。这是链式法则，每条出边贡献一项。',
  ),
  formula: String.raw`\delta_j=h_j(1-h_j)\sum_k w_{kj}\delta_k,\qquad \frac{\partial E}{\partial w_{ji}}=\delta_j h_i`,
  walk: t(
    'Try a hidden unit with output 0.5. Its children send errors 0.4 and −0.2 through weights 3 and 1. Their contributions add to 1. The sigmoid slope is 0.25, so δⱼ is 0.25. If input hᵢ is 2, the weight gradient is 0.5. Keep the forward weights intact until the whole backward calculation finishes.',
    '设某个隐藏单元输出 0.5。两个下游单元的误差信号是 0.4 和 −0.2，对应权重为 3 和 1。加权相加得 1。sigmoid 的斜率是 0.25，所以 δⱼ 为 0.25。如果输入 hᵢ 为 2，权重梯度就是 0.5。等整次反向计算结束再改权重，否则用的就不是前向时的值了。',
  ),
  experiment: t(
    'For mirror symmetry the network had 2 hidden units. The authors accumulated gradients over all 64 binary inputs before each update. Figure 1 reports a solution after 1,425 sweeps with learning rate 0.1 and momentum 0.9. Every input was used for training. In the family task they trained on 100 of 104 triples for 1,500 sweeps. They report all 4 withheld triples correct. The letter gives no device timing or controlled removal of momentum.',
    '镜像对称任务有 2 个隐藏单元。作者遍历全部 64 个二进制输入，累积梯度后才更新一次。图 1 的解用了 1,425 轮，学习率 0.1，动量系数 0.9。所有输入都参加了训练。家谱实验拿 104 条三元组中的 100 条训练 1,500 轮，作者报告留出的 4 条全答对了。短文没有给出设备耗时，也没有控制其他条件再去掉动量做比较。',
  ),
  comparison: {
    kind: 'example',
    title: t('Same incoming error, different slopes', '传回同样的误差，斜率却不同'),
    metric: t('Local sigmoid slope', 'sigmoid 局部斜率'),
    unit: '',
    precision: 4,
    direction: 'neutral',
    rows: [
      [t('h = 0.01', 'h = 0.01'), 0.0099],
      [t('h = 0.10', 'h = 0.10'), 0.09],
      [t('h = 0.50', 'h = 0.50'), 0.25],
      [t('h = 0.90', 'h = 0.90'), 0.09],
      [t('h = 0.99', 'h = 0.99'), 0.0099],
    ],
    pair: [2, 4],
    at: t(
      'Calculated as h × (1 − h). The weighted sum of incoming errors is held at 1.',
      '按 h × (1 − h) 计算。传回误差的加权和固定为 1。',
    ),
  },
  interpretation: t(
    'The symmetry test shows a network can fit the entire truth table. The family test asks a different question. The two family trees share the same structure, so a feature like generation could help fill a missing fact. Figure 4 shows a weight pattern the authors interpret this way. They did not switch that unit off to establish necessity.',
    '对称任务说明网络能学会整张真值表。家谱任务问的是另一件事。两棵家谱结构相同，辈分这样的特征或许能帮它补全缺失事实。图 4 展示了作者据此解读的一组权重。作者没有关掉那个单元来验证它是否必不可少。',
  ),
  caveat: t(
    'A third family with unfamiliar relationships would be a harder test. A sigmoid near saturation can shrink a useful signal even when the downstream error is large. The authors also discuss poor local minima and explicitly question whether the procedure describes biological learning.',
    '换成亲属关系不同的第三个家庭，考验就更难。即便下游误差很大，接近饱和的 sigmoid 也会压小有用的信号。作者还讨论了较差的局部极小值，并质疑这种过程能否解释生物学习。',
  ),
  next: {
    title: 'Deep Residual Learning for Image Recognition · He et al. (2016)',
    url: 'https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf',
    where: t('Section 3.2, Eq. 1', '第 3.2 节，式 1'),
    guide: 'deep-residual-learning-image-recognition',
    lesson: t(
      'Add a second route that copies the input into a sum. Its local derivative is 1. The branch contributions still add by the same chain rule. A nonlinearity after the sum can still block them.',
      '给加法添一条原样复制输入的支路，局部导数就是 1。两条支路的贡献依旧按链式法则相加。若求和后还有非线性函数，它仍可能截断信号。',
    ),
  },
  checks: [
    [
      t(
        'What if the second child sends −1.2 instead of −0.2?',
        '如果第二个下游单元传回 −1.2，取代 −0.2 呢？',
      ),
      t(
        'The sum is 3 × 0.4 − 1.2 = 0 in exact arithmetic. Both branches matter, yet their first-order effects cancel. A zero gradient here does not prove that the model has solved the task.',
        '精确计算时，3 × 0.4 − 1.2 = 0。两条支路都有影响，只是一阶效应相互抵消。这里的零梯度无法证明模型已经学会了任务。',
      ),
    ],
    [
      t('How many input presentations were in the symmetry run?', '对称实验一共呈现了多少次输入？'),
      t(
        '64 × 1,425 = 91,200 presentations, with only 1,425 parameter updates. Counting each presentation as an update would change the training procedure.',
        '64 × 1,425 = 91,200 次输入，参数只更新 1,425 次。每呈现一次就更新一次会改变训练过程。',
      ),
    ],
  ],
  locations: t(
    'Nature pp. 533–536, equations 1–9, Figures 1–4 and the closing limitations. The example calculations use our notation.',
    '《自然》第 533–536 页，式 1–9、图 1–4 及结尾的局限讨论。例题使用本站记号。',
  ),
} satisfies Review;
