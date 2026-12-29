import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'induction-decision-trees',
  edition: 'Machine Learning 1986',
  fullText: 'https://hunch.net/~coms-4771/quinlan.pdf',
  question: t(
    'Would a unique customer ID make a perfect first question?',
    '每人独有的编号是最好的第一个问题吗？',
  ),
  baseline: t(
    'A decision tree can split a training table into one row per customer and make every leaf pure. The next customer brings an unseen ID. Quinlan’s study of ID3 shows both why reducing uncertainty is useful and how attributes with many values can exploit that rule.',
    '决策树可以按顾客编号把训练表分成一人一行，让每个叶子都纯。下一位顾客却带着陌生编号到来。Quinlan 对 ID3 的研究既说明减少不确定性的价值，也展示多值属性如何利用这条规则。',
  ),
  mechanism: t(
    'At each node let p be the class distribution. Entropy H measures uncertainty in bits. Information gain subtracts the weighted entropies of the children. A split sending fractions qᵥ down its branches also costs H(q) bits of split information. The gain ratio divides by this cost. The paper first screens for sufficient raw gain before comparing ratios.',
    '在各节点令 p 表示类别分布。熵 H 以比特衡量不确定性。信息增益从父熵减去子节点熵的加权平均。若分流到各分支的比例为 qᵥ，分裂本身还需要 H(q) 比特的信息。增益率用增益除以这项代价。文中先筛选原始增益足够的属性，再比较比率。',
  ),
  formula: String.raw`\begin{aligned}H(p)&=-\sum_{p_i>0}p_i\log_2p_i\\G(A)&=H(p)-\sum_v q_vH(p_{\mid v})\\{\rm GR}(A)&=\frac{G(A)}{H(q)},\quad H(q)>0\end{aligned}`,
  walk: t(
    'For eight balanced binary labels the parent entropy is 1 bit. An ID split gives gain 1 but needs 3 bits to name a branch. Its ratio is 1/3. A binary test that perfectly separates the same labels needs one bit and earns a ratio of 1.',
    '八个二分类标签各半，父熵为 1 比特。编号划分增益为 1，却需要 3 比特指定分支。比率为 1/3。若一个二元测试能完美分开同样的标签，只需一比特，比率就是 1。',
  ),
  experiment: t(
    'In the weather example, outlook has gain 0.246 and split information 1.578. Humidity has gain 0.151 and split information 1.000. Both pass the average-gain screen. In a separate chess task, random training subsets of 20% of 715 positions classified over 84% of the unseen cases correctly.',
    '天气例子中，天气状况的增益为 0.246，分裂信息为 1.578。湿度的增益为 0.151，分裂信息为 1.000。两者都通过平均增益筛选。另一项棋局任务在 715 个局面中随机抽 20% 训练，未见案例准确率超过 84%。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Which weather question still wins after normalization?',
      '归一化后还是哪个天气问题领先？',
    ),
    metric: t('Gain ratio', '增益率'),
    unit: '',
    precision: 3,
    direction: 'higher',
    rows: [
      [t('Humidity', '湿度'), 0.151],
      [t('Outlook', '天气状况'), 0.156],
    ],
    pair: [0, 1],
    at: t(
      'Section 7, gain ratio example on PDF p. 22, rounded ratios',
      '第 7 节，PDF 第 22 页增益率算例，比率取近似值',
    ),
  },
  interpretation: t(
    'The normalized lead is only 0.005. The same discussion reports a 143-node tree versus a previously known 175-node tree for a separate 551-case binary-attribute problem. Tree size and unseen accuracy measure different things.',
    '归一化后只领先 0.005。同一段讨论另报一项 551 个案例的二元属性任务，得到 143 个节点的树，此前已知树有 175 个节点。树大小和未见准确率衡量不同方面。',
  ),
  caveat: t(
    'A greedy choice need not give the smallest or most accurate complete tree. A tiny denominator can inflate gain ratio. A constant attribute provides no split. Evaluate generalization on fresh cases.',
    '贪心选择未必产生最小或最准的整棵树。很小的分母会放大增益率。常量属性无法分裂。应在新案例上检验泛化。',
  ),
  next: {
    title: 'Random Forests',
    url: 'https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf',
    guide: 'random-forests',
    where: t('Random Forests, feature sampling at each node', '随机森林，每个节点的特征抽样'),
    lesson: t(
      'A single greedy tree can repeat the same strong early split. Restricting the candidate features differently in many trees can diversify their errors before a vote.',
      '一棵贪心树可能反复采用同一个强势的早期分裂。在多棵树中分别限制候选特征，可以在投票前让错误更分散。',
    ),
  },
  checks: [
    [
      t(
        'Why not divide by split information when every row goes left?',
        '所有样本都去左边时，为什么不能除以分裂信息？',
      ),
      t(
        'The branch distribution has entropy zero and the gain is zero. The resulting ratio is undefined.',
        '分支分布熵为零，增益也为零。所得比率无定义。',
      ),
    ],
    [
      t(
        'What if each child keeps the parent’s class mix?',
        '若每个子节点都保持父节点的类别比例呢？',
      ),
      t(
        'Their weighted entropy equals the parent entropy. Information gain is zero even with many branches.',
        '加权子熵等于父熵。即使分支很多，信息增益也为零。',
      ),
    ],
  ],
  locations: t(
    'Section 4 and the chess experiments on PDF p. 11, Section 7 and the weather calculation on p. 22.',
    '第 4 节与 PDF 第 11 页棋局实验、第 7 节与第 22 页天气计算。',
  ),
  model: trace(
    'experiment',
    t('What if a split is only partly informative?', '若一次分裂只能提供部分信息呢？'),
    t('Positives on left', '左侧正例'),
    t(
      'Split 20 examples evenly between children. There are ten positives in total. If x go left, the right child has 10 − x. The child entropies match. Treat 0 log 0 as zero.',
      '20 个样本均分成两个子节点，共十个正例。若左边有 x 个，右边就有 10 − x 个。两个子熵相同，约定 0 log 0 为零。',
    ),
    8,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('Left fraction', '左侧正例比例'), tex: String.raw`@x/10`, compute: (x) => x / 10 },
    {
      label: t('Child entropy', '子节点熵'),
      tex: String.raw`H_2(@a)`,
      compute: (_x, a) => (a * (1 - a) <= 0 ? 0 : -a * Math.log2(a) - (1 - a) * Math.log2(1 - a)),
    },
    {
      label: t('Gain in bits', '增益（比特）'),
      tex: String.raw`1-@b`,
      compute: (_x, _a, b) => 1 - b,
    },
  ),
} satisfies Review;
