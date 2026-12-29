import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'explaining-harnessing-adversarial-examples',
  edition: 'ICLR, 2015 · arXiv 1412.6572v3',
  fullText: 'https://arxiv.org/pdf/1412.6572v3',
  question: t(
    'How can a model be almost certain and still get the picture wrong?',
    '模型怎么会几乎确信自己是对的，却认错了图？',
  ),
  baseline: t(
    'A classifier’s largest softmax value measures how strongly one label wins among its choices. Stability asks whether that choice survives a change of input. The paper separates these questions with a photographed animal and a much larger handwritten-digit experiment.',
    '分类器最大的 softmax 值描述某个标签在候选中领先的程度。稳定性问的是，输入变化后判断能否保留。论文用一张动物照片与规模更大的手写数字实验分开考察这两个问题。',
  ),
  mechanism: t(
    'The authors argue that many small contributions can add up in a high-dimensional linear score. With weight vector w and a change δ bounded by ε per coordinate, the triangle inequality bounds the change in a linear score z. The bound concerns one score. A change of class depends on the gap between competitors. Training in the paper mixes ordinary and altered examples.',
    '作者认为高维线性分数中许多细小贡献能累加。设权重向量为 w，变化 δ 的每个坐标幅度不超过 ε，三角不等式给出线性分数 z 的变化上界。它只约束单个分数。类别是否改变还取决于竞争者之间的差距。文中训练混合了普通与扰动样本。',
  ),
  formula: String.raw`\begin{aligned}z(x)&=w^\top x+b\\|z(x+\delta)-z(x)|&\leq \sum_i |w_i||\delta_i|\leq\epsilon\|w\|_1\\R_{\rm mix}&=(1-q)R_{\rm clean}+qR_{\rm changed}\end{aligned}`,
  walk: t(
    'Imagine 100 score terms, each changing by at most 0.01. Their total change is bounded by 1. If half move up by 0.01 and half move down by the same amount, the change is zero. A worst-case bound alone gives no frequency of mistakes.',
    '设 100 个分数项每项变化不超过 0.01。总变化幅度最多为 1。若一半上升 0.01，另一半下降同样多，变化就是零。单有最坏情况上界无法给出错误发生频率。',
  ),
  experiment: t(
    'Figure 1 shows a panda prediction at 57.7% confidence becoming a gibbon prediction at 99.3%. Sections 4 and 6 give aggregate results for a maxout network on MNIST. The altered-digit comparison below uses the paper’s specified evaluation rule. The separate five-run clean error average after training is 0.782%.',
    '图 1 的熊猫预测置信度为 57.7%，变化后预测为长臂猿，置信度达 99.3%。第 4、6 节给出 maxout 网络在 MNIST 的汇总结果。下图采用论文指定的扰动数字评测规则。另行统计的训练后五次干净样本平均错误率为 0.782%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much error remained on the altered digits?', '扰动数字上还剩多少错误？'),
    metric: t('Altered MNIST error', '扰动 MNIST 错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Ordinary training', '常规训练'), 89.4],
      [t('Adversarial training', '对抗训练'), 17.9],
    ],
    pair: [0, 1],
    at: t(
      'Sections 4 and 6, maxout network under the reported single-step evaluation',
      '第 4、6 节，maxout 网络在所报告的单步评测下',
    ),
  },
  interpretation: t(
    'Error falls by 71.5 percentage points. The remaining 17.9% and the single-image confidence illustrate why a particular robustness test and a confidence estimate answer different questions.',
    '错误率降低 71.5 个百分点。剩余的 17.9% 与单图置信度说明，特定稳健性检查和置信度估计回答不同问题。',
  ),
  caveat: t(
    'A result for one evaluation procedure cannot certify all allowed variations. Report separate error rates for specified conditions and record how common each condition is in the intended population.',
    '单一评测程序的结果无法保证对所有允许变化都稳健。应分别报告指定条件下的错误率，并记录各条件在目标人群中的比例。',
  ),
  next: {
    title: 'On Calibration of Modern Neural Networks',
    url: 'https://arxiv.org/pdf/1706.04599v2',
    guide: 'calibration-modern-neural-networks',
    where: t(
      'Calibration of modern neural networks, reliability diagrams and temperature scaling',
      '现代神经网络校准，可靠性图与温度缩放',
    ),
    lesson: t(
      'Calibration asks how often predictions with a stated confidence are correct. Repeat that check on each relevant population. A calibrated average on ordinary images does not guarantee stability on changed images.',
      '校准问的是某种置信度的预测有多常正确。应对每个相关群体重复检查。普通图上的平均校准无法保证变化图上的稳定性。',
    ),
  },
  checks: [
    [
      t(
        'Does a score bound of 1 imply the score actually moves by 1?',
        '分数变化上界为 1，实际就变化 1 吗？',
      ),
      t(
        'No. Contributions may cancel or vanish. The bound limits magnitude and says nothing about how common a large change is.',
        '不一定。各项可以抵消或为零。上界只限制幅度，不说明大变化多常见。',
      ),
    ],
    [
      t(
        'Could a low overall error hide a high error in a small group?',
        '总体错误率很低，能藏住小群体的高错误率吗？',
      ),
      t(
        'Yes. A weighted average gives a rare group little influence. Always inspect the group rate and sample size alongside the average.',
        '会。加权平均中稀少群体影响很小。查看平均值时也要看分组错误率和样本数。',
      ),
    ],
  ],
  locations: t(
    'Linear argument in Section 3, Figure 1, Section 4 and the maxout comparison in Section 6.',
    '第 3 节的线性论证、图 1、第 4 节及第 6 节的 maxout 比较。',
  ),
  model: trace(
    'experiment',
    t('What can an overall error rate hide?', '总体错误率会隐藏什么？'),
    t('Second group share', '第二组占比'),
    t(
      'Use hypothetical group error rates of 1% and 20%. Vary the share q of the second group. This is a population calculation independent of the reported experiment.',
      '假设两组错误率为 1% 和 20%。调节第二组占比 q。这是独立于原实验的总体计算。',
    ),
    3,
    [0.0, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0],
    { label: t('First contribution', '第一组贡献'), tex: String.raw`1-@x`, compute: (x) => 1 - x },
    {
      label: t('Second contribution', '第二组贡献'),
      tex: String.raw`20\cdot @x`,
      compute: (x, _a) => 20 * x,
    },
    {
      label: t('Overall error (%)', '总体错误率（%）'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
