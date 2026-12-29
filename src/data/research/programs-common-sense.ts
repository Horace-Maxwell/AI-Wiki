import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'programs-common-sense',
  edition: 'NPL Symposium 1959',
  question: t(
    'Can you tell a program where you want to go and let it work out the first step?',
    '只告诉程序目的地，它能推断第一步做什么吗？',
  ),
  baseline: t(
    'A traveler wants to reach the airport. One could hard-code an ordered list of movements. McCarthy asks whether an Advice Taker could instead combine a statement of the goal with facts it already knows about walking, driving, the car and the traveler’s location. A newly supplied fact could then affect several plans.',
    '旅行者想去机场。可以事先写好一串有顺序的动作。麦卡锡追问，能否让“建议接受者”把目标陈述和已有的步行、驾驶、汽车及所在位置知识结合起来。这样，新告诉它的一条事实就可能影响好几个计划。',
  ),
  mechanism: t(
    'Represent facts and implications as symbolic expressions. Select a relevant group of premises and infer immediate consequences. For a small positive-rule fragment, let K be known facts and let B imply h when every fact in B is present. Add all enabled conclusions in a round. A goal can then be paired with a chain of feasible actions to justify issuing the first command.',
    '把事实和蕴含表示成符号表达式。选取相关前提，推出直接后果。先看一个只含正向规则的小片段。K 表示已知事实，当前提集 B 的所有事实都在时，B 推出 h。每轮加入所有能推出的结论。再把目标和可行动作链结合，说明为什么发出第一条指令。',
  ),
  formula: String.raw`\begin{aligned}K_{t+1}&=K_t\cup\{h:(B\Rightarrow h)\in R,\ B\subseteq K_t\}\\K_{t+1}&=K_t\quad\text{at closure}\\P\leadsto Q,\ Q\leadsto G&\ \Longrightarrow\ P\leadsto G\end{aligned}`,
  walk: t(
    'In a teaching chain, start with one fact. Five rules each depend on the previous fact. After three synchronous rounds four facts are available, including the initial one. After five rounds all six are available. An implementation that immediately reuses new facts may take a different number of passes.',
    '在教学链条中，从一个事实开始。五条规则依次依赖前一个事实。同步推进三轮后，连起点在内有四个事实。五轮后六个都齐了。若实现会立刻复用刚推出的事实，所需遍历次数可能不同。',
  ),
  experiment: t(
    'The airport demonstration lists 17 premises and eight inference steps. Walking from the desk reaches the car. Driving from home reaches the airport under the stated conditions. Combining the subplans with the goal yields the command to walk to the car. The text is a worked proposal with no measured run of an implemented planner.',
    '机场示例列出 17 条前提和八步推理。从桌边步行可以到车旁，满足条件后从家开车可以到机场。把子计划和目标结合起来，就得到走向汽车的指令。文中给出的是提案推演，没有提供规划器实现的运行测量。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'What grows when one link depends on the previous link?',
      '每一步都依赖上一步时，什么在增长？',
    ),
    metric: t('Known facts including the starting fact', '已知事实数，含起始事实'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Round 0', '第 0 轮'), 1.0],
      [t('Round 1', '第 1 轮'), 2.0],
      [t('Round 3', '第 3 轮'), 4.0],
      [t('Round 5', '第 5 轮'), 6.0],
      [t('Round 7', '第 7 轮'), 6.0],
    ],
    pair: [0, 4],
    at: t(
      'Five positive implications in a chain, one synchronous inference round per tick',
      '五条正向蕴含首尾相接，每个时刻做一轮同步推理',
    ),
  },
  interpretation: t(
    'The final two rounds add nothing. Saturation tells us the listed rules have no further immediate consequences here. It cannot establish that the knowledge base describes every route or obstacle in the world.',
    '最后两轮没有新增。饱和只说明这里列出的规则推不出更多直接后果，不能证明知识库描述了现实中的每条路线或障碍。',
  ),
  caveat: t(
    'Selecting relevant premises is a major unresolved part of the proposal. Applying every rule to everything can waste time. A missing fact can stop the derivation even if the intended action would work in the real world.',
    '如何挑出相关前提是提案中尚未充分解决的问题。对全部知识遍用所有规则可能浪费时间。缺一条事实就可能推不下去，即使现实中预定动作完全可行。',
  ),
  next: {
    title: 'STRIPS: A New Approach to the Application of Theorem Proving to Problem Solving',
    url: 'https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/strips.pdf',
    guide: 'strips',
    where: t('STRIPS, introduction and operator descriptions', 'STRIPS 引言与算子描述'),
    lesson: t(
      'The advice example links propositions about what actions can achieve. STRIPS explicitly updates a world model as it considers actions. Ask which facts should be removed after leaving the desk.',
      '建议接受者示例把动作能达成什么的命题接起来。STRIPS 在考虑动作时明确更新世界模型。可以想一想，离开桌边后该撤掉哪些事实。',
    ),
  },
  checks: [
    [
      t(
        'If a program can prove a route exists, has it reached the airport?',
        '能证明有路线，是否就到了机场？',
      ),
      t(
        'No. A plan, an issued command and a verified change in the world are different events. The example concludes with the first command.',
        '没有。得到计划、发出指令和核实世界变化是不同事件。例子止于第一条指令。',
      ),
    ],
    [
      t('Does the order of facts matter in this small fragment?', '这个小片段里，事实顺序重要吗？'),
      t(
        'Running all positive rules to closure on a finite fact set gives the same final facts under a fair schedule. The time to discover a useful fact can depend heavily on the order.',
        '在有限事实集上，用公平调度把所有正向规则推到闭包，最终事实相同。但多久能找到一条有用的事实可能很依赖顺序。',
      ),
    ],
  ],
  locations: t(
    'Section 1 on advice, Section 2 on premise selection and the airport derivation on pp. 5–8, discussion on p. 12.',
    '第 1 节建议、第 2 节前提选择、第 5–8 页机场推导及第 12 页讨论。',
  ),
  model: trace(
    'argument',
    t('How many rules have to be inspected?', '需要检查多少条规则？'),
    t('Unrelated rules', '无关规则数'),
    t(
      'Take a five-link chain plus unrelated rules. Each of five synchronous rounds scans every rule. Compare that overhead with a perfect index that inspects only the next relevant rule once per round. Exclude index construction.',
      '五环推理链外另有无关规则。做五轮同步推理，每轮扫描所有规则。与每轮只查一次下一条相关规则的理想索引比较。忽略建立索引的成本。',
    ),
    4,
    [0.0, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0],
    { label: t('Rules per scan', '每轮规则数'), tex: String.raw`5+@x`, compute: (x) => 5 + x },
    {
      label: t('Total inspections', '总检查次数'),
      tex: String.raw`5\cdot @a`,
      compute: (_x, a) => 5 * a,
    },
    {
      label: t('Excess inspections', '多做的检查'),
      tex: String.raw`@b-5`,
      compute: (_x, _a, b) => b - 5,
    },
  ),
} satisfies Review;
