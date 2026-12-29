import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'intelligence-without-representation',
  edition: 'Artificial Intelligence, 1991',
  question: t(
    'Can a robot avoid a chair before it has a name for the chair?',
    '机器人还不知道什么叫椅子，能先绕开椅子吗？',
  ),
  baseline: t(
    'A robot moving down a corridor might spend time constructing a detailed room description before deciding how to move. By then a person could have stepped in front of it. Brooks explores an alternative in which complete behaviors run in parallel and the environment continually supplies fresh evidence.',
    '在走廊里移动的机器人可能先花时间构造详细的房间描述，再决定怎么走。等它想好，行人可能已经走到面前。布鲁克斯探索另一种做法，让完整的行为层并行运行，环境持续提供新证据。',
  ),
  mechanism: t(
    'A layer joins sensing to action through simple state machines. Higher layers can temporarily replace messages arriving at an input or inhibit messages leaving an output. Local state still exists. The disputed requirement is a single central description shared by every behavior. The small gate below illustrates suppression over a half-open interval with starting tick s and duration d.',
    '一个行为层通过简单状态机把感知连到动作。高层可以暂时替换到达某个输入的消息，也可以阻止某个输出发出消息。局部状态依然存在。作者质疑的是所有行为都要共享一个中央描述的要求。下式用从时刻 s 开始、持续 d 个节拍的左闭右开区间示意输入替换。',
  ),
  formula: String.raw`\begin{aligned}g_t&=\mathbf1\{s\le t<s+d\}\\u_t&=(1-g_t)u_t^{\rm base}+g_t u_t^{\rm override}\\N_{\rm replaced}&=\sum_{t=0}^{T-1}g_t\end{aligned}`,
  walk: t(
    'Watch ten ticks numbered 0 to 9. A replacement starts at 3 for four ticks. Messages 3, 4, 5 and 6 are replaced. The old input is visible again at 7. Both layers could have continued computing throughout. Only the chosen connection changed.',
    '观察编号 0 至 9 的十个节拍。从 3 开始替换四拍，消息 3、4、5、6 被替换。到 7 时旧输入恢复可见。两个层在整个过程中都可以继续计算，改变的只是选定的连接。',
  ),
  experiment: t(
    'Brooks reports four robots built from three designs. The group ran up to three layers together on a physical robot and six in simulation. The report describes interaction with real laboratory and office surroundings. These are engineering demonstrations at the stated scale. No matched trial measures superiority to a central planner.',
    '布鲁克斯报告按三种设计做出四台机器人。在实机上最多同时运行三层，在仿真里运行过六层。文章描述了与真实实验室和办公室环境的互动。这些是相应规模的工程演示，没有配对试验衡量相对中央规划器的优势。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How many layers actually ran together?', '实际同时跑过多少层？'),
    metric: t('Maximum parallel layers reported', '文中报告的最大并行层数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Physical robot', '实机'), 3.0],
      [t('Simulation', '仿真'), 6.0],
    ],
    pair: [0, 1],
    at: t(
      'Section 8.1, separate physical and simulated demonstrations',
      '第 8.1 节，实机与仿真分别演示',
    ),
  },
  interpretation: t(
    'The simulated system ran twice as many parallel layers. The bars measure demonstrated configurations. They say nothing about a twofold gain in task ability, response speed or reliability.',
    '仿真系统运行的并行层数是实机的两倍。图中只数已演示过的配置，无法推断任务能力、响应速度或可靠性也翻倍。',
  ),
  caveat: t(
    'Layer interactions can become difficult to anticipate. Long-horizon planning, learning and how many layers can coexist remain open questions in the paper. The illustration assumes one perfectly timed message per tick and leaves out asynchronous hardware behavior.',
    '层之间的相互作用可能变得难以预料。长程规划、学习和多少层能共存仍是论文留下的问题。示例假设每拍恰有一条准时消息，省略了异步硬件行为。',
  ),
  next: {
    title: 'STRIPS: A New Approach to the Application of Theorem Proving to Problem Solving',
    url: 'https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/strips.pdf',
    guide: 'strips',
    where: t('STRIPS, operator descriptions and Table 1', 'STRIPS 算子描述与表 1'),
    lesson: t(
      'STRIPS reasons about which facts change after a symbolic action. Brooks asks which behavior can be produced directly using current signals. Compare a represented location with a fresh reading about an obstacle.',
      'STRIPS 推理符号动作之后哪些事实会改变。布鲁克斯问哪些行为能直接借当前信号产生。可以比较模型中记录的位置和刚刚收到的障碍信号。',
    ),
  },
  checks: [
    [
      t(
        'Does removing the central map remove all internal state?',
        '去掉中央地图就消除了所有内部状态吗？',
      ),
      t(
        'A finite-state controller can remember a recent event or timer. Several such local memories can coexist without one global symbolic model.',
        '有限状态控制器可以记住最近事件或计时器。多份局部记忆能共存，无需一个全局符号模型。',
      ),
    ],
    [
      t(
        'If the replacement lasts four ticks, how many layers were suspended?',
        '替换持续四拍，有多少层暂停运行？',
      ),
      t(
        'The gate only changes which messages reach one port. The number of suspended layers could be zero.',
        '门控只改变哪些消息到达某个端口。暂停的层数可以为零。',
      ),
    ],
  ],
  locations: t(
    'Sections 5.1 and 6, pp. 7–8 on robots and connections, Section 8.1 on p. 10.',
    '第 5.1 节与第 6 节、第 7–8 页机器人与连接、第 10 页第 8.1 节。',
  ),
  model: trace(
    'system',
    t('When does the old signal return?', '旧信号何时恢复？'),
    t('Duration in ticks', '持续节拍数'),
    t(
      'Look at ticks 0 through 9. Start overriding at tick 3. Increase the duration beyond the observation window. Count base messages before and after the override.',
      '观察节拍 0 至 9。从节拍 3 开始替换。把持续时间延长到观察窗以外。统计替换前后留下的原始消息。',
    ),
    4,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('Return tick', '恢复时刻'), tex: String.raw`3+@x`, compute: (x) => 3 + x },
    {
      label: t('Later base messages', '之后的原始消息'),
      tex: String.raw`\max(0,10-@a)`,
      compute: (_x, a) => Math.max(0, 10 - a),
    },
    {
      label: t('All base messages', '全部原始消息'),
      tex: String.raw`3+@b`,
      compute: (_x, _a, b) => 3 + b,
    },
  ),
} satisfies Review;
