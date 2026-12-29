import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'lost-middle',
  edition: 'TACL, 2024',
  question: t(
    'Can a model read a document and still overlook the answer?',
    '文档明明放进去了，模型怎么还会漏掉答案？',
  ),
  baseline: t(
    'Imagine putting the same page at the front, middle or back of a folder. If the question and the rest of the folder stay the same, a score change points to sensitivity to order. It need not mean the retriever lost the page.',
    '把同一页分别放在资料夹的开头、中间和结尾。问题和其他资料不变，分数却变了，说明模型对顺序敏感。不能据此说检索器弄丢了那一页。',
  ),
  mechanism: t(
    'The authors move an answer-bearing passage among distractors. They also test a cleaner lookup problem with arbitrary key and value pairs. For a fixed length k, score each target position j on the same set of n questions. The range Δ measures the best-to-worst gap. Plot the full curve too. The range alone cannot tell you where the model failed.',
    '作者把含答案的段落移动到不同干扰段落之间，还用任意键值对做更纯粹的查找测试。固定长度 k，对同一批 n 个问题，在各目标位置 j 分别评分。极差 Δ 量出最高与最低分的差。还要看整条曲线，光凭极差不知道模型错在哪里。',
  ),
  formula: String.raw`\begin{aligned}A_j&=\frac1n\sum_i\mathbf1[\text{hit}_{ij}]\\\Delta&=\max_j A_j-\min_j A_j\end{aligned}`,
  walk: t(
    'In a toy folder use positions 1 to 9 and a fixed loss of 5 hits per step away from the nearest edge. Starting from 90 hits per 100, the middle loses 20 and finishes at 70. Reverse the folder and the curve stays fixed. A monotone decline of 20 could give the same range.',
    '教学资料夹有 1 到 9 共九个位置。离最近边缘每远一步，假设少命中 5 道。边缘每 100 题命中 90，中间少 20，剩 70。把顺序反过来曲线不变。单调下降 20 也能有同样极差。',
  ),
  experiment: t(
    'For the multi-document questions the benchmark uses NaturalQuestions answers. Figure 5 varies the relevant document position. Table 1 supplies two distinct controls, no document and just the relevant document. The chart uses the 0613 GPT-3.5-Turbo row with the standard context window. The 16K version has its own row.',
    '多文档问答采用 NaturalQuestions 答案。图 5 改变相关文档的位置。表 1 给出两个不同对照，完全不给文档和只给相关文档。图表用 0613 版 GPT-3.5-Turbo 的标准窗口行。16K 版本另有一行。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much can one clean document help?', '单给一篇相关文档能帮多大忙？'),
    metric: t('Question-answering accuracy', '问答准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Closed book', '闭卷'), 56.1],
      [t('Oracle document', '只给相关文档'), 88.3],
    ],
    pair: [0, 1],
    at: t('Table 1 on p. 5, standard GPT-3.5-Turbo', '第 5 页表 1，标准 GPT-3.5-Turbo'),
  },
  interpretation: t(
    'The 32.2-point gap measures access to clean evidence. The positional effect requires Figure 5, where the model often does better near the ends. An oracle versus closed-book gap cannot measure that effect.',
    '32.2 个百分点衡量拿到干净证据的作用。位置效应要看图 5，模型通常在两端表现较好。只给相关文档与闭卷的差不能衡量位置效应。',
  ),
  caveat: t(
    'In the synthetic lookup, repeating the query around the list helped the 16K model recover from a worst case of 45.6%. The same intervention did little for multi-document questions. A longer supported context is no guarantee of uniform use.',
    '合成查找实验中，在列表前后重复问题，让 16K 模型从最差 45.6% 的困境恢复。相同办法对多文档问答帮助很小。支持更长的上下文也无法保证各位置利用得一样好。',
  ),
  next: {
    title: 'Dense Passage Retrieval for Open-Domain Question Answering',
    url: 'https://arxiv.org/pdf/2004.04906v1',
    guide: 'dense-passage-retrieval-open-domain',
    where: t('DPR, Table 2 and Table 5', 'DPR 表 2 和表 5'),
    lesson: t(
      'DPR distinguishes retrieval hits from answer accuracy. The position experiment holds the useful passage present and tests what happens after retrieval.',
      'DPR 分开考查检索命中和回答准确率。位置实验固定相关段落在场，专门测试检索之后的环节。',
    ),
  },
  checks: [
    [
      t(
        'Would adding five more irrelevant documents isolate order?',
        '再加五篇无关文档能单独检验顺序吗？',
      ),
      t(
        'No. It changes length and the set of distractors. Permute the existing documents first.',
        '不能。长度和干扰内容都变了。应先给现有文档重新排序。',
      ),
    ],
    [
      t('Does a zero range imply good answers?', '极差为零就说明回答好吗？'),
      t(
        'A model that always misses scores zero everywhere. Pair the range with the accuracy level.',
        '每次都答错的模型各处都是零。要把极差和准确率水平一起看。',
      ),
    ],
  ],
  locations: t(
    'Figures 4–5, Table 1, Figures 7–8 and Section 4.2 on repeating the query.',
    '图 4–5、表 1、图 7–8，第 4.2 节关于重复问题的实验。',
  ),
  model: trace(
    'experiment',
    t('Where is the weakest position in this folder?', '这个资料夹的哪个位置最吃亏？'),
    t('Document position', '文档位置'),
    t(
      'Synthetic symmetric curve, independent of the paper’s scores. There are 9 positions. Start at 90% near an edge and subtract 5 percentage points per step inward.',
      '虚构的对称曲线，与原文测量值无关。共 9 个位置，边缘从 90% 起，每向内一步扣 5 个百分点。',
    ),
    4,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
    {
      label: t('Steps to nearer edge', '距最近边缘步数'),
      tex: String.raw`\min(@x-1,9-@x)`,
      compute: (x) => Math.min(x - 1, 9 - x),
    },
    {
      label: t('Penalty in points', '扣除的百分点'),
      tex: String.raw`5\cdot @a`,
      compute: (_x, a) => 5 * a,
    },
    {
      label: t('Illustrative accuracy (%)', '示例准确率（%）'),
      tex: String.raw`90-@b`,
      compute: (_x, _a, b) => 90 - b,
    },
  ),
} satisfies Review;
