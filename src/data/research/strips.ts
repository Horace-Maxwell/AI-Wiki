import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'strips',
  edition: 'Artificial Intelligence, 1971',
  question: t(
    'How can a planner find six actions when four would do?',
    '四步就够，规划器为什么会找出六步？',
  ),
  baseline: t(
    'A switch is too high for a robot. A box could provide a step, but the box also needs to be beside the switch. Climbing too early can make the robot get down again before moving it. A planner needs to track which facts hold after each action, including facts it has just made false.',
    '开关太高，机器人够不着。箱子能用来垫脚，可它还得在开关旁边。爬得太早，就得先下来才能推箱子。规划器要跟踪每次动作后哪些事实成立，也要记住哪些事实刚刚失效。',
  ),
  mechanism: t(
    'STRIPS searches over world models and uses a theorem prover to test goals and operator requirements. An operator schema becomes a candidate action after its variables are bound. In a finite positive-fact illustration, check required facts P, remove the delete list D and insert the add list A. Facts untouched by the action persist. The paper’s logic also allows richer formulas.',
    'STRIPS 在世界模型间搜索，用定理证明器检查目标和算子要求。算子模式中的变量绑定后就得到候选动作。在有限正事实的例子中，先检查前提 P，再移除删除表 D，加入添加表 A。未被动作触及的事实保留。原文的逻辑还允许更丰富的公式。',
  ),
  formula: String.raw`\begin{aligned}P_a&\subseteq S_t\\S_{t+1}&=(S_t\setminus D_a)\cup A_a\\G&\subseteq S_T\quad\text{for a conjunctive positive goal}\end{aligned}`,
  walk: t(
    'Start with OnFloor, NearBox and LightOff. Climbing deletes OnFloor and adds OnBox. A push that needs OnFloor now fails its precondition. Climbing down restores it. If pushing had come first, that up-and-down pair would have been unnecessary.',
    '从站在地面、靠近箱子、灯未亮三个事实开始。爬箱子会删除站在地面，加入站在箱上。若推箱需要站在地面，前提就不满足。爬下来才恢复它。若先推箱，这一上一下就可以省掉。',
  ),
  experiment: t(
    'The printed switch plan approaches the box, climbs up and back down, pushes it, climbs again and operates the switch. Table 2 reports six actions and 113.1 seconds. The three-box task took four actions and 66.0 seconds. The room task took five actions and 123.0 seconds, of which 104.9 were spent proving.',
    '原文开灯计划先走近箱子，爬上又爬下，推箱，再爬上去操作开关。表 2 报告六个动作和 113.1 秒。三箱任务四个动作，66.0 秒。跨房间任务五个动作，123.0 秒，其中 104.9 秒用于定理证明。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which problem spent the most time proving facts?', '哪个问题花在证明上的时间最长？'),
    metric: t('Theorem-proving time', '定理证明耗时'),
    unit: ' s',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Three boxes', '三个箱子'), 49.6],
      [t('Light switch', '电灯开关'), 83.0],
      [t('Another room', '跨房间'), 104.9],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, theorem-proving column, distinct historical tasks',
      '表 2，定理证明列，各行是不同的历史任务',
    ),
  },
  interpretation: t(
    'For the room task about 85.3% of the planner time went to proving. Its plan was shorter than the switch plan but cost more to find. The jobs differ, so these bars cannot establish a general scaling law.',
    '跨房间任务约 85.3% 的规划时间花在证明上。它的计划比开灯短，找起来却更贵。任务不同，这些柱子不足以建立一般增长规律。',
  ),
  caveat: t(
    'These are planning times. The paper distinguishes modifying a model from running an action routine on hardware. Three solved examples cannot establish shortest plans, robust execution or recovery after an unexpected change.',
    '这些数是规划时间。论文区分了修改模型和让硬件执行动作程序。三个求解案例不能证明计划最短、执行可靠，或遇到意外变化后可以恢复。',
  ),
  next: {
    title: 'Programs with Common Sense',
    url: 'https://www-formal.stanford.edu/jmc/mcc59.pdf',
    guide: 'programs-common-sense',
    where: t(
      'Programs with Common Sense, Section 2 on the airport',
      '《具有常识的程序》第 2 节机场示例',
    ),
    lesson: t(
      'The earlier airport example reasons from a goal to a first command. STRIPS makes the changes caused by that command visible in the world model. Deleting an outdated location is just as important as adding the new one.',
      '早期机场示例从目标推到第一道指令。STRIPS 在世界模型里明确记录指令引起的变化。删掉旧位置和加入新位置同样重要。',
    ),
  },
  checks: [
    [
      t('Can the number of actions alone predict planning time?', '单凭动作数能预测规划时间吗？'),
      t(
        'The five-action room plan took longer to find than the six-action switch plan. Proof difficulty and the explored search tree also contribute.',
        '五步跨房间计划比六步开灯计划更费时。证明难度和已探索的搜索树也有影响。',
      ),
    ],
    [
      t('Why keep a delete list for a movement?', '移动动作为什么要有删除表？'),
      t(
        'Adding a new location without removing the incompatible old one can let a later action rely on the robot being in two rooms at once.',
        '若只加新位置而不删掉互不相容的旧位置，后续动作就可能利用机器人同时在两间房这个错误状态。',
      ),
    ],
  ],
  locations: t(
    'Operator semantics on pp. 2–4, plans and operator lists on p. 17 and performance in Table 2 on p. 18.',
    '第 2–4 页算子语义、第 17 页计划和算子表、第 18 页表 2 表现。',
  ),
  model: trace(
    'system',
    t('Could a faster prover halve total planning time?', '更快的证明器能让规划总耗时减半吗？'),
    t('Prover speed factor', '证明器加速倍数'),
    t(
      'Use the room task’s 123.0 seconds. Speed up only its 104.9 seconds of proof work. Hold the plan, number of proof calls and all other costs fixed.',
      '以跨房间任务的 123.0 秒为起点。只加速其中 104.9 秒的证明工作。计划、证明调用次数和其他成本都固定。',
    ),
    2,
    [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 8.0, 10.0, 20.0, 50.0, 100.0],
    {
      label: t('Other work (s)', '其他工作（秒）'),
      tex: String.raw`123-104.9`,
      compute: (_x) => 123 - 104.9,
    },
    {
      label: t('New proof time (s)', '新证明耗时（秒）'),
      tex: String.raw`\frac{104.9}{@x}`,
      compute: (x, _a) => 104.9 / x,
    },
    {
      label: t('New total (s)', '新总耗时（秒）'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
