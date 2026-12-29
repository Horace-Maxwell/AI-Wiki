import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'robust-de-anonymization-large-datasets',
  edition: 'arXiv cs/0610105v2',
  fullText: 'https://arxiv.org/pdf/cs/0610105v2',
  question: t(
    'Can a strong result on known records tell us how many people are exposed?',
    '已知在表内的记录上结果很强，能说明有多少人受到影响吗？',
  ),
  baseline: t(
    'When a data release contains a sample of a larger population, a plausible correspondence may be wrong because the true record was never published. Removing names still leaves sparse patterns. This paper separates a controlled study of records known to be present from a small external comparison.',
    '一份数据只抽取了总体的一部分。看似可信的对应也可能错误，因为真正的记录根本没发布。删去姓名，稀疏的行为模式仍然存在。这篇论文把已知在表内的受控研究和小规模外部比较分开。',
  ),
  mechanism: t(
    'For a release audit, let π be the fraction of cases actually present, s the probability of a correct flag among present cases and f the false-flag probability among absent ones. In a simplified binary audit with no misassignment within the present group, the chance that a flag is correct equals the true flags divided by all flags. This is a way to interpret a claim about exposure.',
    '做发布审计时，令 π 表示实际在表内的占比，s 表示在表内时正确标记的概率，f 表示不在表内时被误标的概率。用简化的二元审计，假设在表内的个案之间不会错配。标记为真的概率就是真标记数除以全部标记数。这给出了解读暴露风险的一种方法。',
  ),
  formula: String.raw`\begin{aligned}\mathbb E[T]&=N\pi s,\quad\mathbb E[F]=N(1-\pi)f\\P(\text{present}\mid\text{flag})&=\frac{\pi s}{\pi s+(1-\pi)f}\end{aligned}`,
  walk: t(
    'Imagine 10,000 audit cases with just 1% present. At sensitivity 90% there are 90 expected true flags. A 1% false-flag rate among 9,900 absent cases adds 99 false flags. Only about 47.6% of flags correspond to real inclusions. All these rates are invented.',
    '设有 10,000 个审计个案，只有 1% 在表内。灵敏度为 90% 时预计有 90 个真标记。9,900 个不在表内的个案若误标率为 1%，就会多出 99 个假标记。只有约 47.6% 的标记对应真实收录。这里所有比率都是假设值。',
  ),
  experiment: t(
    'In the Netflix Prize study the authors reported 99% unique identification in one controlled condition using perturbed information drawn from the dataset. They also tested absence by removing records. The external comparison involved a few dozen IMDb users and two reported matches. The authors explicitly warn against extrapolating a population rate from that sample.',
    '在 Netflix Prize 研究中，作者从数据集内部取得信息并加入扰动，在一种受控条件下报告了 99% 的唯一识别率。他们也移除记录来测试缺席情形。外部比较只涉及几十名 IMDb 用户，报告了两项匹配。作者明确警告不能据此推断总体比例。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'How does the share actually present change the meaning of a flag?',
      '实际收录比例如何改变标记的含义？',
    ),
    metric: t('Expected share of flags that are true', '标记中预计为真的占比'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('1% present', '收录 1%'), 47.62],
      [t('5% present', '收录 5%'), 82.57],
      [t('10% present', '收录 10%'), 90.91],
      [t('50% present', '收录 50%'), 98.9],
    ],
    pair: [0, 3],
    at: t(
      'Hypothetical binary audit, 90% sensitivity and 1% false-flag rate',
      '假设的二元审计，灵敏度 90%，误标率 1%',
    ),
  },
  interpretation: t(
    'Increasing prevalence changes the mix of true and false flags even at fixed conditional rates. The first and last cases are over 51 points apart. Neither estimates the proportion of real subscribers exposed by the release.',
    '条件比率不变，实际收录率仍会改变真假标记的比例。首尾相差超过 51 个百分点。两者都不能估计这次发布实际影响了多少订户。',
  ),
  caveat: t(
    'The toy audit ignores mistaken correspondences between two present records and differences in information quality. Real evidence can be selective and difficult to confirm. A privacy review must account for uncertainty and the harm of a false association as well as a correct disclosure.',
    '玩具审计忽略了两个在表记录之间的错配和信息质量差异。现实证据可能存在选择偏差，也很难确认。隐私审查既要考虑真实披露的损害，也要考虑不确定性和错误关联的损害。',
  ),
  next: {
    title: 'k-Anonymity: A Model for Protecting Privacy',
    url: 'https://dataprivacylab.org/dataprivacy/projects/kanonymity/kanonymity.pdf',
    guide: 'k-anonymity',
    where: t('k-Anonymity, Definition 3 and Section 4', '《k 匿名》定义 3 与第 4 节'),
    lesson: t(
      'A minimum group size concerns selected columns in one table. Sparse histories raise the prior question of whether those columns describe all the information a privacy review needs to consider.',
      '最小组规模针对一张表的指定列。面对稀疏历史记录，要先问这些列是否已涵盖隐私审查需要考虑的全部信息。',
    ),
  },
  checks: [
    [
      t(
        'Can a high sensitivity alone certify that few flags are false?',
        '灵敏度很高能保证误报很少吗？',
      ),
      t(
        'No. Even a small false-flag probability can matter when absent cases dominate. Both the denominator and the background prevalence are essential.',
        '不能。缺席个案占绝大多数时，很小的误报概率也会有影响。分母和基础收录率缺一不可。',
      ),
    ],
    [
      t(
        'Do two reported external matches establish a rate of exposure?',
        '报告了两个外部匹配就能确定暴露率吗？',
      ),
      t(
        'The sample was small and selective. Generalizing would require a defined population, a suitable sampling design and reliable verification of the outcome.',
        '样本很小且有选择性。要推广到总体，需要明确总体、合适的抽样设计和可靠的结果核实。',
      ),
    ],
  ],
  locations: t(
    'Section 5, sampling and absence on p. 12, external comparison and its scope on p. 16.',
    '第 5 节，第 12 页抽样与缺席检验，第 16 页外部比较及适用范围。',
  ),
  model: trace(
    'experiment',
    t('What if most cases are absent?', '如果绝大多数个案都不在表内呢？'),
    t('Present (%)', '收录率（%）'),
    t(
      'Use 10,000 fictional cases. Keep sensitivity at 90% and the false-flag rate at 1%. Vary the percentage present. All counts are expectations.',
      '使用 10,000 个虚构个案。灵敏度固定为 90%，误报率固定为 1%。改变实际收录的百分比。各计数均为期望值。',
    ),
    3,
    [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 75.0, 100.0],
    { label: t('True flags', '真标记'), tex: String.raw`90\cdot @x`, compute: (x) => 90 * x },
    { label: t('False flags', '假标记'), tex: String.raw`100-@x`, compute: (x, _a) => 100 - x },
    {
      label: t('True share (%)', '真标记占比（%）'),
      tex: String.raw`\frac{100\cdot @a}{@a+@b}`,
      compute: (_x, a, b) => (100 * a) / (a + b),
    },
  ),
} satisfies Review;
