import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'model-cards-model-reporting',
  edition: 'FAT* 2019 · arXiv 1810.03993v2',
  question: t(
    'If the detector says someone is smiling, how often is it wrong?',
    '检测器说有人在微笑，这句话有多常出错？',
  ),
  baseline: t(
    'A photo organizer might use a model to find pictures worth reviewing. Someone might then mistake the same model for a measure of happiness. The proposed model card puts intended uses, excluded uses and observed errors next to the model, so a reader can judge whether a reported score fits a particular decision.',
    '相册程序可能用模型找出值得回看的照片。有人却可能把同一模型当作幸福感的度量。模型卡建议把预期用途、排除用途和实测错误与模型一同交付，好让读者判断已有分数是否适用于眼前的决定。',
  ),
  mechanism: t(
    'For a threshold τ, call scores at or above it positive. A false positive is a negative case flagged positive. Divide the count by all actual negatives for the false positive rate, or by all positive predictions for the false discovery rate. The latter answers the opening question whenever there are any positive predictions.',
    '设阈值为 τ，分数达到或超过它就判为正。假正例是被判成正的负例。拿它除以全部真实负例，得到假正率。除以全部预测为正的样本，得到误发现率。只要有正预测，后者就回答了开头的问题。',
  ),
  formula: String.raw`\begin{aligned}\hat y_i&=\mathbf1\{s_i\ge\tau\}\\\mathrm{FPR}&=\frac{FP}{FP+TN},\quad\mathrm{FDR}=\frac{FP}{FP+TP}\\\mathrm{FNR}&=\frac{FN}{FN+TP}\end{aligned}`,
  walk: t(
    'In an invented collection of 100 images, 20 have a labeled smile. At threshold 0.5 the model finds 15 of those and flags 8 others. The false positive rate is 8/80 = 10%. The false discovery rate is 8/23, about 34.8%. The missed-smile rate is 5/20 = 25%.',
    '虚构的 100 张图里有 20 张标了微笑。阈值 0.5 时，模型找到其中 15 张，又误报 8 张。假正率是 8/80 = 10%，误发现率为 8/23，约 34.8%。漏掉微笑的比例为 5/20 = 25%。',
  ),
  experiment: t(
    'The nine reporting areas cover model details, intended use, factors, metrics, evaluation and training data, quantitative analyses, ethics and caveats. Figure 2 uses CelebA, a 0.5 threshold and bootstrap intervals. The authors highlight higher false discovery rates for older men. Figure 3 documents two versions of a text toxicity model.',
    '九项内容涵盖模型细节、预期用途、影响因素、指标、评测与训练数据两项、定量分析、伦理和注意事项。图 2 用 CelebA、0.5 阈值和自助法区间。作者特别指出老年男性组的误发现率较高。图 3 记录了两个版本的文本毒性模型。',
  ),
  comparison: {
    kind: 'example',
    title: t('How many predicted smiles would be mistakes?', '预测为微笑的照片里有多少判错？'),
    metric: t('False discovery rate', '误发现率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('τ = 0.2', 'τ = 0.2'), 43.75],
      [t('τ = 0.4', 'τ = 0.4'), 38.46],
      [t('τ = 0.5', 'τ = 0.5'), 34.78],
      [t('τ = 0.7', 'τ = 0.7'), 23.53],
      [t('τ = 0.8', 'τ = 0.8'), 14.29],
    ],
    pair: [0, 4],
    at: t(
      'Fictional scores. For integer j = 10τ, TP = 20 − j and FP = 18 − 2j',
      '虚构分数。取整数 j = 10τ，TP = 20 − j，FP = 18 − 2j',
    ),
  },
  interpretation: t(
    'A threshold of 0.8 gives only 2 false flags but retains 12 of the 20 smiles. Lowering false discoveries comes at a cost in missed cases. A useful report names the threshold, both counts and the purpose for which they matter.',
    '阈值 0.8 时只误报 2 张，却也只保留 20 张微笑中的 12 张。减少误发现会漏掉更多图。实用报告要写明阈值、两类计数，以及为何这个用途在意它们。',
  ),
  caveat: t(
    'The two cards illustrate documentation practice. They supply no trial of how documentation changes decisions. A card can inherit label errors and selective reporting. It needs an owner, version information and access to supporting evidence.',
    '两张卡示范文档写法，没有试验文档会怎样改变决策。卡片也会继承标签错误和选择性汇报。需要明确负责人、版本和可追查的证据。',
  ),
  next: {
    title: 'Datasheets for Datasets',
    url: 'https://arxiv.org/pdf/1803.09010v8',
    guide: 'datasheets-datasets',
    where: t('Datasheets for Datasets, Section 3', '《数据集说明书》第 3 节'),
    lesson: t(
      'A model card can report how often the detector missed a labeled smile. A datasheet should explain what annotators were asked to label, what images were collected and which were left out.',
      '模型卡可以报告漏掉多少标为微笑的照片。数据集说明书应交代标注者接到什么任务、收集了哪些图像、排除了哪些。',
    ),
  },
  checks: [
    [
      t(
        'Is a zero false discovery rate guaranteed if the model flags nothing?',
        '模型一张也不标，误发现率就一定是零吗？',
      ),
      t(
        'With no predicted positives the denominator is zero. Mark the rate undefined and show the count of missed positives.',
        '没有正预测，分母为零。应标明该比率未定义，同时给出漏报的正例数。',
      ),
    ],
    [
      t(
        'Would the smile labels justify conclusions about emotion?',
        '微笑标签足以支持情绪结论吗？',
      ),
      t(
        'The example card excludes that use. A visible expression annotation does not establish what the person feels.',
        '示例卡排除了这一用途。对可见表情的标注不能确定一个人的内心感受。',
      ),
    ],
  ],
  locations: t(
    'Section 4 on reporting, threshold discussion on p. 5, Section 5 and Figures 2–3, Section 6 on limitations.',
    '第 4 节报告内容、第 5 页阈值讨论、第 5 节与图 2–3、第 6 节局限。',
  ),
  model: trace(
    'argument',
    t('Which errors remain after raising the threshold?', '提高阈值后留下哪些错误？'),
    t('Threshold in tenths', '阈值档位（十分位）'),
    t(
      'Move the threshold in tenths. Of 20 labeled smiles, one more is missed per step. False flags among 80 other images fall by two per step, starting at 18 when the index is zero.',
      '按十分位提高阈值。在 20 张微笑中，每提高一档多漏一张。其余 80 张的误报数从第零档的 18 张开始，每档减少两张。',
    ),
    4,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
    { label: t('True positives', '真正例'), tex: String.raw`20-@x`, compute: (x) => 20 - x },
    {
      label: t('False positives', '假正例'),
      tex: String.raw`18-2\cdot @x`,
      compute: (x, _a) => 18 - 2 * x,
    },
    {
      label: t('False discoveries (%)', '误发现率（%）'),
      tex: String.raw`\frac{100\cdot @b}{@a+@b}`,
      compute: (_x, a, b) => (100 * b) / (a + b),
    },
  ),
} satisfies Review;
