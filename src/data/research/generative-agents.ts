import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'generative-agents',
  edition: 'UIST, 2023 · arXiv 2304.03442v2',
  question: t(
    'Why would an agent remember yesterday’s promise instead of today’s breakfast?',
    '智能体怎么会记起昨天的承诺，却略过今天的早餐？',
  ),
  baseline: t(
    'A chronological log gets longer every minute. A language model cannot reread the entire town history before each interaction. Selecting only recent entries would bury a promise under mundane observations. The design ranks stored memories against the current situation.',
    '按时间记录的日志每分钟都在变长。语言模型无法在每次互动前重读整座小镇的历史。只挑最新记录，琐事就会埋没承诺。论文让当前处境参与记忆排序。',
  ),
  mechanism: t(
    'Recency decays with game hours h since last retrieval. Importance is a language-model judgment. Relevance is cosine similarity to the query embedding. Min-max scale each signal over the candidate set and add them with unit weights. The highest scoring memories that fit the context inform planning. Reflection creates higher-level memories from observations.',
    '新近度随上次取用后经过的游戏小时 h 衰减。重要性由语言模型判断，相关性取记忆与查询嵌入的余弦相似度。各信号在候选集内分别做最小最大归一化，再等权相加。上下文装得下的高分记忆参与规划。反思还把观察归纳成高层记忆。',
  ),
  formula: String.raw`\begin{aligned}r(h)&=0.995^h\\ S_i&=\tilde r_i+\tilde I_i+\tilde R_i\end{aligned}`,
  walk: t(
    'Use already normalized signals. A promise scores 0.2 for recency, 0.9 for importance and 0.8 for relevance, totaling 1.9. Breakfast gets 1, 0.1 and 0.2, totaling 1.3. Lower the promise’s relevance to 0.2 and the scores tie. If the set of candidates changes, the normalization can change as well.',
    '取已经归一化的分数。承诺的新近度 0.2、重要性 0.9、相关性 0.8，合计 1.9。早餐为 1、0.1、0.2，合计 1.3。把承诺的相关性降到 0.2 就打平。候选集若变，归一化本身也可能改变。',
  ),
  experiment: t(
    'In one evaluation, 100 sets of rankings compared interview answers under five conditions. TrueSkill turns those orders into estimated believability ratings. Separately, a simulation follows 25 agents over two game days. Awareness of a party rose from one agent to 13. Five of the 12 invited agents attended.',
    '一项评估收集 100 组排序，比较五个条件下的访谈回答，TrueSkill 将顺序换成可信感评分。另一项模拟跟踪 25 位智能体的两个游戏日。知道派对的从一位升到 13 位。受邀的 12 位中有五位到场。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which interviews sounded believable?', '哪组访谈听起来更可信？'),
    metric: t('Mean TrueSkill rating', 'TrueSkill 平均评分'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('No memory, plans or reflection', '无记忆、计划及反思'), 21.21],
      [t('Human role-play', '人类扮演'), 22.95],
      [t('Full system', '完整系统'), 29.89],
    ],
    pair: [0, 2],
    at: t('Section 6.5.1, selected conditions from Figure 8', '第 6.5.1 节，选自图 8 的几个条件'),
  },
  interpretation: t(
    'The full system is 8.68 rating units above the stripped condition. Several components were removed together. This difference cannot assign all the gain to the memory formula. The rating scale is not a percentage.',
    '完整系统比删减版高 8.68 个评分单位。多个组件被同时拿掉，不能把差距全算到记忆公式上。这个评分也不是百分比。',
  ),
  caveat: t(
    'A convincing recollection may still be fabricated. The short simulation and particular human role-play condition do not establish long-term reliability or superiority to people in ordinary conversation.',
    '听起来可信的回忆仍可能是编造的。短模拟和特定的人类扮演条件不足以证明长期可靠，也不能说明日常交流胜过真人。',
  ),
  next: {
    title: 'ReAct: Synergizing Reasoning and Acting in Language Models',
    url: 'https://arxiv.org/pdf/2210.03629v3',
    guide: 'react',
    where: t('ReAct, Section 3.2 and Figure 1', 'ReAct 第 3.2 节、图 1'),
    lesson: t(
      'ReAct keeps actions and observations in the current interaction. Compare that history with a persistent memory stream that must decide which earlier episodes to bring back.',
      'ReAct 在当前交互里保留动作和观察。对照持续积累的记忆流，后者还要决定重新调取哪些旧经历。',
    ),
  },
  checks: [
    [
      t('Does reading a memory make it more recent?', '读取记忆会刷新新近度吗？'),
      t(
        'Yes. The clock uses the last retrieval. Access can make a memory easier to retrieve again.',
        '会。时钟从上次取用开始计时。读过的记忆可能更容易再次被取出。',
      ),
    ],
    [
      t('Were 52% of the agents at the party?', '到场的人占全部智能体的 52% 吗？'),
      t(
        'No. 13/25 knew about it. Only 5/25 attended. The invitation count is yet another denominator.',
        '不是。13/25 知道派对，只有 5/25 到场。若按受邀者计算，还要换分母。',
      ),
    ],
  ],
  locations: t(
    'Page 9 on retrieval. Section 6.5.1 and Figure 8. Section 7.1.2 on diffusion and attendance.',
    '第 9 页的检索，第 6.5.1 节和图 8，第 7.1.2 节的信息扩散与到场统计。',
  ),
  model: trace(
    'experiment',
    t('Can an older promise outrank breakfast?', '旧承诺能排到早餐前面吗？'),
    t('Promise relevance', '承诺相关性'),
    t(
      'Use pre-normalized scores in a larger memory pool. Hold importance and recency fixed. Vary only the promise’s similarity score.',
      '设记忆池中还有其他候选，所给分数均已归一化。固定重要性、新近度，只调承诺的相似度分。',
    ),
    8,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Promise score', '承诺得分'),
      tex: String.raw`0.2+0.9+@x`,
      compute: (x) => 0.2 + 0.9 + x,
    },
    {
      label: t('Breakfast score', '早餐得分'),
      tex: String.raw`1+0.1+0.2`,
      compute: (_x, _a) => 1 + 0.1 + 0.2,
    },
    {
      label: t('Lead over breakfast', '领先早餐的分数'),
      tex: String.raw`@a-@b`,
      compute: (_x, a, b) => (Math.abs(a - b) > 1e-8 ? a - b : 0),
    },
  ),
} satisfies Review;
