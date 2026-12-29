import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'calibration-modern-neural-networks',
  edition: 'ICML 2017 · arXiv 1706.04599v2',
  fullText: 'https://arxiv.org/pdf/1706.04599v2',
  question: t(
    'If a model says 90% certain a hundred times, how often should it be right?',
    '模型一百次说有九成把握，应该对几次？',
  ),
  baseline: t(
    'Look at a large collection of answers all assigned confidence near 0.9. If roughly nine in ten are correct, that level is well calibrated. An accurate classifier can still be overconfident, and a calibration change can help without changing a single predicted class.',
    '看许多置信度接近 0.9 的答案。如果大约十次对九次，这一档就校准得不错。准确的分类器也可能过于自信。即使一个预测类别都不改，校准也可以改善。',
  ),
  mechanism: t(
    'Group examples into bins B by maximum predicted probability. Within each nonempty bin compare the fraction correct with the average reported confidence. Expected calibration error (ECE) weights absolute gaps by bin frequency. Temperature scaling fits one positive T on held-out validation labels by minimizing negative log likelihood, then divides logits by T before softmax.',
    '按最大预测概率把样本分到各箱 B。每个非空箱内比较实际正确比例与平均报告置信度。期望校准误差（ECE）按各箱频率加权绝对差。温度缩放在留出验证标签上最小化负对数似然，拟合一个正数 T，再将分数除以 T 后做 softmax。',
  ),
  formula: String.raw`\begin{aligned}{\rm ECE}&=\sum_{m:|B_m|>0}\frac{|B_m|}{n}|\operatorname{acc}(B_m)-\operatorname{conf}(B_m)|\\p_i(T)&=\frac{\exp(z_i/T)}{\sum_j\exp(z_j/T)}\\T^*&=\arg\min_{T>0}-\sum_{k\in{\rm val}}\log p_{k,y_k}(T)\end{aligned}`,
  walk: t(
    'A bin of 80 examples has accuracy 0.75 and confidence 0.90. Another 20 have accuracy 0.5 and confidence 0.55. ECE is 0.8 × 0.15 + 0.2 × 0.05 = 0.13. The unweighted mean of gaps would give 0.10 and understate the larger bin’s contribution.',
    '一箱有 80 个样本，准确率 0.75、置信度 0.90。另 20 个准确率 0.5、置信度 0.55。ECE 为 0.8 × 0.15 + 0.2 × 0.05 = 0.13。绝对差的简单平均是 0.10，会低估大箱的贡献。',
  ),
  experiment: t(
    'Table 1 uses 15 bins on the reported test sets. For ResNet-110 on CIFAR-100, temperature scaling and vector scaling give similar ECE. On ImageNet with ResNet-152, temperature scaling changes ECE from 5.48% to 1.86%. These percentages describe calibration gaps.',
    '表 1 在所报测试集使用 15 个箱。CIFAR-100 的 ResNet-110 上，温度缩放与向量缩放得到相近的 ECE。ImageNet 的 ResNet-152 上，温度缩放使 ECE 从 5.48% 变为 1.86%。这些百分数描述校准偏差。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much can one fitted number change calibration?',
      '只拟合一个数能改变多少校准误差？',
    ),
    metric: t('CIFAR-100 ECE', 'CIFAR-100 的 ECE'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Uncalibrated', '未校准'), 16.53],
      [t('Histogram binning', '直方图分箱'), 2.66],
      [t('Isotonic', '保序回归'), 4.99],
      [t('Vector scaling', '向量缩放'), 1.32],
      [t('Temperature', '温度缩放'), 1.26],
    ],
    pair: [0, 4],
    at: t(
      'Table 1, CIFAR-100 ResNet-110, 15 bins, selected methods',
      '表 1，CIFAR-100 的 ResNet-110，15 箱，选取部分方法',
    ),
  },
  interpretation: t(
    'ECE falls by 15.27 percentage points with temperature scaling. The predicted top class is unchanged because positive division preserves score order. This is a change in the meaning of the reported confidence.',
    '温度缩放使 ECE 降低 15.27 个百分点。除以正数保留分数次序，因此首选类别不变。改变的是报告置信度的含义。',
  ),
  caveat: t(
    'Binning can hide variation within a group. The fitting loss and the binned evaluation metric differ. New data distributions, class-specific errors or a small validation sample can weaken the result. Check calibration again after deployment conditions change.',
    '分箱会遮住组内差异。拟合损失与分箱评测指标不同。新数据分布、特定类错误或验证集过小都可能削弱效果。部署条件变化后应重新检查校准。',
  ),
  next: {
    title: 'Distilling the Knowledge in a Neural Network',
    url: 'https://arxiv.org/pdf/1503.02531v1',
    guide: 'distilling-knowledge-neural-network',
    where: t(
      'Distillation, soft targets and temperature in Section 2',
      '蒸馏，第 2 节的软目标与温度',
    ),
    lesson: t(
      'Distillation changes a student’s training targets. Post-hoc calibration tunes a scalar after the classifier is trained. The same temperature formula serves different objectives.',
      '蒸馏改变学生的训练目标。事后校准在分类器训练完后调一个标量。同一温度公式服务于不同目标。',
    ),
  },
  checks: [
    [
      t('Can positive and negative errors cancel in ECE?', 'ECE 中正负偏差会抵消吗？'),
      t(
        'Across bins the absolute values prevent cancellation. Inside one bin, overconfidence and underconfidence can already cancel in the averages.',
        '跨箱时绝对值防止抵消。单箱内部过度与不足的信心却可能在求均值时抵消。',
      ),
    ],
    [
      t(
        'If every example receives the overall accuracy as confidence, is the classifier useful?',
        '若所有样本都把总体准确率当置信度，这个分数有用吗？',
      ),
      t(
        'It can give zero binned error on that sample yet fail to distinguish easy from difficult cases. Calibration and discrimination need separate checks.',
        '它在该样本上的分箱误差可以为零，却无法区分难易案例。校准与区分能力要分开检查。',
      ),
    ],
  ],
  locations: t(
    'Definition of ECE, Section 4 on temperature and Table 1 on p. 6.',
    'ECE 定义、第 4 节的温度与第 6 页表 1。',
  ),
  model: trace(
    'experiment',
    t('Why do bin sizes matter?', '箱里有多少样本为何重要？'),
    t('First group share', '第一组占比'),
    t(
      'Two population groups have fixed absolute gaps of 15 and 5 percentage points. Change the share of the first group and recompute the population-weighted gap.',
      '两个总体组的绝对差固定为 15 和 5 个百分点。改变第一组的占比，重算按总体加权的差距。',
    ),
    8,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('First weighted gap', '第一组加权差'),
      tex: String.raw`15\cdot @x`,
      compute: (x) => 15 * x,
    },
    {
      label: t('Second weighted gap', '第二组加权差'),
      tex: String.raw`5(1-@x)`,
      compute: (x, _a) => 5 * (1 - x),
    },
    { label: t('ECE (%)', '校准误差（%）'), tex: String.raw`@a+@b`, compute: (_x, a, b) => a + b },
  ),
} satisfies Review;
