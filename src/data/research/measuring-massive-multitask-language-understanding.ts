import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'measuring-massive-multitask-language-understanding',
  edition: 'arXiv 2009.03300v1',
  question: t(
    'Whose questions count most in a single accuracy score?',
    '汇总准确率时，谁的题目权重最大？',
  ),
  baseline: t(
    'An arithmetic exam and a history exam need not contain the same number of questions. If you pool every answer before scoring, the longer exam has more influence. MMLU makes this choice visible by reporting both broad disciplines and a weighted aggregate.',
    '算术卷和历史卷未必一样长。先合并所有答案再评分，题多的科目影响就大。MMLU 同时列出学科大类和加权总分，让人能看到这种差别。',
  ),
  mechanism: t(
    'For each subject, form a prompt with up to five fixed examples. Present four choices and read the probabilities assigned to the answer letters A through D. Take the largest. With nₛ questions and cₛ correct in subject s, pooling gives each question equal weight. A subject average instead gives each cₛ/nₛ equal weight.',
    '每个科目的提示最多放五个固定示例。给四个选项，读答案字母 A 到 D 的概率，取最大者。科目 s 有 nₛ 题、答对 cₛ 题。合并计数时每道题等权。若先分科再平均，每个 cₛ/nₛ 才是等权的。',
  ),
  formula: String.raw`\begin{aligned}A_{\rm pooled}&=\frac{\sum_s c_s}{\sum_s n_s}\\A_{\rm macro}&=\frac1S\sum_s\frac{c_s}{n_s}\end{aligned}`,
  walk: t(
    'Suppose one subject has 10 correct out of 10 and another 45 out of 90. The pooled score is 55/100 = 55%. Giving the two subjects equal weight gives (100% + 50%)/2 = 75%. Neither calculation changed a single prediction.',
    '假设一科 10 题全对，另一科 90 题对 45 题。合并算是 55/100 = 55%。两科等权则是 (100% + 50%)/2 = 75%。两种算法没有改动任何一次预测。',
  ),
  experiment: t(
    'The first preprint lists 15,908 multiple-choice questions in 57 tasks. Five per subject form the few-shot pool. It lists 1,543 validation and 14,080 test questions. Table 1 uses the named GPT-3 API sizes. The uniform random baseline is one in four. The chart keeps that release’s labels and weights.',
    '第一版预印本列出 57 个任务、15,908 道选择题。每科五道用于少样本提示，验证集 1,543 道，测试集 14,080 道。表 1 区分 GPT-3 接口的不同规模。均匀猜测有四分之一机会答对。图表保留这一版的名称和权重。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Where did the aggregate rise?', '总分在哪一档明显上升？'),
    metric: t('Weighted accuracy', '加权准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Random', '随机'), 25.0],
      [t('Small', '小型'), 25.9],
      [t('Medium', '中型'), 24.9],
      [t('Large', '大型'), 26.0],
      [t('X-Large', '超大型'), 43.9],
    ],
    pair: [0, 4],
    at: t('Table 1, Average column, arXiv v1', '表 1 平均分列，预印本第 1 版'),
  },
  interpretation: t(
    'The largest row clears chance by 18.9 points. That advantage is uneven. The paper reports 69% on US foreign policy and 26% on college chemistry. A single average would obscure that spread.',
    '最大模型比随机高 18.9 个百分点，优势分布不均。美国外交政策一项为 69%，大学化学只有 26%。总分会掩盖这种差距。',
  ),
  caveat: t(
    'A correct letter says little about the quality of a written explanation. Section 4.2 also reports confidence gaps up to 24 percentage points in a zero-shot analysis. Keep that calibration setting separate from the few-shot table.',
    '选对字母并不能说明书面解释有多好。第 4.2 节另做零样本校准分析，置信度与实际准确率最多相差 24 个百分点。这个条件和少样本表不同。',
  ),
  next: {
    title: 'TruthfulQA: Measuring How Models Mimic Human Falsehoods',
    url: 'https://arxiv.org/pdf/2109.07958v1',
    guide: 'truthfulqa',
    where: t('TruthfulQA, abstract and question design', 'TruthfulQA 摘要与问题设计'),
    lesson: t(
      'TruthfulQA selects questions that tempt people into familiar falsehoods. Its target population of questions changes what an accuracy-like number can mean.',
      'TruthfulQA 专挑容易诱发常见误解的问题。抽题对象改变后，即使分数也按比例给出，意义也会改变。',
    ),
  },
  checks: [
    [
      t(
        'Can the two averages agree with unequal subject sizes?',
        '科目题数不同，两个平均分也能相等吗？',
      ),
      t(
        'Yes. If every subject scores 60%, any positive weighting gives 60%.',
        '能。若每科都是 60%，用任何正权重平均仍是 60%。',
      ),
    ],
    [
      t('How many prompt examples are reserved across subjects?', '各科一共预留多少道提示示例？'),
      t(
        '57 × 5 = 285. Subtract 285 and 1,543 from 15,908 to recover 14,080 test questions.',
        '57 × 5 = 285。从 15,908 减去 285 和 1,543，余下 14,080 道测试题。',
      ),
    ],
  ],
  locations: t(
    'Pages 3, 5–7, Table 1, few-shot prompts and Section 4.2.',
    '第 3、5–7 页，表 1、少样本提示与第 4.2 节。',
  ),
  model: trace(
    'experiment',
    t(
      'Can you raise the average without improving either subject?',
      '两科水平不变，能提高总分吗？',
    ),
    t('Questions in subject one', '第一科题量'),
    t(
      'A fictional test has 100 questions. The first subject stays at 100% accuracy and the other at 50%. Move questions between them.',
      '虚构一套 100 题的试卷。第一科准确率固定 100%，第二科固定 50%。只改变题目分配。',
    ),
    0,
    [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0],
    {
      label: t('Correct in subject two', '第二科答对数'),
      tex: String.raw`(100-@x)/2`,
      compute: (x) => (100 - x) / 2,
    },
    { label: t('Total correct', '总答对数'), tex: String.raw`@x+@a`, compute: (x, a) => x + a },
    {
      label: t('Pooled fraction', '合并正确比例'),
      tex: String.raw`@b/100`,
      compute: (_x, _a, b) => b / 100,
    },
  ),
} satisfies Review;
