import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'nearest-neighbor-pattern-classification',
  edition: 'IEEE Transactions on Information Theory 1967',
  question: t(
    'If the nearest example is almost identical, why can its label still be wrong?',
    '最近的样本几乎一模一样，标签为什么还会错？',
  ),
  baseline: t(
    'Two customers with identical measured preferences can choose different products. Collecting more examples may put a neighbor arbitrarily close without removing uncertainty in the label. Cover and Hart ask how much error one borrowed label can add compared with the best decision based on the observed features.',
    '两个测得偏好完全一样的顾客，仍可能选不同产品。样本再多，邻居距离可以任意近，标签的不确定性却不一定消失。Cover 与 Hart 问，从邻居借一个标签，相比依据可见特征的最优决策会多错多少？',
  ),
  mechanism: t(
    'Take independent training and test examples from the same distribution. In a binary problem let η(x) be the chance of label one. Under conditions that let the nearest neighbor’s posterior approach the query’s, the two labels behave like independent draws from this same local distribution. A Bayes classifier chooses the more probable label. The neighbor rule draws an answer instead.',
    '训练与测试样本独立同分布。二分类中设 η(x) 为标签为一的概率。若满足最近邻后验趋近查询点后验的条件，两者标签就像从同一个局部分布独立抽出。贝叶斯分类器选较可能的标签，近邻规则则像抽出一个答案。',
  ),
  formula: String.raw`\begin{aligned}r^*(x)&=\min(\eta,1-\eta)\\r_{\rm NN}(x)&=\eta(1-\eta)+(1-\eta)\eta=2r^*(1-r^*)\\R^*&\le R_{\rm NN}\le 2R^*(1-R^*)\le2R^*\end{aligned}`,
  walk: t(
    'At η = 0.8, predicting one always misses 20% locally. Copying one neighbor misses with probability 0.8 × 0.2 + 0.2 × 0.8 = 0.32. Each term represents one way the labels can disagree. Averaging the concave quadratic gives the displayed upper bound via Jensen’s inequality.',
    'η = 0.8 时，总选一的局部错误率为 20%。复制一个邻居的错误概率为 0.8 × 0.2 + 0.2 × 0.8 = 0.32。两项各表示一种标签不一致的方向。对凹二次式取平均，利用詹森不等式得到所示上界。',
  ),
  experiment: t(
    'The paper gives an asymptotic comparison for multiple classes. It also constructs two separated unit disks centered at (−3,0) and (3,0). With finite random samples a majority of more distant neighbors can outvote the closest example in this construction. A larger neighborhood has no universal finite-sample advantage.',
    '论文给出多类别的渐近比较。还构造两个分离的单位圆盘，圆心为 (−3,0) 与 (3,0)。这个构造在有限随机样本下，较远邻居可能靠多数票压过最近样本。更大的邻域并没有普遍的有限样本优势。',
  ),
  comparison: {
    kind: 'example',
    title: t('How often will two local labels disagree?', '两个局部标签多常不一致？'),
    metric: t('Limiting local error', '极限局部错误率'),
    unit: '%',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('η = 0.5', 'η = 0.5'), 50.0],
      [t('η = 0.7', 'η = 0.7'), 42.0],
      [t('η = 0.8', 'η = 0.8'), 32.0],
      [t('η = 0.9', 'η = 0.9'), 18.0],
      [t('η = 1', 'η = 1'), 0.0],
    ],
    pair: [0, 4],
    at: t(
      'Binary illustration using 100 × 2η(1 − η), with independent local labels',
      '二分类示例，局部标签独立，按 100 × 2η(1 − η) 计算',
    ),
  },
  interpretation: t(
    'Disagreement peaks at a tie. For η close to 1, the absolute error is small even while its ratio to Bayes error approaches two. At exactly 1 both errors are zero and their ratio is undefined.',
    '概率相等时分歧最大。η 接近 1 时，绝对错误很小，尽管相对贝叶斯错误的比值趋近二。恰为 1 时两者都为零，比值无定义。',
  ),
  caveat: t(
    'The limiting result supplies no general sample size for a given accuracy. A poorly chosen distance can make the nearest available example uninformative, especially with many irrelevant dimensions.',
    '极限结果没有给出达到指定准确率的一般样本数。距离若选得不好，手头最近的样本也可能没有多少信息，尤其在无关维度很多时。',
  ),
  next: {
    title: 'Distinctive Image Features from Scale-Invariant Keypoints',
    url: 'https://www.cs.ubc.ca/~lowe/papers/ijcv04.pdf',
    guide: 'distinctive-image-features-scale-invariant',
    where: t('SIFT, Section 7.1 and Figure 11', 'SIFT 第 7.1 节与图 11'),
    lesson: t(
      'SIFT uses an additional distance ratio to reject ambiguous correspondences. Compare a rule allowed to abstain with a classifier that must always return a label.',
      'SIFT 额外使用距离比拒绝含糊配对。可以对照允许放弃的规则与必须给出标签的分类器。',
    ),
  },
  checks: [
    [
      t(
        'Does twice the Bayes error mean twice as many mistakes on every test set?',
        '贝叶斯错误的两倍意味着每个测试集都错两倍吗？',
      ),
      t(
        'It is a limiting upper bound on expected error under assumptions. A finite test sample can differ, and the actual limit can lie below the bound.',
        '这是满足假设时期望错误的极限上界。有限测试样本可以不同，真实极限也可以低于上界。',
      ),
    ],
    [
      t(
        'At η = 0.5 can any label choice improve the local error using only x?',
        'η = 0.5 时，只看 x 能否选出局部错误率更低的标签？',
      ),
      t(
        'Both labels have the same probability. Any decision based solely on x misses half in expectation.',
        '两标签等概率。仅根据 x 的决策期望都会错一半。',
      ),
    ],
  ],
  locations: t(
    'Abstract, Sections III–VI on the disk example and asymptotic error, Section VIII on voting.',
    '摘要、第 III–VI 节的圆盘示例与渐近错误，以及第 VIII 节的投票。',
  ),
  model: trace(
    'proof',
    t('How much does borrowing a label cost?', '借一个标签要多付多少代价？'),
    t('Probability η', '概率 η'),
    t(
      'Vary η at one query location. Use independent local draws in the large-sample binary model. Subtract the Bayes error to measure excess risk.',
      '改变一个查询位置的 η。在大样本二分类模型中使用独立的局部抽样。减去贝叶斯错误，求额外风险。',
    ),
    11,
    [0.0, 0.05, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 0.95, 1.0],
    {
      label: t('Bayes error', '贝叶斯错误'),
      tex: String.raw`\min(@x,1-@x)`,
      compute: (x) => Math.min(x, 1 - x),
    },
    {
      label: t('Neighbor error', '近邻错误'),
      tex: String.raw`2\cdot @a(1-@a)`,
      compute: (_x, a) => 2 * a * (1 - a),
    },
    { label: t('Excess risk', '额外风险'), tex: String.raw`@b-@a`, compute: (_x, a, b) => b - a },
  ),
} satisfies Review;
