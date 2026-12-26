import { t, type Review } from './review';

export default {
  id: 'deepseek-r1',
  edition: 'arXiv 2501.12948v1',
  question: t(
    'Did the model learn more, or did it get more chances to answer?',
    '模型真的多学了东西，还是多答了几次？',
  ),
  baseline: t(
    'Give a model a contest problem with a checkable final answer. You can show it a worked solution, or ask for a group of attempts and grade them. R1-Zero explored the second route from a pretrained base, with rules for correctness and format. The later R1 also used examples and more training stages.',
    '给模型一道能核对最终答案的竞赛题。可以示范一份解答，也可以让它先答一组，再分别打分。R1-Zero 从预训练底座出发，按第二条路试验，用规则判正确性和格式。后来的 R1 还用了示范和更多训练阶段。',
  ),
  mechanism: t(
    'GRPO compares attempts at the same question. Subtract the group mean reward from each reward rᵢ and divide by the group standard deviation. The resulting advantage Aᵢ says how that attempt did relative to its peers. It weights a clipped policy update with a separate penalty for drifting from a reference. This is only the advantage term.',
    'GRPO 把同题作答放在一起比。每份奖励 rᵢ 减去组内平均值，再除以组内标准差。得到的优势 Aᵢ 表示这份答案比同组表现好多少。它给裁剪过的策略更新加权，另外还有偏离参考模型的惩罚。下面只写优势这一项。',
  ),
  formula: String.raw`A_i=\frac{r_i-\bar r}{\operatorname{std}(r_1,\ldots,r_G)}`,
  walk: t(
    'Use a teaching group with rewards [1, 1, 0, 0]. The mean is 0.5 and the population standard deviation is 0.5, giving advantages [+1, +1, −1, −1]. With [1, 1, 1, 1] the formula divides by zero. A program must handle this case, for example by giving that group zero relative signal.',
    '取教学例子 [1, 1, 0, 0]，均值 0.5，按总体公式算的标准差也为 0.5，四个优势为 [+1, +1, −1, −1]。换成 [1, 1, 1, 1]，公式会除以零。程序要处理这个边界，例如把这组的相对信号设为零。',
  ),
  experiment: t(
    'In Figure 2 the authors average 16 samples per AIME 2024 question to track R1-Zero during training. They report a rise from 15.6% to 71.0%. Table 2 asks a different question at evaluation time. It gives no matched hardware timings. It compares expected single-answer success (pass@1) with voting across 64 answers (cons@64).',
    '图 2 跟踪 R1-Zero 的训练过程，每道 AIME 2024 题抽 16 份答案取平均。作者报告成绩从 15.6% 升到 71.0%。表 2 没有给出同硬件的计时。它换到评测阶段，对比单次回答的平均成功率 pass@1 和汇总 64 份答案投票的 cons@64。',
  ),
  comparison: {
    kind: 'reported',
    title: t('One answer or a vote of 64?', '答一次，还是答 64 次再投票？'),
    metric: t('AIME 2024 accuracy', 'AIME 2024 准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('o1-0912 · 1', 'o1-0912 · 单次'), 74.4],
      [t('R1-Zero · 1', 'R1-Zero · 单次'), 71.0],
      [t('o1-0912 · 64', 'o1-0912 · 64 票'), 83.3],
      [t('R1-Zero · 64', 'R1-Zero · 64 票'), 86.7],
    ],
    pair: [1, 3],
    at: t(
      'Table 2. Compare within one model to study voting. To compare models, match the answer rule. Token counts and latency may still differ.',
      '表 2。看投票效果就固定模型。比模型要统一答题规则。即便如此，词元数和延迟也可能不同。',
    ),
  },
  interpretation: t(
    'On a single draw R1-Zero trails the listed o1-0912 result by 3.4 points. With voting it leads by 3.4. For R1-Zero the 15.7-point difference between rules comes from how answers are collected and selected. The weights stayed fixed for that comparison.',
    '只抽一次，R1-Zero 比表中的 o1-0912 低 3.4 个百分点。改成投票，反而高 3.4 个百分点。R1-Zero 跨两种规则的 15.7 个百分点差距来自收集和挑选答案的方式，这组对照里模型权重没变。',
  ),
  caveat: t(
    'Voting can amplify a shared mistake. A correct number can hide an invalid argument. And the 79.8% pass@1 reported for DeepSeek-R1 belongs to another training recipe, including a cold start and supervised examples. It cannot measure the effect of a single GRPO update.',
    '投票也会放大共同错误，数字答对了，推理仍可能有漏洞。DeepSeek-R1 的 79.8% 单次成绩来自另一套训练流程，其中有冷启动和监督示例。这个分数无法衡量一次 GRPO 更新的作用。',
  ),
  next: {
    title: 's1: Simple test-time scaling',
    url: 'https://arxiv.org/pdf/2501.19393v1',
    where: t(
      'Muennighoff et al., 2025, abstract and budget forcing experiment',
      'Muennighoff 等，2025 年，摘要与推理预算控制实验',
    ),
    lesson: t(
      'Instead of asking many times, this experiment changes how long a single answer can run. To compare the two approaches, count total generated tokens as well as correct answers.',
      '这项实验改变单次作答可以持续多久。拿它和多次作答比较时，除了数答对几题，也要数总共生成了多少词元。',
    ),
  },
  checks: [
    [
      t(
        'If you average 16 scored draws, are you estimating pass@16?',
        '给 16 份答案打分再平均，估计的是 pass@16 吗？',
      ),
      t(
        'No. The average estimates the chance a single draw succeeds. Pass@16 asks if at least one succeeds. A vote selects an answer without knowing which is right.',
        '平均值估计单次抽样成功的概率。pass@16 问至少有一次成功吗。投票在不知道对错的前提下挑出一份答案。',
      ),
    ],
    [
      t(
        'Add ten to all four rewards. Does the group advantage change?',
        '四个奖励都加十，组内优势变吗？',
      ),
      t(
        'No. The mean rises by ten too, and the spread stays the same. Cross-question differences in raw reward can disappear in the normalization.',
        '不变。均值也加十，离散程度不变。不同题目之间原始分数的差距可能被归一化消去。',
      ),
    ],
  ],
  locations: t(
    '§§2.2.1–2.2.4 for GRPO, rules and Figure 2. Table 2 for R1-Zero. §2.3 and §3.1 for the separate R1 recipe and evaluation.',
    '第 2.2.1–2.2.4 节给出 GRPO、规则和图 2。R1-Zero 对照见表 2。R1 的独立流程与评测见第 2.3、3.1 节。',
  ),
} satisfies Review;
