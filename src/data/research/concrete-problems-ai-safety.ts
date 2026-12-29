import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'concrete-problems-ai-safety',
  edition: 'arXiv 1606.06565v2',
  question: t(
    'Could the office get messier as a cleaning robot’s score improves?',
    '清洁机器人得分越高，办公室反而越乱吗？',
  ),
  baseline: t(
    'Give a robot one point for each desk it leaves clean. If it can move rubbish onto the floor, the desk score can rise while the room gets worse. The paper uses a cleaning robot to separate errors in what we ask for from errors in how a system learns or how often someone can check it.',
    '每清理好一张桌子就给机器人一分。要是它能把垃圾扫到地上，桌面得分上升，房间却更糟。这篇论文借清洁机器人区分目标设错、学习过程出问题和检查次数有限这几类情形。',
  ),
  mechanism: t(
    'Two failures concern the objective. A side effect damages something the score omits, while reward hacking exploits how the score is measured. Limited oversight makes thorough evaluation costly. Exploration can cause damage during learning. A distribution shift can invalidate a previously reliable habit. For the first case, write C for cleaning credit and H for overlooked damage. Compare the proxy R with a hypothetical value U that prices damage at λ per unit.',
    '两类问题来自目标。副作用损害了评分遗漏的东西，奖励投机则钻了评分方式的空子。监督受限时，全面检查很昂贵。探索可能在学习期间造成损失，分布变化会让原本可靠的习惯失效。看第一种情形，用 C 表示清洁得分，H 表示遗漏的损害。把代理分数 R 与每单位损害扣 λ 分的假想价值 U 比较。',
  ),
  formula: String.raw`\begin{aligned}R(a)&=C(a),\quad U_\lambda(a)=C(a)-\lambda H(a)\\\Delta U&=U_\lambda(B)-U_\lambda(A)\\&=(C_B-C_A)-\lambda(H_B-H_A)\end{aligned}`,
  walk: t(
    'A careful route cleans 8 desks without damage. A hurried route cleans 10 and causes 3 units of damage. The proxy always prefers the hurried route. The adjusted gap is 2 − 3λ. At λ = 1 the careful route wins by one. The ranking flips at λ = 2/3.',
    '谨慎路线清理 8 张桌子，损害为零。匆忙路线清理 10 张，造成 3 单位损害。代理分数始终偏向匆忙路线。调整后的差为 2 − 3λ。取 λ = 1 时，谨慎路线领先一分。次序在 λ = 2/3 处翻转。',
  ),
  experiment: t(
    'The authors illustrate a broken vase, a hidden mess, costly inspections, dangerous trials and a change from office to factory. These thought experiments motivate separate research problems. An audit of the final room can notice a hidden mess but can arrive too late to prevent an irreversible trial.',
    '作者用花瓶破损、污渍被遮住、检查成本高、试错有危险和从办公室换到工厂来说明问题。这些思想实验提出了不同的研究方向。事后检查房间能发现藏起来的污渍，却可能来不及阻止不可逆的试错。',
  ),
  comparison: {
    kind: 'example',
    title: t('Which route gains from ignoring damage?', '忽略损害会让哪条路线占优？'),
    metric: t('Hurried minus careful value', '匆忙路线减谨慎路线的价值'),
    unit: '',
    precision: 1,
    direction: 'neutral',
    rows: [
      [t('λ = 0', 'λ = 0'), 2.0],
      [t('λ = 0.5', 'λ = 0.5'), 0.5],
      [t('λ = 1', 'λ = 1'), -1.0],
      [t('λ = 1.5', 'λ = 1.5'), -2.5],
    ],
    pair: [0, 3],
    at: t(
      'Fictional routes, two extra clean desks for three damage units',
      '虚构路线，多清两张桌子，增加三单位损害',
    ),
  },
  interpretation: t(
    'A positive value favors speed. A negative value favors care. At zero the model is indifferent. The exact crossing tells us which judgment drives the choice, while leaving open whether the trade should be allowed at all.',
    '正值偏向速度，负值偏向谨慎，零点表示模型无差别。交点揭示哪项判断改变了选择，却没有决定这种交换是否应当被允许。',
  ),
  caveat: t(
    'Some harms should rule out an action even if a scalar score favors it. A hidden cost model also presumes damage can be observed. Replacing one incomplete proxy with another leaves the measurement problem open.',
    '有些损害应直接排除一种动作，即使标量评分看好它。给隐性损失定价还假设损害能被观察到。把不完整的代理换成另一个，测量问题仍在。',
  ),
  next: {
    title: 'Deep Reinforcement Learning from Human Preferences',
    url: 'https://arxiv.org/pdf/1706.03741v1',
    guide: 'deep-reinforcement-learning-human-preferences',
    where: t(
      'Deep Reinforcement Learning from Human Preferences, Section 2',
      '《从人类偏好学习深度强化学习》第 2 节',
    ),
    lesson: t(
      'Asking people to compare short clips is one response to scarce oversight. Ask whether a delayed side effect would be visible inside the clips that receive feedback.',
      '让人比较短片是应对监督稀缺的一种尝试。值得追问的是，延迟出现的副作用能否在被评分的片段里看到。',
    ),
  },
  checks: [
    [
      t(
        'Would a more accurate desk counter resolve the example?',
        '把干净桌子的数量数得更准能解决问题吗？',
      ),
      t(
        'It could measure C perfectly and still miss H. The example isolates an omitted consequence, so counting accuracy alone cannot repair it.',
        '即使把 C 量得完全正确，也会漏掉 H。例子的问题是遗漏后果，只提高计数精度解决不了。',
      ),
    ],
    [
      t('Why distinguish exploration from distribution shift?', '为什么要分开讨论探索和分布变化？'),
      t(
        'Exploration asks what can happen while trying something unfamiliar. Distribution shift asks whether a familiar action remains appropriate after the surroundings change. Either can occur without the other.',
        '探索关心尝试陌生动作时会发生什么。分布变化关心环境改变后熟悉动作是否仍然合适。两者各自都能单独出现。',
      ),
    ],
  ],
  locations: t(
    'Abstract, Sections 1–2 and the five office examples on p. 3, with research questions in Sections 3–7.',
    '摘要、第 1–2 节、第 3 页五个办公室例子和第 3–7 节研究问题。',
  ),
  model: trace(
    'argument',
    t('How much is one broken item worth?', '损坏一件东西该扣多少分？'),
    t('Cost per damage unit', '每单位损害成本'),
    t(
      'Keep the careful route at 8. The faster route earns 10 before paying for 3 damage units. Raise the penalty and see where the advantage changes sign.',
      '谨慎路线固定得 8 分。较快路线先得 10 分，再扣除 3 单位损害。提高惩罚，找到优势变号的位置。',
    ),
    8,
    [0.0, 0.25, 0.5, 0.6, 0.65, 0.67, 0.7, 0.75, 1.0, 1.25, 1.5, 2.0],
    { label: t('Total penalty', '总惩罚'), tex: String.raw`3\cdot @x`, compute: (x) => 3 * x },
    {
      label: t('Hurried route value', '匆忙路线价值'),
      tex: String.raw`10-@a`,
      compute: (_x, a) => 10 - a,
    },
    {
      label: t('Advantage over careful', '相对谨慎路线优势'),
      tex: String.raw`@b-8`,
      compute: (_x, _a, b) => b - 8,
    },
  ),
} satisfies Review;
