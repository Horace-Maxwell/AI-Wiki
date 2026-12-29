import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'gender-shades',
  edition: 'PMLR 81, 2018',
  question: t(
    'How can a 6.3% overall error coexist with 20.8% in one group?',
    '整体错误率只有 6.3%，一个组怎么会达到 20.8%？',
  ),
  baseline: t(
    'A headline accuracy gives every image one vote. When the test set contains many easy cases, the average can conceal a difficult subset. Gender Shades asks how errors are distributed when the researchers cross the benchmark’s binary gender labels with its annotated skin-tone categories.',
    '总体准确率让每张照片投一票。测试集若有许多容易的样例，平均数就会掩盖困难的子集。《性别色差》把基准中的二元性别标签与标注的肤色分组交叉，检查错误如何分布。',
  ),
  mechanism: t(
    'For disjoint groups, write n for image count, m for mistakes, w for the fraction of the test set and e for the within-group error rate. Weight each e by w to recover the overall rate. Divide that contribution by the total error rate to find the group’s share of mistakes when the denominator is positive.',
    '对互不相交的组，n 是图片数，m 是错误数，w 是该组占测试集的比例，e 是组内错误率。把每个 e 按 w 加权就能还原整体错误率。总错误率大于零时，用各组贡献除以总错误率就得到该组占全部错误的份额。',
  ),
  formula: String.raw`\begin{aligned}e_g&=m_g/n_g,\qquad w_g=n_g/\sum_h n_h\\e&=\sum_g w_g e_g\\\frac{m_g}{\sum_h m_h}&=\frac{w_g e_g}{e}\end{aligned}`,
  walk: t(
    'In a fictional test, 20 images in one slice have 4 errors and the other 80 have 1. The smaller slice has a 20% error rate. It accounts for 80% of the mistakes. The full sample error is only 5%. Three denominators tell three different stories.',
    '虚构测试中，一组 20 张照片错 4 张，另外 80 张错 1 张。小组组内错误率为 20%，却占全部错误的 80%。整个样本错误率只有 5%。三个分母回答三个问题。',
  ),
  experiment: t(
    'The authors evaluated three commercial systems on the Pilot Parliaments Benchmark of official portraits. In their historical binary classification task, images labeled darker female made up 21.3% of the benchmark and accounted for 61.0% to 72.4% of mistakes across systems. The labels describe the study’s coding scheme and cannot establish anyone’s identity.',
    '作者用各国议员的官方肖像组成 Pilot Parliaments Benchmark，评测三套当时的商用系统。在这项二元分类任务中，标为较深肤色女性的图像占 21.3%，在各系统中却占全部错误的 61.0% 至 72.4%。这些标签描述研究使用的编码方式，无法据此确定任何人的身份认同。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What did the four slices reveal in one system?', '同一系统分成四组后看到了什么？'),
    metric: t('Within-group classification error', '组内分类错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Lighter male', '较浅肤色男性'), 0.0],
      [t('Lighter female', '较浅肤色女性'), 1.7],
      [t('Darker male', '较深肤色男性'), 6.0],
      [t('Darker female', '较深肤色女性'), 20.8],
    ],
    pair: [0, 3],
    at: t(
      'Table 4, Microsoft row, PPB error rate, historical study labels',
      '表 4，微软系统 PPB 错误率行，沿用历史研究标签',
    ),
  },
  interpretation: t(
    'The largest observed gap in this row is 20.8 points. Zero observed errors in a finite slice does not imply zero risk. The group with the highest rate here also had rates of 34.5% and 34.7% for Face++ and IBM in the same table.',
    '这行最大实测差距为 20.8 个百分点。有限样本里没观察到错误不能推出零风险。同表中，此处错误率最高的组在 Face++ 和 IBM 上分别为 34.5% 与 34.7%。',
  ),
  caveat: t(
    'This audit concerns historical versions and one narrow task. The portraits, binary labels and grouping conventions limit generalization. An error gap alone does not establish a cause, and accuracy cannot decide whether an application is appropriate.',
    '审计只涵盖当时版本和一项狭窄任务。肖像类型、二元标签与分组约定限制了推广范围。错误差距本身不能证明成因，准确率也无法决定某个用途是否合适。',
  ),
  next: {
    title: 'Model Cards for Model Reporting',
    url: 'https://arxiv.org/pdf/1810.03993v2',
    guide: 'model-cards-model-reporting',
    where: t('Model Cards, Section 5.1 and Figure 2', '《模型卡》第 5.1 节和图 2'),
    lesson: t(
      'The smile example distinguishes false discoveries from missed cases. When documenting a gap, specify who enters the denominator and whether the error means a missed positive or an incorrect positive prediction.',
      '微笑示例区分误发现与漏报。记录差距时要说清谁进入分母，错误是漏掉了正例，还是把负例误判成正例。',
    ),
  },
  checks: [
    [
      t(
        'Can the headline improve even when every group’s error stays fixed?',
        '每组错误率都不变，总体指标还能改善吗？',
      ),
      t(
        'Yes. Increasing the share of a lower-error group lowers the weighted average. Compare fixed group mixtures when asking whether performance changed.',
        '能。错误率低的组占比上升，加权均值就会下降。判断表现是否改变时应比较固定的组别构成。',
      ),
    ],
    [
      t(
        'Would taking the simple average of four rates recover the headline?',
        '把四个比率直接平均就能还原总体数吗？',
      ),
      t(
        'Only under equal group sizes or a numerical coincidence. The simple mean weights groups equally. The headline weights individual images equally.',
        '仅在组别等大或数值碰巧相同时成立。直接平均给每组同样权重，总体数则给每张照片同样权重。',
      ),
    ],
  ],
  locations: t(
    'Table 4 on p. 9 and Sections 4.4 and 4.7 on error shares and image conditions.',
    '第 9 页表 4、第 4.4 和 4.7 节关于错误份额与图像条件的讨论。',
  ),
  model: trace(
    'experiment',
    t('Can the headline move while the model stays still?', '模型不变，总体数能变多少？'),
    t('Images in first slice', '第一组图片数'),
    t(
      'Use two fictional slices with fixed error rates of 20% and 1.25%. Allocate 100 images between them. The sum of their expected mistakes is also the overall error percentage.',
      '虚构两组，错误率固定为 20% 和 1.25%。在两组间分配 100 张图。预计错误数之和在数值上也等于整体错误百分数。',
    ),
    3,
    [0.0, 5.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0],
    {
      label: t('First expected errors', '第一组预计错误数'),
      tex: String.raw`0.2\cdot @x`,
      compute: (x) => 0.2 * x,
    },
    {
      label: t('Other expected errors', '其余预计错误数'),
      tex: String.raw`0.0125(100-@x)`,
      compute: (x, _a) => 0.0125 * (100 - x),
    },
    {
      label: t('Overall error (%)', '整体错误率（%）'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
