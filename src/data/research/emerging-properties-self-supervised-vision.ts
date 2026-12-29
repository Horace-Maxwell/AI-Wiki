import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'emerging-properties-self-supervised-vision',
  edition: 'ICCV, 2021 · arXiv 2104.14294v2',
  question: t('Who teaches the student when nobody supplies labels?', '没人给标签时，谁来教学生？'),
  baseline: t(
    'A small crop shows stripes. A wider crop shows the whole animal. DINO asks a student viewing one crop to agree with a teacher viewing a different global crop. The teacher is a smoothed version of the student. The central difficulty is keeping their agreement informative.',
    '小裁剪只看得到条纹，大裁剪看得到整只动物。DINO 让看一个视图的学生与看另一幅全局视图的教师达成一致。教师是学生参数的平滑版本。核心难题是让一致性仍然包含信息。',
  ),
  mechanism: t(
    'Turn student and teacher logits into distributions using temperatures τₛ and τₜ. Subtract a running center c from teacher logits, then sharpen with a low temperature. Minimize cross-entropy across views, stopping gradients through the teacher. Update teacher parameters by exponential moving average after the student update.',
    '用温度 τₛ、τₜ 将学生和教师的分数变为分布。教师分数先减去滑动中心 c，再用低温锐化。最小化跨视图交叉熵，教师路径停止梯度。学生更新后，再用指数移动平均更新教师参数。',
  ),
  formula: String.raw`\begin{aligned}p_t&=\operatorname{softmax}((g_t-c)/\tau_t)\\p_s&=\operatorname{softmax}(g_s/\tau_s)\\L&=-\sum_j p_{t,j}\log p_{s,j}\\\theta_t&\leftarrow m\theta_t+(1-m)\theta_s\end{aligned}`,
  walk: t(
    'Suppose one teacher weight is 2 and the updated student weight is 6. At momentum 0.9 the teacher moves only to 2.4. At 0.99 it moves to 2.04. This is averaging parameters. The running center separately averages output statistics.',
    '假设教师某个权重为 2，更新后的学生权重为 6。动量取 0.9 时教师只移到 2.4。取 0.99 时移到 2.04。这是在平均参数。滑动中心另对输出统计量求平均。',
  ),
  experiment: t(
    'Table 2 evaluates frozen ImageNet features with both nearest-neighbor voting and a trained linear layer. DINO ViT-S with 16-pixel patches scores 77.0% in the linear test versus 79.8% for supervised ViT-S. Switching to 8-pixel patches brings the DINO linear result to 79.7%.',
    '表 2 对冻结的 ImageNet 特征分别做近邻投票和线性层评测。16 像素图块的 DINO ViT-S 线性结果为 77.0%，监督版 ViT-S 为 79.8%。DINO 改用 8 像素图块后线性结果升至 79.7%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which features work well with a neighbor vote?', '哪些特征适合近邻投票？'),
    metric: t('ImageNet nearest-neighbor accuracy', 'ImageNet 近邻准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('ViT-S/16', 'ViT-S/16'), 74.5],
      [t('ViT-B/16', 'ViT-B/16'), 76.1],
      [t('ViT-B/8', 'ViT-B/8'), 77.4],
      [t('ViT-S/8', 'ViT-S/8'), 78.3],
    ],
    pair: [0, 3],
    at: t(
      'Table 2, DINO rows, k-NN column. S and B denote different model sizes.',
      '表 2，DINO 各行的 k 近邻列。S、B 是不同规模。',
    ),
  },
  interpretation: t(
    'Within ViT-S, smaller patches gain 3.8 points on the neighbor test. For ViT-B the throughput listed in the same table falls from 312 to 63 images per second as patch side halves. Model size and patch size both matter.',
    'ViT-S 内部，缩小图块在近邻评测上提升 3.8 个点。ViT-B 的图块边长减半时，同表所列吞吐量从每秒 312 张降至 63 张。模型规模和图块大小都重要。',
  ),
  caveat: t(
    'Agreement alone allows a constant output for every image. Centering and sharpening counter different collapse tendencies. A nearest-neighbor classifier still needs labels for its reference examples.',
    '只要求一致，所有图都输出同一结果也能达标。居中与锐化抵消不同的坍缩趋势。近邻分类器仍需参考样本的标签。',
  ),
  next: {
    title: 'A Simple Framework for Contrastive Learning of Visual Representations',
    url: 'https://proceedings.mlr.press/v119/chen20j/chen20j.pdf',
    guide: 'simple-framework-contrastive-learning-visual',
    where: t(
      'SimCLR, Algorithm 1 and the contrastive normalization',
      'SimCLR 的算法 1 与对比归一化',
    ),
    lesson: t(
      'Both methods ask views to agree. SimCLR normalizes over other views in a batch. DINO compares distributions over output coordinates. Identify what the denominator sums over in each case.',
      '两种方法都要求视图一致。SimCLR 在批内其他视图上归一化。DINO 比较输出坐标上的分布。可逐一找出分母在对什么求和。',
    ),
  },
  checks: [
    [
      t(
        'Does m = 1 let the teacher learn from a new student update?',
        'm = 1 时教师能学到学生刚更新的内容吗？',
      ),
      t(
        'No. The student coefficient becomes zero. The teacher’s weights remain unchanged at this step.',
        '不能。学生系数为零。这一步教师权重保持不变。',
      ),
    ],
    [
      t(
        'Why not let gradients update both sides of the same cross-entropy?',
        '为什么不让同一交叉熵的梯度同时更新两侧？',
      ),
      t(
        'The teacher provides a slower target. Updating it directly with the student loss would change that time scale and the training dynamics.',
        '教师提供变化较慢的目标。若用学生损失直接更新教师，就改变了时间尺度和训练动力学。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 1, the multi-crop objective in Section 3 and Table 2 on p. 5.',
    '算法 1、第 3 节多裁剪目标与第 5 页表 2。',
  ),
  model: trace(
    'experiment',
    t('How much of today’s student reaches the teacher?', '学生的最新变化有多少传给教师？'),
    t('Momentum m', '动量 m'),
    t(
      'One teacher coordinate starts at 2 and the new student coordinate is 6. Change momentum for a single update. The endpoints are limiting cases.',
      '教师某一坐标从 2 开始，学生新坐标为 6。调一次更新的动量。两个端点是极限情况。',
    ),
    7,
    [0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1.0],
    { label: t('Old contribution', '原有贡献'), tex: String.raw`2\cdot @x`, compute: (x) => 2 * x },
    {
      label: t('New contribution', '新增贡献'),
      tex: String.raw`6(1-@x)`,
      compute: (x, _a) => 6 * (1 - x),
    },
    {
      label: t('Updated teacher', '更新后教师'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
