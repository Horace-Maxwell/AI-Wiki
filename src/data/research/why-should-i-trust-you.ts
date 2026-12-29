import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'why-should-i-trust-you',
  edition: 'KDD 2016 · arXiv 1602.04938v3',
  question: t('Did the classifier recognize the wolf or the snow?', '分类器认出的是狼，还是雪？'),
  baseline: t(
    'A photograph of a wolf on snow receives the expected label. That one correct decision is compatible with two stories. Perhaps the classifier recognized the animal. Perhaps it used the background. A local explanation asks which visible pieces influence the score near this example.',
    '雪地上的狼被分对了。这个正确判断至少有两种解释。分类器也许认出了动物，也许利用了背景。局部解释追问，在这个样本附近，哪些可见部分会影响分数。',
  ),
  mechanism: t(
    'Represent text by word presence or a picture by visible regions. Sample nearby variants z′ and map them back to model inputs z. Query the original model f. Fit a simple explanation g with larger weights π for closer examples, paying a complexity penalty Ω. A sparse linear explanation can highlight a few regions even when f is nonlinear.',
    '文本可以用词是否出现表示，图像可以用区域是否可见表示。抽取邻近变体 z′，还原为模型输入 z，查询原模型 f。给更近样本更高权重 π，拟合简单解释 g，并支付复杂度惩罚 Ω。即使 f 是非线性，稀疏线性解释也能突出少量区域。',
  ),
  formula: String.raw`\begin{aligned}\hat g&=\arg\min_{g\in G}\sum_z\pi_x(z)(f(z)-g(z'))^2+\Omega(g)\\g(z')&=b+\sum_j w_jz'_j\end{aligned}`,
  walk: t(
    'Keep just one binary region. In a toy unpenalized fit, suppose the mean model score is 0.8 with the region visible and 0.3 without it. The local intercept is 0.3 and the region coefficient 0.5. If hiding it also removes a leg, the interpretation is already ambiguous.',
    '只留一个二元区域。在无惩罚教学拟合中，假设可见时模型均分为 0.8，遮住时为 0.3。局部截距为 0.3，区域系数为 0.5。若遮挡时也移除了一条腿，解释就已有歧义。',
  ),
  experiment: t(
    'Section 3.5 examines a text classifier with 94% held-out accuracy. A header word appears in 22% of training examples, 99% of those in one class. Separately, the authors deliberately construct a snow-reliant image classifier. They ask 27 people about it before and after showing explanations.',
    '第 3.5 节检查一个留出准确率为 94% 的文本分类器。一个头部词出现在 22% 的训练样本里，其中 99% 属于同一类。作者另行刻意构造依赖雪景的图像分类器，在展示解释前后询问 27 人。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How many participants trusted the flawed classifier?',
      '多少参与者信任这个有缺陷的分类器？',
    ),
    metric: t('Participants expressing trust', '表示信任的人数'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('Before explanation', '解释前'), 10.0],
      [t('After explanation', '解释后'), 3.0],
    ],
    pair: [0, 1],
    at: t(
      'Table 2, wolf and husky demonstration, the same group of 27 participants',
      '表 2，狼与哈士奇演示，同一组 27 名参与者',
    ),
  },
  interpretation: t(
    'Seven fewer people expressed trust. The number mentioning snow as a possible feature rose from 12 to 25. Those are aggregate before-and-after counts. They do not identify which individuals switched answers.',
    '表示信任的人少了七个。提到雪可能是特征的从 12 人增至 25 人。这些是前后汇总计数，看不出具体哪些人改变答案。',
  ),
  caveat: t(
    'A linear fit can fail near a sharp boundary. Artificially hidden regions may produce unrealistic inputs. Check the weighted fit error, vary the neighborhood and compare with real photographs before claiming the explanation generalizes.',
    '边界急转时线性拟合可能失准。人为遮住区域也可能制造不真实输入。应检查加权拟合误差，改变邻域，并与真实照片比较，再判断解释能否推广。',
  ),
  next: {
    title: 'A Unified Approach to Interpreting Model Predictions',
    url: 'https://arxiv.org/pdf/1705.07874v2',
    guide: 'unified-approach-interpreting-model-predictions',
    where: t(
      'SHAP, additive feature attribution and Kernel SHAP',
      'SHAP，加性特征归因与 Kernel SHAP',
    ),
    lesson: t(
      'Both can fit a simple additive model. SHAP specifies a coalition-weighting rule linked to Shapley values. LIME’s neighborhood instead reflects choices about similarity and interpretability.',
      '两者都能拟合简单加性模型。SHAP 指定与沙普利值相关的特征子集加权规则。LIME 的邻域则取决于对相似性和可解释性的选择。',
    ),
  },
  checks: [
    [
      t(
        'Can a negative coefficient prove that removing the feature causes a better outcome in the world?',
        '负系数能证明现实中去掉该特征会改善结果吗？',
      ),
      t(
        'It describes a fitted response of the model to constructed inputs. A real intervention requires a separate causal argument.',
        '它描述模型对构造输入的拟合响应。现实干预需要独立的因果论证。',
      ),
    ],
    [
      t('Why repeat an explanation with different random draws?', '为什么换不同随机抽样重做解释？'),
      t(
        'A coefficient supported by very few nearby examples can change sign or disappear. Repetition reveals sampling instability.',
        '只由很少邻近样本支持的系数可能变号或消失。重复可以暴露抽样的不稳定性。',
      ),
    ],
  ],
  locations: t(
    'Local objective in Section 3, Section 3.5 on text, Table 2 on p. 9.',
    '第 3 节局部目标、第 3.5 节文本例子与第 9 页表 2。',
  ),
  model: trace(
    'experiment',
    t('Can locality change a coefficient’s sign?', '局部权重能让系数变号吗？'),
    t('Relative weight', '相对权重'),
    t(
      'Use visible-region score 0.8. Hidden-region observations score 0.3 and 0.95. Change the weight of the first relative to the second, fixed at one. Fit a binary predictor with intercept and no penalty.',
      '可见区域时得分 0.8。遮住时两个观测得分 0.3 和 0.95。第二个权重固定为一，改变第一个的相对权重。拟合带截距、无惩罚的二元预测器。',
    ),
    7,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0],
    {
      label: t('Weighted sum', '加权和'),
      tex: String.raw`0.3\cdot @x+0.95`,
      compute: (x) => 0.3 * x + 0.95,
    },
    {
      label: t('Intercept', '截距'),
      tex: String.raw`\frac{@a}{@x+1}`,
      compute: (x, a) => a / (x + 1),
    },
    {
      label: t('Region coefficient', '区域系数'),
      tex: String.raw`0.8-@b`,
      compute: (_x, _a, b) => 0.8 - b,
    },
  ),
} satisfies Review;
