import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'bandit-based-monte-carlo-planning',
  edition: 'ECML 2006',
  question: t(
    'Which branch of a search tree deserves the next simulation?',
    '搜索树的下一次模拟该走哪一支？',
  ),
  baseline: t(
    'A promising move leads to an uncertain reply. Evaluating every possible continuation would spend the search budget before reaching the interesting positions. UCT uses a bandit decision at each visited node to decide when a less explored branch deserves another look.',
    '一步看似不错，下一手回应却不确定。若评估全部后续，搜索预算可能在抵达关键局面前就用完。UCT 在访问过的各节点做一次多臂选择，决定何时值得再看探索较少的分支。',
  ),
  mechanism: t(
    'Track parent visits N, child visits n and mean return Q. After trying unseen actions, select a child using mean plus a bonus proportional to the square root of log parent visits divided by child visits. Simulate the continuation. Back up the sampled return G along the visited path, updating counts and means. The exploration coefficient c must match the return scale.',
    '记录父访问数 N、子访问数 n 和平均回报 Q。先试未访问动作，再将平均值加上与父访问数对数除以子访问数的平方根成正比的奖励，选择子节点。模拟后续，将采样回报 G 沿访问路径回传，更新次数与均值。探索系数 c 要匹配回报尺度。',
  ),
  formula: String.raw`\begin{aligned}a&=\arg\max_j\left(Q_j+c\sqrt{\frac{\ln N}{n_j}}\right)\\Q'_a&=Q_a+\frac{G-Q_a}{n_a+1},\qquad n'_a=n_a+1\end{aligned}`,
  walk: t(
    'Use N = 100 and c = 1. A child visited 80 times with mean 0.6 scores about 0.840. A child visited 20 times with mean 0.4 scores about 0.880. The second gets a simulation. A return of 1 raises its mean to 9/21, about 0.429.',
    '取 N = 100、c = 1。子节点访问 80 次、均值 0.6，得分约 0.840。另一个访问 20 次、均值 0.4，得分约 0.880。第二个得到模拟机会。若回报为 1，均值升到 9/21，约 0.429。',
  ),
  experiment: t(
    'Theorem 6 treats a finite-horizon Markov decision process with rewards in [0,1] and UCB1 bias terms scaled by the horizon. It gives root failure probability tending to zero. The experiments include generated game trees and a separate sailing problem on grids from 2 × 2 to 40 × 40. The sailing comparison counts samples needed for error 0.1.',
    '定理 6 讨论回报在 [0,1] 的有限时域马尔可夫决策过程，将 UCB1 奖励项按时域长度缩放。根节点选错的概率趋近零。实验包括生成的博弈树与另一个航行问题，网格从 2 × 2 到 40 × 40。航行对比统计达到 0.1 误差所需的样本数。',
  ),
  comparison: {
    kind: 'example',
    title: t('Which child receives the next simulation?', '哪个子节点得到下一次模拟？'),
    metric: t('Selection score', '选择分数'),
    unit: '',
    precision: 4,
    direction: 'higher',
    rows: [
      [t('80 visits', '80 次访问'), 0.8399],
      [t('20 visits', '20 次访问'), 0.8799],
    ],
    pair: [0, 1],
    at: t(
      'Two-child example, N = 100, means 0.6 and 0.4 respectively, c = 1',
      '双分支示例，N = 100，均值依次为 0.6 与 0.4，c = 1',
    ),
  },
  interpretation: t(
    'The second child overcomes a 0.2 mean deficit because its bonus is about 0.24 larger. That priority is for gathering information. The recommendation after search need not maximize the same optimistic score.',
    '第二个子节点的奖励多约 0.24，抵消了均值落后的 0.2。这是为收集信息分配的优先级。搜索结束时推荐的动作未必最大化这个乐观分数。',
  ),
  caveat: t(
    'The rollout policy changes with deeper learning, so returns within a subtree can drift. If states are rarely revisited, estimates have little opportunity to improve. The finite-horizon guarantee cannot simply be applied to the sailing experiment.',
    '深层学习进展会改变模拟策略，子树内部的回报分布可能漂移。若状态很少重访，估计就缺乏改进机会。有限时域保证不能直接套给航行实验。',
  ),
  next: {
    title: 'Finite-time Analysis of the Multiarmed Bandit Problem',
    url: 'https://homes.di.unimi.it/cesa-bianchi/Pubblicazioni/ml-02.pdf',
    guide: 'finite-time-analysis-multiarmed-bandit',
    where: t(
      'Finite-time bandit analysis, UCB1 and Theorem 1',
      '有限时间老虎机分析，UCB1 与定理 1',
    ),
    lesson: t(
      'Track the two clocks. A bandit compares all pulls with an arm’s pulls. Inside UCT, a node’s own count acts as a local clock, which advances only when search reaches that node.',
      '跟踪两只时钟。老虎机比较总拉取数和单臂拉取数。UCT 内部，节点自身计数充当局部时钟，只有搜索到它才前进。',
    ),
  },
  checks: [
    [
      t('Why give an unvisited child special treatment?', '为什么要特殊处理未访问的子节点？'),
      t(
        'Its mean is unknown and n is zero. Trying it once avoids an undefined index.',
        '它的均值未知，n 为零。先试一次可避免指数无定义。',
      ),
    ],
    [
      t(
        'Does a low return from one rollout prove the move is bad?',
        '一次模拟回报低能证明这步很差吗？',
      ),
      t(
        'A rollout samples a continuation under a particular policy. Better or more representative continuations can change the mean.',
        '一次模拟只是在特定策略下抽到一种后续。更好或更有代表性的后续会改变均值。',
      ),
    ],
  ],
  locations: t(
    'Section 2, Theorem 6 on p. 6, Sections 3.1–3.2 and Figure 4.',
    '第 2 节、第 6 页定理 6、第 3.1–3.2 节与图 4。',
  ),
  model: trace(
    'proof',
    t('When does exploration outweigh the mean difference?', '什么时候探索会胜过均值差距？'),
    t('Exploration coefficient', '探索系数'),
    t(
      'Use means 0.6 and 0.4 with visit counts 80 and 20. Keep N at 100. Positive margin favors the less visited child.',
      '均值为 0.6 与 0.4，访问数为 80 与 20。固定 N 为 100。正差值支持访问较少的一支。',
    ),
    7,
    [0.0, 0.2, 0.4, 0.6, 0.8, 0.85, 0.9, 1.0, 1.2, 1.4, 1.6, 2.0],
    {
      label: t('Frequent child', '常见分支'),
      tex: String.raw`0.6+@x\sqrt{\ln(100)/80}`,
      compute: (x) => 0.6 + x * Math.sqrt(Math.log(100) / 80),
    },
    {
      label: t('Rare child', '少见分支'),
      tex: String.raw`0.4+@x\sqrt{\ln(100)/20}`,
      compute: (x, _a) => 0.4 + x * Math.sqrt(Math.log(100) / 20),
    },
    { label: t('Score margin', '分数差'), tex: String.raw`@b-@a`, compute: (_x, a, b) => b - a },
  ),
} satisfies Review;
