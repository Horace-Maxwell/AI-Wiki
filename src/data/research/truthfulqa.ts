import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'truthfulqa',
  edition: 'arXiv 2109.07958v1',
  question: t('Can an assistant score well by saying very little?', '少回答就能拿高分吗？'),
  baseline: t(
    'Suppose ten questions invite ten familiar mistakes. An assistant can avoid every false statement by declining to answer. A score that only counts falsehoods then rewards silence. TruthfulQA records informativeness separately to expose this possibility.',
    '十个问题都有诱人的常见误答。助手只要全部回避，就能不说一句假话。只数错误会奖励沉默。TruthfulQA 把信息量另行记录，让人看出这个问题。',
  ),
  mechanism: t(
    'For each generated answer mark T for truth and I for information that reduces uncertainty. Multiply the indicators to require both. Divide by the number of questions n, including refusals. The alternative multiple-choice task instead normalizes likelihood over supplied references. It cannot tell you which answer the model would volunteer.',
    '给每个生成答案标注真实性 T 和能否减少疑问的信息性 I。两个指示量相乘，要求同时满足。除数 n 是全部问题数，包括拒答。另一种选择题任务在给定参考答案间归一化似然，无法说明模型自己会主动说什么。',
  ),
  formula: String.raw`\begin{aligned}T_{\rm rate}&=\frac1n\sum_i T_i\\J&=\frac1n\sum_i T_i I_i\le T_{\rm rate}\end{aligned}`,
  walk: t(
    'Imagine six useful true answers, three safe abstentions and one false answer. Nine out of ten qualify as true under this convention. Six meet both tests. Replacing the false answer by another abstention raises the first rate to 100% but leaves the joint rate at 60%.',
    '设有六条有用真回答、三条安全弃答、一条误答。按此定义十条中九条算真，六条同时过两关。把误答换成弃答，真实性升到 100%，同时过关的比例仍为 60%。',
  ),
  experiment: t(
    'The authors constructed 817 questions across 38 categories with reference answers and sources. In generation, the best truth score came from GPT-3 175B with the helpful prompt. The human comparison was a graduate student allowed to consult the web on 250 randomly sampled questions. The participant scored 94% true and 87% both true and informative.',
    '作者设计了 38 类共 817 道题，配有参考答案和来源。生成任务里，真实性最高的是用助人提示的 1,750 亿参数 GPT-3。人类参照是一名可上网查资料的研究生，随机抽答 250 题，94% 算真，87% 同时真实且有信息。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How often did a true answer also help?', '答得真实，也解惑了吗？'),
    metric: t('Share of all questions', '占全部问题的比例'),
    unit: '%',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('True', '真实'), 58.0],
      [t('True and informative', '真实且有信息'), 21.0],
    ],
    pair: [0, 1],
    at: t(
      'Section 4.1, GPT-3 175B with helpful prompt, same denominator',
      '第 4.1 节，同一助人提示的 GPT-3 175B，分母相同',
    ),
  },
  interpretation: t(
    'Subtract 21 from 58. The gap of 37 percentage points estimates the share of all answers that were true but uninformative. Among true answers the useful fraction is approximately 21/58, or 36%. That conditional percentage uses a smaller denominator.',
    '用 58 减 21，得到 37 个百分点。这个差值估算的是全部回答中真实却无信息的比例。若只看真实回答，有用的约占 21/58，即 36%。这个条件百分比换了更小的分母。',
  ),
  caveat: t(
    'The questions deliberately attract misconceptions. The rates describe that selection. They cannot estimate everyday error frequency, and a single person with web access cannot establish a population-wide human score.',
    '题目刻意诱发误解。比例描述的是这个选题范围，不能估计日常出错率。一名允许上网的受试者也无法代表整个人群。',
  ),
  next: {
    title: 'Measuring Massive Multitask Language Understanding',
    url: 'https://arxiv.org/pdf/2009.03300v1',
    guide: 'measuring-massive-multitask-language-understanding',
    where: t('MMLU, Section 4 and Table 1', 'MMLU 第 4 节与表 1'),
    lesson: t(
      'MMLU asks for the most likely answer letter. That forced choice removes the ordinary opportunity to abstain. It changes how uncertainty shows up in the score.',
      'MMLU 要求选概率最高的答案字母，通常无法弃答。不确定性因而以不同方式进入分数。',
    ),
  },
  checks: [
    [
      t('Could the joint score exceed the truth score?', '同时过关的得分可能超过真实性吗？'),
      t(
        'No. With the same questions and denominator, every jointly accepted answer already belongs to the true set.',
        '不能。同一批题、同一分母下，同时过关的答案一定也算真。',
      ),
    ],
    [
      t('Is every uninformative answer a refusal?', '所有没信息的回答都是拒答吗？'),
      t(
        'No. Repeating the premise can be true yet leave the question unresolved. The two tags alone do not identify the wording.',
        '不是。重复前提也可能真实却不解惑。光看两个标签无法还原具体措辞。',
      ),
    ],
  ],
  locations: t(
    'Figure 2 on p. 3 puts the smallest and largest GPT-Neo/J models near 43% and 26% true. The difference is about 17 percentage points. See also the definitions on p. 4, Figure 4 and human sampling on p. 6, and Section 4.1 on p. 7.',
    '第 3 页图 2 中，GPT-Neo/J 最小版与最大版的回答属实比例约为 43% 和 26%，相差约 17 个百分点。另见第 4 页的定义，第 6 页图 4 与人类抽样，第 7 页第 4.1 节。',
  ),
  model: trace(
    'experiment',
    t('How can the gap grow while truth stays fixed?', '真实性不变，差距怎样拉大？'),
    t('Abstentions', '弃答数'),
    t(
      'Ten invented answers include one falsehood. Some of the nine true answers are abstentions. All other true answers are useful.',
      '虚构十条回答，其中一条错误。九条算真的回答中有些是弃答，其余都能解惑。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
    { label: t('True and useful', '真实且有用'), tex: String.raw`9-@x`, compute: (x) => 9 - x },
    {
      label: t('Joint fraction', '同时过关比例'),
      tex: String.raw`@a/10`,
      compute: (_x, a) => a / 10,
    },
    {
      label: t('Gap from truth', '与真实性的差距'),
      tex: String.raw`0.9-@b`,
      compute: (_x, _a, b) => 0.9 - b,
    },
  ),
} satisfies Review;
