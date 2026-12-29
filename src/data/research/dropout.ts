import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'dropout',
  edition: 'JMLR 2014',
  question: t(
    'If a feature vanishes half the time in training, what should it contribute at test time?',
    '一个特征训练时一半时间消失，测试时该贡献多少？',
  ),
  baseline: t(
    'A classifier may learn to rely on a small group of features that always appear together. Dropout trains many thinned networks by randomly omitting units. The remaining units must work in changing company. At test time the paper uses one scaled network to approximate their combined predictions.',
    '分类器可能依赖一小群总是一起出现的特征。随机失活通过随机省略单元训练许多瘦身网络。余下单元要适应不断变化的搭档。测试时论文用一个经过缩放的网络近似综合预测。',
  ),
  mechanism: t(
    'Write p for the probability of keeping a unit. In the original convention a Bernoulli mask m multiplies activation h during training. At test time multiply its outgoing weight by p. Equivalently for a single linear contribution, use p times h. A different convention, inverted dropout, divides the kept training activation by p and leaves the test activation alone.',
    '用 p 表示保留概率。原始约定在训练时用伯努利掩码 m 乘激活 h，测试时将其输出权重乘 p。对单个线性贡献，等价于使用 p 倍的 h。另一种反向缩放约定在训练时把保留的激活除以 p，测试时保持原激活。',
  ),
  formula: String.raw`\begin{aligned}m&\sim{\rm Bernoulli}(p),\quad \tilde h=mh\\\mathbb E[\tilde h]&=ph,\quad {\rm Var}(\tilde h)=p(1-p)h^2\\\mathbb E[mh/p]&=h,\qquad p>0\end{aligned}`,
  walk: t(
    'Let h = 8 and p = 0.75. Under the paper’s convention the random value is 8 or 0. Its mean is 6 and variance is 12. Inverted training instead keeps a value of about 10.67 when the mask is on. Applying both test scaling and inverted training would shrink the intended test contribution.',
    '取 h = 8、p = 0.75。按论文约定随机值为 8 或 0，均值为 6，方差为 12。反向缩放训练在掩码打开时保留约 10.67。若反向缩放训练又叠加测试缩放，测试贡献就会小于预期。',
  ),
  experiment: t(
    'Table 3 compares convolutional networks on Street View House Numbers (SVHN), changing where dropout is applied. The all-layer setup uses different retention rates across layers. Table 4 separately reports CIFAR-100 errors of 43.48%, 41.26% and 37.20% for the corresponding max-pooling comparisons.',
    '表 3 在街景门牌号（SVHN）上比较卷积网络，改变应用随机失活的位置。全层设置对不同层使用不同保留率。表 4 另报对应最大池化比较在 CIFAR-100 的错误率，依次为 43.48%、41.26%、37.20%。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Does dropout in the convolutional layers help here?',
      '卷积层也用随机失活，在这里有帮助吗？',
    ),
    metric: t('SVHN test error', 'SVHN 测试错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Max pooling', '最大池化'), 3.95],
      [t('Dense dropout', '全连接层失活'), 3.02],
      [t('All-layer dropout', '全层失活'), 2.55],
    ],
    pair: [0, 2],
    at: t(
      'Table 3, selected convolutional networks with max pooling on SVHN',
      '表 3，SVHN 上采用最大池化的部分卷积网络',
    ),
  },
  interpretation: t(
    'Applying dropout in the dense layers lowers error by 0.93 percentage points. Extending it to the other layers gives 0.47 more in this setup. The table compares specific training choices rather than a universal keep rate.',
    '全连接层随机失活让错误率降低 0.93 个百分点。扩展到其他层，在此设置下再降 0.47 个点。表格比较的是具体训练选择，无法给出普遍的保留率。',
  ),
  caveat: t(
    'Matching a linear expectation need not match the mean after a nonlinear activation. Training can also take longer. Section 7.4 observes little benefit with very small training sets.',
    '匹配线性期望未必能匹配非线性激活后的均值。训练还可能花更长时间。第 7.4 节观察到训练集极小时收益有限。',
  ),
  next: {
    title: 'Distilling the Knowledge in a Neural Network',
    url: 'https://arxiv.org/pdf/1503.02531v1',
    guide: 'distilling-knowledge-neural-network',
    where: t(
      'Distilling the Knowledge in a Neural Network, softened targets',
      '神经网络知识蒸馏，软化目标',
    ),
    lesson: t(
      'Dropout shares weights among thinned networks. Distillation can train a separate student to match the outputs of an explicit ensemble. Ask where each method stores the information from many predictions.',
      '随机失活让瘦身网络共享权重。蒸馏可以另训一个学生去匹配显式集成的输出。可以比较两种方法将多次预测的信息存在哪里。',
    ),
  },
  checks: [
    [
      t('When is mask variance largest at fixed h?', '固定 h，掩码方差何时最大？'),
      t(
        'The product p(1 − p) peaks at p = 0.5. At either endpoint there is no mask randomness.',
        '乘积 p(1 − p) 在 p = 0.5 达到最大值。两个端点都没有掩码随机性。',
      ),
    ],
    [
      t(
        'A library takes a drop probability of 0.2. What is p here?',
        '程序库接收丢弃概率 0.2。这里的 p 是多少？',
      ),
      t(
        'Keeping and dropping are complementary events. The retention probability here is 0.8.',
        '保留与丢弃是互补事件。这里保留概率为 0.8。',
      ),
    ],
  ],
  locations: t(
    'Original scaling diagram, Tables 3 and 4 on pp. 10–11 and Section 7.4.',
    '原始缩放示意、第 10–11 页表 3 和表 4 与第 7.4 节。',
  ),
  model: trace(
    'experiment',
    t('Which retention rate creates the most variation?', '哪种保留率变化最大？'),
    t('Keep probability', '保留概率'),
    t(
      'Fix the activation at 8 and use the original unscaled training convention. Compute variance from the second moment. Include the deterministic endpoints.',
      '激活固定为 8，使用原始的训练时不缩放约定。由二阶矩算方差，包含确定性的端点。',
    ),
    9,
    [0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 1.0],
    { label: t('Mean', '均值'), tex: String.raw`8\cdot @x`, compute: (x) => 8 * x },
    {
      label: t('Second moment', '二阶矩'),
      tex: String.raw`64\cdot @x`,
      compute: (x, _a) => 64 * x,
    },
    { label: t('Variance', '方差'), tex: String.raw`@b-@a^2`, compute: (_x, a, b) => b - a ** 2 },
  ),
} satisfies Review;
