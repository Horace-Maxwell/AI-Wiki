import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'u-net',
  edition: 'MICCAI, 2015 · arXiv 1505.04597v1',
  question: t(
    'Why give one thin gap more weight than a whole patch of background?',
    '为什么一条细缝值得比普通背景更高的权重？',
  ),
  baseline: t(
    'Two touching objects can be separated by only a few pixels. Missing those pixels barely changes the pixel count, yet it can merge two objects into one. U-Net addresses both where details are recovered and how much a boundary mistake costs during training.',
    '两个相邻物体之间可能只隔几个像素。漏掉这些像素几乎不影响像素总分，却可能把两个物体连成一个。U-Net 同时处理在哪里找回细节、训练时给边界错误多大代价。',
  ),
  mechanism: t(
    'A contracting path gathers context. At matching resolutions the expanding path concatenates its upsampled features with cropped features from the contracting side. For the original loss, d₁ and d₂ measure distances to the nearest and second nearest object borders. Add a decaying bonus to class-balancing weight w꜀. Write the training objective as a loss to minimize.',
    '收缩路径汇集上下文。扩张路径在对应分辨率将上采样特征与收缩侧裁剪后的特征拼接。原损失里 d₁、d₂ 表示到最近和次近物体边界的距离。在类别平衡权重上加一项衰减的奖励。这里将目标写成要最小化的损失。',
  ),
  formula: String.raw`\begin{aligned}w(x)&=w_c(x)+w_0\exp\!\left(-\frac{(d_1(x)+d_2(x))^2}{2\sigma^2}\right)\\L&=-\sum_x w(x)\log p_{y(x)}(x)\end{aligned}`,
  walk: t(
    'Set the class term to 1, the peak bonus to 10 and σ to 5 pixels. A point one pixel from each border gets weight about 10.23. If the second border moves to nine pixels away, the weight falls to about 2.35 even though the first stays close.',
    '类别项取 1，峰值加成为 10，σ 取 5 像素。离两条边界各一像素的点权重约 10.23。若第二条边界移到九像素外，即便第一条仍很近，权重也降至约 2.35。',
  ),
  experiment: t(
    'Table 2 reports intersection over union on two 2015 cell-tracking challenge sets. The paper describes 35 partially annotated training images for PhC-U373 and 20 for DIC-HeLa. Read the two columns separately. The first gives U-Net 0.9203 against a 2015 runner-up of 0.83.',
    '表 2 报告 2015 年细胞跟踪挑战两个数据集的交并比。论文说明 PhC-U373 有 35 张部分标注训练图，DIC-HeLa 有 20 张。两列要分开读。第一列 U-Net 为 0.9203，2015 年第二名为 0.83。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What changed on the second image set?', '在第二组图像上相差多少？'),
    metric: t('DIC-HeLa mean IoU', 'DIC-HeLa 平均交并比'),
    unit: '',
    precision: 4,
    direction: 'higher',
    rows: [
      [t('IMCB-SG 2014', 'IMCB-SG 2014'), 0.2935],
      [t('KTH-SE 2014', 'KTH-SE 2014'), 0.4607],
      [t('2015 runner-up', '2015 年第二名'), 0.46],
      [t('U-Net 2015', 'U-Net 2015'), 0.7756],
    ],
    pair: [0, 3],
    at: t(
      'Table 2, DIC-HeLa column, original decimal ratios with mixed source precision',
      '表 2，DIC-HeLa 列，原表小数比值，源数据精度不同',
    ),
  },
  interpretation: t(
    'The difference from the rounded 2015 runner-up is about 0.316. The paper reports the runner-up to two decimals. Extra trailing zeros on a common scale do not add measurement precision.',
    '相比已取整的 2015 年第二名，差值约 0.316。论文对第二名只给两位小数。统一刻度时末尾补零不会增加测量精度。',
  ),
  caveat: t(
    'This comparison changes the whole system. It cannot isolate the weight map’s effect. A separate benchmark in Table 1 ranks systems differently for different error measures. Neither comparison establishes performance in other settings.',
    '这里比较的是整套系统，无法单独确定权重图的效果。表 1 另一项基准按不同误差指标会排出不同名次。两组比较都无法确定其他环境的表现。',
  ),
  next: {
    title: 'Fully Convolutional Networks for Semantic Segmentation',
    url: 'https://arxiv.org/pdf/1411.4038v2',
    guide: 'fully-convolutional-networks-semantic-segmentation',
    where: t(
      'Fully Convolutional Networks, Section 4.2 and Table 2',
      '全卷积网络，第 4.2 节与表 2',
    ),
    lesson: t(
      'Check what crosses the skip connection. FCN adds category scores from different depths. U-Net passes feature channels forward for later convolutions to combine.',
      '看看跳连传的是什么。FCN 相加不同深度的类别分数。U-Net 把特征通道传到后面，交给后续卷积组合。',
    ),
  },
  checks: [
    [
      t('Why use two border distances?', '为什么看两条边界的距离？'),
      t(
        'A point near one isolated boundary can be far from the next. A small sum highlights a narrow gap between two objects.',
        '靠近一条孤立边界的点可能离另一条很远。两项之和小才突出两物之间的窄缝。',
      ),
    ],
    [
      t(
        'If prediction is already perfect at a highly weighted pixel, is the loss large?',
        '权重很大的像素若已预测完全正确，损失大吗？',
      ),
      t(
        'With correct-class probability 1, negative log probability is zero. Multiplication by a finite weight leaves zero.',
        '正确类别概率为 1 时，负对数概率为零。乘上有限权重仍为零。',
      ),
    ],
  ],
  locations: t(
    'Architecture in Section 2, the weighting rule in Equation 2 on p. 5 and Tables 1–2.',
    '第 2 节架构、第 5 页公式 2 的权重规则与表 1–2。',
  ),
  model: trace(
    'experiment',
    t('Which gap receives the strongest penalty?', '哪种间隙受到的惩罚最强？'),
    t('Second distance', '次近距离'),
    t(
      'Use a one-dimensional teaching diagram with nearest distance 1 and varying second distance. Fix the base weight at 1, peak bonus at 10 and σ at 5.',
      '用一维教学示意，最近距离为 1，改变次近距离。固定基础权重 1、峰值加成 10、σ 为 5。',
    ),
    0,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 12.0, 14.0],
    { label: t('Distance sum', '距离和'), tex: String.raw`1+@x`, compute: (x) => 1 + x },
    {
      label: t('Boundary bonus', '边界加成'),
      tex: String.raw`10\exp(-@a^2/50)`,
      compute: (_x, a) => 10 * Math.exp(-(a ** 2) / 50),
    },
    { label: t('Pixel weight', '像素权重'), tex: String.raw`1+@b`, compute: (_x, _a, b) => 1 + b },
  ),
} satisfies Review;
