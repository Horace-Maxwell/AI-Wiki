import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'graphcast',
  edition: 'arXiv 2212.12794v2',
  question: t(
    'Does beating a weather model on 90% of targets mean 90% less error?',
    '在 90% 的气象目标上胜出，误差就少了 90% 吗？',
  ),
  baseline: t(
    'A forecast can win by a fraction of a degree at many lead times and lose badly at one altitude. A count of wins gives each comparison one vote. To find the size of a win, choose one field, one pressure level if applicable and one forecast horizon.',
    '一份预报可能在许多时效上只准了零点几度，却在某个高度输得很大。统计胜场给每次比较一票。想知道赢多少，要选定一个物理量、适用时的一个气压层，以及一个预报时效。',
  ),
  mechanism: t(
    'GraphCast takes two weather states six hours apart. Each grid point holds 5 surface fields and 6 fields at 37 levels, or 227 values. An encoder moves features to a mesh with short and long connections. After 16 message-passing layers, a decoder returns a forecast to the grid. Feed that result back for the next step. For field errors e and normalized nonnegative weights w, a negative relative RMSE difference favors GraphCast.',
    'GraphCast 读取相隔六小时的两次天气状态。每个格点有 5 个地表量和 37 层上的 6 个量，共 227 个值。编码器把特征移到兼有长短连接的网格，经过 16 层消息传递后，解码器把预报送回经纬网。再把结果送入下一步。设场误差为 e、归一化非负权重为 w，相对均方根误差差值为负时，GraphCast 占优。',
  ),
  formula: String.raw`\begin{aligned}\hat X_{t+6}&=F_\theta(X_{t-6},X_t)\\E_M&=\sqrt{\sum_i w_i e_{Mi}^2},\qquad\sum_iw_i=1\\s&=(E_G-E_H)/E_H,\quad E_H>0\end{aligned}`,
  walk: t(
    'Suppose HRES has RMSE 5 and a competitor scores 4. The relative difference is −0.2, a 20% reduction. An RMSE of 4.99 also earns one win. A ten-day rollout takes 40 six-hour steps, so many scores come from related predictions.',
    '假设 HRES 的均方根误差为 5，另一模型为 4。相对差为 −0.2，即下降 20%。即使误差是 4.99，也一样计一胜。十天预报要推进 40 个六小时步长，很多分数来自相互关联的预测。',
  ),
  experiment: t(
    'Version 2 describes training on ERA5 from 1979 through 2017 and compares with HRES on 2018 forecasts. Training rollouts grew from 1 to 12 steps. Figure 2 covers 1,380 target combinations. GraphCast won 90.3% on RMSE, with 89.9% of all targets clearing the paper’s significance criterion of p ≤ 0.05.',
    '第 2 版用 1979 至 2017 年的 ERA5 训练，在 2018 年预报上与 HRES 比较。训练展开长度从 1 步增至 12 步。图 2 涵盖 1,380 种目标组合。GraphCast 在均方根误差上赢得 90.3%，其中达到论文显著性标准 p ≤ 0.05 的胜场占全部目标的 89.9%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much do upper levels affect the win rate?', '高空层对胜率影响多大？'),
    metric: t('Significant wins among retained targets', '保留目标中显著胜出的占比'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('All 1,380', '全部 1,380 项'), 89.9],
      [t('Without 50 hPa, 1,280', '去掉 50 百帕，余 1,280 项'), 96.9],
      [t('Without 50 and 100 hPa, 1,180', '去掉 50 和 100 百帕，余 1,180 项'), 99.7],
    ],
    pair: [0, 2],
    at: t(
      'Figure 2 discussion on pp. 5 and 7, nested subsets, same forecasts',
      '第 5、7 页图 2 讨论，逐步缩小评测范围，预报不变',
    ),
  },
  interpretation: t(
    'Dropping two levels raises the displayed share by 9.8 percentage points. The forecasts did not change. Many HRES wins were in the stratosphere, which received low weight during training.',
    '去掉两层后，占比提高 9.8 个百分点，预报值本身没变。HRES 的许多优势集中在训练权重较低的平流层。',
  ),
  caveat: t(
    'Neighbors in space and time share errors. The target count cannot be read as independent trials. A single smooth prediction can obtain low squared error while hiding several plausible storm tracks.',
    '时空邻近的目标会有相关误差，不能把目标数当作独立试验次数。一张平滑的预报图可能有很低的平方误差，却掩盖多条可能的风暴路径。',
  ),
  next: {
    title:
      'Physics Informed Deep Learning (Part I): Data-driven Solutions of Nonlinear Partial Differential Equations',
    url: 'https://arxiv.org/pdf/1711.10561v1',
    guide: 'physics-informed-deep-learning-part',
    where: t(
      'Physics Informed Deep Learning, Part I, Equation 3',
      '《物理信息深度学习》第一部分，式 3',
    ),
    lesson: t(
      'One model learns transitions by matching historical states. The other penalizes a known differential equation’s residual at chosen points. Ask what information each method needs between observations.',
      '一个模型靠拟合历史状态学习转移，另一个在选定点惩罚已知微分方程的残差。想想在观测之间各自需要什么信息。',
    ),
  },
  checks: [
    [
      t('Why might a low error forecast look blurry?', '为什么低误差预报可能显得模糊？'),
      t(
        'If a sharp front can arrive in two places, a squared-error predictor can lower expected loss by averaging those possibilities. The average spreads out the front.',
        '一条清晰的锋面可能出现在两个地方，平方误差预测器对两种可能取平均就能降低期望损失。平均会把锋面摊宽。',
      ),
    ],
    [
      t(
        'Can we compare a percentage win rate to a percentage error reduction?',
        '胜率百分比能和误差下降百分比直接比较吗？',
      ),
      t(
        'One counts how often the sign is favorable. The other measures the magnitude relative to a baseline. A complete comparison should inspect both and the fields of interest.',
        '一个数有多少次符号有利，另一个量相对基线的幅度。完整比较要同时看两者和真正关心的气象场。',
      ),
    ],
  ],
  locations: t(
    'Version 2, Figure 1 and pp. 3–4 on architecture and training, Figure 2 and pp. 5–7 on skill and target subsets.',
    '第 2 版图 1 与第 3–4 页架构和训练，图 2 与第 5–7 页预报评分和目标子集。',
  ),
  model: trace(
    'experiment',
    t('Which sign means an improvement?', '哪个符号代表进步？'),
    t('Second absolute error', '第二处绝对误差'),
    t(
      'Fix the reference RMSE at 5. Give two equally weighted locations errors of 1 and a distance you choose. Try to reach a tie. The output is the relative difference in percent.',
      '固定参照均方根误差为 5。两个位置等权，第一个误差为 1，第二个由你选择。试着找到平局。输出为相对差的百分数。',
    ),
    5,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 6.5, 7.0, 8.0, 9.0],
    {
      label: t('Mean square', '平方均值'),
      tex: String.raw`\frac{1+@x^2}{2}`,
      compute: (x) => (1 + x * x) / 2,
    },
    {
      label: t('Forecast RMSE', '预报均方根误差'),
      tex: String.raw`\sqrt{@a}`,
      compute: (_x, a) => Math.sqrt(a),
    },
    {
      label: t('Relative difference (%)', '相对差（%）'),
      tex: String.raw`100\frac{@b-5}{5}`,
      compute: (_x, _a, b) => (100 * (b - 5)) / 5,
    },
  ),
} satisfies Review;
