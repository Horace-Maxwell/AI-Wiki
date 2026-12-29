import type { EvidenceCheck } from './types';
export default {
  'computable-numbers-application-entscheidungsproblem': {
    claim: {
      en: 'A universal machine can simulate a specified computation.',
      zh: '通用机可以模拟给定的计算。',
    },
    overreach: {
      en: 'A universal machine can decide whether any simulation will halt.',
      zh: '通用机可以判定任意一次模拟会不会停机。',
    },
    why: {
      en: 'An interpreter can always take the next prescribed step. A decision procedure would also have to finish when the machine it studies runs forever. That extra obligation changes the problem.',
      zh: '解释器能按规则执行下一步。判定程序还必须在被模拟机器永远运行时给出答案并停下。多出这项要求，问题就变了。',
    },
  },
  'logical-calculus-ideas-immanent-nervous': {
    claim: {
      en: 'Different circuits can agree on the same logical input–output rule.',
      zh: '不同电路可以实现相同的输入输出逻辑。',
    },
    overreach: {
      en: 'Matching the firing table identifies the circuit used in a brain.',
      zh: '对上放电表，就能认定大脑用了哪种电路。',
    },
    why: {
      en: 'The table records a bit at each time step. It leaves out voltages and chemistry. More than one physical mechanism can agree on all those bits.',
      zh: '表格在每个时刻只记一位，电压和化学过程都没有记录。不同的物理机制完全可能给出相同的位序列。',
    },
  },
  'mathematical-theory-communication': {
    claim: {
      en: 'A fair binary source maximizes entropy per draw among independent binary sources.',
      zh: '独立二元信源中，两种结果等可能时单次熵最大。',
    },
    overreach: {
      en: 'A message with higher source entropy carries more meaning for the reader.',
      zh: '信源熵越高，读者从消息中得到的含义越丰富。',
    },
    why: {
      en: 'The formula sees probabilities. Replace meaningful labels with arbitrary marks and keep their frequencies fixed. The entropy calculation stays exactly the same.',
      zh: '公式用的是概率。把有意义的标签换成任意记号，只要频率不变，算出的熵就完全一样。',
    },
  },
  'computing-machinery-intelligence': {
    claim: {
      en: 'The imitation game specifies a judgment that an experimenter could count.',
      zh: '模仿游戏规定了一项实验者可以计数的判断。',
    },
    overreach: {
      en: 'The paper measured the fraction of judges fooled in a timed trial.',
      zh: '论文实测了限时试验中受骗评委的比例。',
    },
    why: {
      en: 'Look for a sample of judges, their conversations and a tally. Turing gave a forecast. The variability calculation here uses a hypothetical trial design.',
      zh: '找一找评委样本、谈话记录和判定总数。图灵给出的是预测。这里的波动幅度来自假设的试验设计。',
    },
  },
  'programming-computer-playing-chess': {
    claim: {
      en: 'Doubling a fixed branching factor multiplies work at every ply of a full search.',
      zh: '在完整搜索树里，固定分支数翻倍会在每一层放大工作量。',
    },
    overreach: {
      en: 'Doubling the search depth doubles the number of boards to evaluate.',
      zh: '搜索深度翻倍，需要评估的棋盘也翻倍。',
    },
    why: {
      en: 'Each new ply branches from every leaf. In a uniform tree the leaf count is exponential in depth. Forced replies and pruning change the count in a game.',
      zh: '新一层从每个叶子继续分叉。均匀树的叶子数随深度指数增长。实战中的必应手和剪枝会改变这个数。',
    },
  },
  perceptron: {
    claim: {
      en: 'Enough output patterns are a necessary condition for assigning distinct codes.',
      zh: '要分配不同的编码，输出模式得足够多。',
    },
    overreach: {
      en: 'Enough output patterns ensure the perceptron can learn the desired labels.',
      zh: '只要输出模式足够多，感知机就能学会目标标签。',
    },
    why: {
      en: 'Count the available names first. Then ask whether the input features and learning rule can separate the examples assigned to those names. The count settles only the first question.',
      zh: '先数有多少个名字，再问输入特征和学习规则能否区分分到各个名字的样本。计数只回答了前一个问题。',
    },
  },
  'programs-common-sense': {
    claim: {
      en: 'A rule system can derive an action from stated facts and implications.',
      zh: '规则系统能从给定事实和蕴含关系推出行动。',
    },
    overreach: {
      en: 'The worked plan shows how to select the right facts in an unfamiliar setting.',
      zh: '算出的计划说明了在陌生环境里怎样选对事实。',
    },
    why: {
      en: 'Try removing one premise. The chain can stop even if a person would supply the missing fact immediately. Getting relevant premises into the system is a separate task.',
      zh: '删去一个前提试试。人可能马上补出常识，推理链却会停下。让系统得到相关前提本身就是另一项任务。',
    },
  },
  'recursive-functions-symbolic-expressions-their': {
    claim: {
      en: 'A new list can share the second argument of append as its tail.',
      zh: '新列表可以把 append 的第二个参数直接当作尾部。',
    },
    overreach: {
      en: 'Sharing the tail makes later edits to either list independent.',
      zh: '共享尾部后，两个列表可以彼此独立地原地修改。',
    },
    why: {
      en: 'Follow both pointers to the same pair. A change there is visible along either path. The allocation saving assumes that shared data can stay intact.',
      zh: '沿两条指针走，最后到的是同一对。原地改动会从两条路径都看得到。省掉复制的前提是共享部分能保持原样。',
    },
  },
  'machine-oriented-logic-based-resolution': {
    claim: {
      en: 'An empty clause closes a sound refutation.',
      zh: '可靠的归结推理推出空子句，就完成了反驳。',
    },
    overreach: {
      en: 'An unsuccessful timed search establishes that the clauses are satisfiable.',
      zh: '限时搜索没有成功，说明子句集可满足。',
    },
    why: {
      en: 'A finite deadline can interrupt a proof before its last inference. In first-order logic a search may also continue indefinitely. A timeout leaves the question open.',
      zh: '截止时间可能正好截断最后一步。一阶逻辑搜索也可能一直继续。超时只说明问题尚未解决。',
    },
  },
  'eliza-computer-program-study-natural': {
    claim: {
      en: 'A script can reuse words supplied by a visitor to produce a plausible reply.',
      zh: '脚本能借用访客说过的词，组成听起来合理的回答。',
    },
    overreach: {
      en: 'The sample dialogue measures how often visitors believe the script understands.',
      zh: '示例对话测出了访客相信脚本理解了话语的比例。',
    },
    why: {
      en: 'A transcript supplies an existence example. To estimate a rate, we would need a defined group of visitors, an explicit question and their answers.',
      zh: '一段记录说明这样的交谈可以发生。要估计比例，还得界定访客群体、明确怎么问，并收集他们的回答。',
    },
  },
  'formal-basis-heuristic-determination-minimum': {
    claim: {
      en: 'Overestimating the remaining cost can let a longer route reach the front of the queue.',
      zh: '高估剩余代价可能让较长的路线先排到队首。',
    },
    overreach: {
      en: 'The most accurate heuristic will also give the shortest running time.',
      zh: '估计最准的启发函数运行时间也最短。',
    },
    why: {
      en: 'Queue priorities determine which states get expanded. Timing also includes the cost of computing the estimate. Count both before comparing two heuristics.',
      zh: '队列优先级决定展开哪些状态。总耗时还包括计算估计值的时间。比较两种启发函数时，两笔账都要算。',
    },
  },
  strips: {
    claim: {
      en: 'The timing includes work spent proving facts during planning.',
      zh: '计时里包括规划阶段证明事实的开销。',
    },
    overreach: {
      en: 'The timing tells us how long the robot took to execute the plan.',
      zh: '计时说明机器人执行计划用了多久。',
    },
    why: {
      en: 'The planner can change its description of the world without a motor moving. A plan can be found even for an action the laboratory robot cannot perform.',
      zh: '规划器能在电机完全不动时更新对世界的描述。即便实验室里的机器人做不出某个动作，规划器仍可能找到包含它的计划。',
    },
  },
  'framework-representing-knowledge': {
    claim: {
      en: 'A default can fill a slot until an observation replaces it.',
      zh: '观察结果到来前，可以用默认值填槽。',
    },
    overreach: {
      en: 'A frame with every slot filled contains a complete set of observations.',
      zh: '框架中每个槽都有值，说明观察已经齐全。',
    },
    why: {
      en: 'Ask where each value came from. Inferring the usual color of a chair and seeing that color are different sources of evidence, even when they agree.',
      zh: '逐个追问这些值从哪里来。按常见情况推测椅子的颜色，和亲眼看见这种颜色，哪怕答案一样，证据也不同。',
    },
  },
  'computer-science-empirical-inquiry': {
    claim: {
      en: 'A selective search can shrink the number of candidates examined.',
      zh: '选择性搜索能减少要考察的候选项。',
    },
    overreach: {
      en: 'The smaller search establishes that intelligence requires symbolic processing.',
      zh: '搜索规模缩小，证明智能必须依靠符号处理。',
    },
    why: {
      en: 'The tree compares two search policies inside one representation. Establishing necessity would require addressing systems outside that representation as well.',
      zh: '这棵树比较的是同一种表示下的两种搜索策略。要论证这种表示必不可少，还得讨论采用其他表示的系统。',
    },
  },
  'minds-brains-programs': {
    claim: {
      en: 'Several response rules can agree on every question asked so far.',
      zh: '多套答题规则能在已问过的所有问题上给出相同回答。',
    },
    overreach: {
      en: 'Matching all observed replies settles whether the responder understands.',
      zh: '只要对上已经观察到的回答，就能判定回答者是否理解。',
    },
    why: {
      en: 'Change one untested entry. The observed conversation stays intact. This illustrates a gap between behavior and mechanism, while the philosophical dispute about understanding remains open.',
      zh: '改掉一个没问过的条目，已观察到的对话仍然不变。这说明行为与内部机制之间有距离，关于理解的哲学争议仍在。',
    },
  },
  'new-approach-linear-filtering-prediction': {
    claim: {
      en: 'A noisier unbiased measurement receives less weight in this scalar update.',
      zh: '这个标量更新中，无偏观测越嘈杂，分到的权重越小。',
    },
    overreach: {
      en: 'Reducing the reported sensor variance compensates for a persistent bias.',
      zh: '把传感器报告的方差调低，可以补偿持续偏差。',
    },
    why: {
      en: 'Lower variance increases the gain. A sensor that consistently reads too high would pull the estimate farther upward. Estimating a bias requires modeling it.',
      zh: '方差调低会增大增益。若传感器一直偏高，估计反会被拉得更高。要估计偏差，得把它写进模型里。',
    },
  },
  'intelligence-without-representation': {
    claim: {
      en: 'Several behavior layers operated together on the described robots.',
      zh: '文中所述机器人曾同时运行多层行为模块。',
    },
    overreach: {
      en: 'The layer counts measure a speed advantage over central planning.',
      zh: '层数测出了相对于集中规划的速度优势。',
    },
    why: {
      en: 'Count the layers, then look for the second system running the same task on comparable hardware. The layer count alone supplies no such timing comparison.',
      zh: '数完层数，再找另一套系统在相当硬件上执行同一任务的记录。单靠层数给不出这样的计时对照。',
    },
  },
  'deep-blue': {
    claim: {
      en: 'The number of positions examined per second varied with the board.',
      zh: '每秒考察的局面数会随棋局而变。',
    },
    overreach: {
      en: 'The match outcome isolates the contribution of search speed to winning.',
      zh: '比赛结果单独测出了搜索速度对获胜的贡献。',
    },
    why: {
      en: 'The match tested a complete player. To isolate speed, hold evaluation and opening preparation fixed and vary only the search budget over matched positions.',
      zh: '比赛考验了整套棋手系统。要单看速度，可以固定评估函数和开局准备，在配对局面中只改变搜索预算。',
    },
  },
} satisfies Record<string, EvidenceCheck>;
