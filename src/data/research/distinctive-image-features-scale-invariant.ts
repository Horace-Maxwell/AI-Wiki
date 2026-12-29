import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'distinctive-image-features-scale-invariant',
  edition: 'IJCV, 2004',
  question: t(
    'Why should a second-best match decide whether to trust the best one?',
    '为什么要让第二名决定第一名是否可信？',
  ),
  baseline: t(
    'Two pictures of the same shop sign differ in scale and angle. A distinctive letter corner might survive both changes. A row of identical windows creates a harder problem. Even a close match can be ambiguous if several other windows look nearly as good.',
    '同一块招牌拍两次，大小和角度不同。一个有特点的字角可能两次都能认出。一排相同的窗户就难了。即使最佳匹配很近，只要其他窗户几乎一样像，仍会有歧义。',
  ),
  mechanism: t(
    'SIFT subtracts neighboring Gaussian-blurred images L and looks for extrema across position and scale. Reject unstable locations, assign a local orientation and pool gradient directions in coordinates aligned with that orientation. A 4 by 4 grid of eight-bin histograms yields 128 entries. Compare the closest descriptor distance d₁ with a competing distance d₂.',
    'SIFT 将相邻尺度的高斯模糊图 L 相减，跨位置和尺度找极值。剔除不稳定位置，分配局部主方向，在与之对齐的坐标中汇总梯度方向。4 乘 4 个格子，每格八个方向箱，得到 128 项。比较描述子最近距离 d₁ 与竞争者距离 d₂。',
  ),
  formula: String.raw`\begin{aligned}L(\sigma)&=G_\sigma*I,\quad D(\sigma)=L(k\sigma)-L(\sigma)\\d_j&=\|v-v_j\|_2,\qquad r=d_1/d_2,\quad d_2>0\\{\rm reject}&\iff r>0.8\end{aligned}`,
  walk: t(
    'Fix the nearest distance at 4. If the runner-up is at 10, the ratio is 0.4. If it is at 4.1, the ratio is about 0.976. The nearest candidate has not moved. Its distinctiveness has changed.',
    '固定最近距离为 4。第二名距离为 10 时，比值为 0.4。若第二名在 4.1，比值约 0.976。最佳候选位置没变，辨识度却变了。',
  ),
  experiment: t(
    'Figure 11 studies matching after scale and orientation changes, a 30-degree depth rotation and added noise. Rejecting ratios above 0.8 removes 90% of false matches while discarding fewer than 5% of correct ones in that experiment. The recognition pipeline then checks groups of matches for geometric consistency.',
    '图 11 在改变尺度和方向、做 30 度出平面旋转并加噪后考察匹配。实验中拒绝比值大于 0.8 的配对，去掉了 90% 的误匹配，丢掉的正确匹配不到 5%。识别流程随后还要检查成组匹配的几何一致性。',
  ),
  comparison: {
    kind: 'example',
    title: t('How much does the runner-up matter?', '第二名的影响有多大？'),
    metric: t('Nearest-distance ratio', '最近距离比'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('d₂ = 4', 'd₂ = 4'), 1.0],
      [t('d₂ = 5', 'd₂ = 5'), 0.8],
      [t('d₂ = 8', 'd₂ = 8'), 0.5],
      [t('d₂ = 10', 'd₂ = 10'), 0.4],
    ],
    pair: [0, 3],
    at: t(
      'Section 7.1 rule applied to hypothetical distances, d₁ fixed at 4',
      '第 7.1 节规则用于假定距离，d₁ 固定为 4',
    ),
  },
  interpretation: t(
    'At d₂ = 5 the ratio equals the threshold. The paper rejects values strictly above it. Equal nearest distances give a ratio of 1 and no clear winner.',
    'd₂ = 5 时恰在阈值上。论文拒绝严格高于阈值的配对。两个最近距离相等时比值为 1，没有明确赢家。',
  ),
  caveat: t(
    'A low ratio still allows a false match if the correct object is missing. Repeated textures, severe viewpoint changes and illumination can break the assumptions. Two zero distances require explicit tie handling.',
    '即使比值低，正确物体缺席时仍会误配。重复纹理、视角剧变和光照会破坏假设。两个距离都为零时需要专门处理并列。',
  ),
  next: {
    title: 'Nearest Neighbor Pattern Classification',
    url: 'https://isl.stanford.edu/~cover/papers/transIT/0021cove.pdf',
    guide: 'nearest-neighbor-pattern-classification',
    where: t(
      'Nearest Neighbor Pattern Classification, decision rule and error analysis',
      '最近邻模式分类，决策规则与误差分析',
    ),
    lesson: t(
      'Nearest-neighbor classification assigns a label. SIFT adds a way to decline a correspondence before estimating object pose. Ask what information the second distance contributes.',
      '最近邻分类分配标签。SIFT 在估计物体姿态前多了一种拒绝对应关系的办法。可以想想第二个距离补充了什么信息。',
    ),
  },
  checks: [
    [
      t(
        'Does discarding 90% of wrong matches mean 90% of survivors are right?',
        '去掉 90% 的误匹配等于剩余匹配中 90% 正确吗？',
      ),
      t(
        'No. Survivor precision also depends on the original numbers of true and false candidates.',
        '不等于。保留项的精确率还取决于最初真假候选各有多少。',
      ),
    ],
    [
      t('Can squared distances use the same threshold?', '距离平方可以直接套用同一阈值吗？'),
      t(
        'Square the threshold too. The equivalent squared ratio cutoff is 0.64.',
        '阈值也要平方。等价的平方距离比阈值是 0.64。',
      ),
    ],
  ],
  locations: t(
    'Scale-space extrema, the descriptor on p. 16, Figure 11 and Section 7.1 on p. 20.',
    '尺度空间极值、第 16 页描述子、第 20 页图 11 与第 7.1 节。',
  ),
  model: trace(
    'experiment',
    t('How far inside the acceptance boundary is a match?', '一个匹配离通过边界还有多远？'),
    t('Second distance', '第二距离'),
    t(
      'Keep the nearest distance at 4. Change the second distance. A negative margin triggers rejection. The control computes the ratio from squared distances.',
      '最近距离固定为 4，改变第二距离。余量为负就拒绝。控件从平方距离算出比值。',
    ),
    3,
    [4.0, 4.1, 4.5, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    {
      label: t('Squared ratio', '平方距离比'),
      tex: String.raw`\frac{16}{@x^2}`,
      compute: (x) => 16 / x ** 2,
    },
    {
      label: t('Distance ratio', '距离比'),
      tex: String.raw`\sqrt{@a}`,
      compute: (_x, a) => Math.sqrt(a),
    },
    { label: t('Margin', '余量'), tex: String.raw`0.8-@b`, compute: (_x, _a, b) => 0.8 - b },
  ),
} satisfies Review;
