import type { EquationNotes } from './types';
export default {
  'computable-numbers-application-entscheidungsproblem': {
    en: [
      'Read one cell. The current state q and mark s choose a new state, a replacement mark and a move left, right or nowhere.',
      'U takes the description of M as data. Compare the digits the two machines print, even if one needs many more internal steps.',
      'Flip the nth digit of stream n. No row in a proposed complete list can agree with the new stream at every position.',
    ],
    zh: [
      '只看一格。当前状态 q 和符号 s 决定下一状态、要写入的符号，以及向左、向右还是原地不动。',
      'U 把 M 的描述当作数据。两台机器内部走的步数可以相差很大，这里只比较印出的数字。',
      '把第 n 个序列的第 n 位取反。这样造出的序列，在假设的完整列表中找不到逐位相同的一行。',
    ],
  },
  'logical-calculus-ideas-immanent-nervous': {
    en: [
      'Count active excitatory inputs at time t. Each contributes one to the total.',
      'The indicator opens the gate when the count reaches θ. A single active inhibitor inserts a zero into the product and closes it again.',
      'With two excitatory inputs, threshold two and no inhibitors, both inputs must fire. The answer appears one tick later.',
    ],
    zh: [
      '数时刻 t 的活跃兴奋性输入，每个给总数贡献 1。',
      '计数达到 θ，指示函数就变为 1。只要有一个抑制输入活跃，乘积中便出现一个零，输出随即关闭。',
      '两个兴奋输入、阈值为二且没有抑制输入时，两者必须同时激活。答案在下一拍出现。',
    ],
  },
  'mathematical-theory-communication': {
    en: [
      'Information measures surprise in bits. Halving the probability adds exactly one bit because the base is two.',
      'Weight each surprise by how often it occurs. A zero-probability event contributes zero by the limiting convention.',
      'A binary source has two outcomes with probabilities p and 1 − p. Their average surprise is greatest at a fair split.',
    ],
    zh: [
      '信息量用比特衡量意外程度。对数以 2 为底，概率减半就多一比特。',
      '按每件事发生的概率给信息量加权。按极限约定，概率为零的事件贡献为零。',
      '二元信源只有两种结果，概率为 p 和 1 − p。两边各占一半时，平均信息量最大。',
    ],
  },
  'computing-machinery-intelligence': {
    en: [
      'Record one for a correct identification and zero otherwise. This is a model of a judgment, with no scale for how confident it was.',
      'Count the ones and divide by the number of trials n. The hat distinguishes this observed rate from the underlying probability p.',
      'For independent trials with the same p, quadrupling n halves the standard deviation. Shared judges or prompts can break independence.',
    ],
    zh: [
      '辨认正确记 1，错误记 0。这个判断模型没有衡量判断者的信心。',
      '把所有的 1 相加，再除以试验次数 n。帽号表示这是观测比例，有别于背后的概率 p。',
      '若各次试验独立且 p 相同，次数增至四倍，标准差才减半。共用判断者或题目可能破坏独立性。',
    ],
  },
  'programming-computer-playing-chess': {
    en: [
      'A search that stops here uses the evaluation f. With b choices per move and d moves still to explore, a full tree has b to the power d leaves.',
      'Read the score from White’s perspective at every level. White keeps the largest child value, Black the smallest. Count one side moving as one ply.',
    ],
    zh: [
      '停止搜索时采用估值 f。如果每步有 b 种选择，还要看 d 步，完整搜索树就有 b 的 d 次方个叶子。',
      '每层都从白方视角读分。白方取子节点最大值，黑方取最小值。一方走一次算一个半回合。',
    ],
  },
  perceptron: {
    en: [
      'Each active association unit contributes its activation times its connection strength to response j. Those contributions can reinforce or cancel.',
      'If m pairs each encode one binary choice, the number of distinct labels cannot exceed the number of binary strings of length m.',
      'Take a base-two logarithm and round up because a partial bit cannot serve as another binary slot. Sufficient code space alone guarantees no learning success.',
    ],
    zh: [
      '每个联结单元把活跃程度乘以连接强度，贡献给反应 j。各项可能相互加强，也可能抵消。',
      '如果 m 对单元各编码一个二元选择，那么不同标签的数量就不能超过长度为 m 的二进制串数。',
      '取以 2 为底的对数，再向上取整，因为编码槽必须完整。只知道编码空间够用，仍无法保证学习成功。',
    ],
  },
  'programs-common-sense': {
    en: [
      'Keep every old fact. Add a rule’s conclusion h only when every premise in its set B was already known at the start of the round.',
      'If a whole round adds nothing, repeating the same positive rules cannot produce a new fact.',
      'A feasible route from P to Q can be followed by one from Q to G. The middle state must meet the second route’s starting conditions.',
    ],
    zh: [
      '保留原有事实。只有一条规则的前提集 B 在本轮开始时已全部满足，才加入结论 h。',
      '整轮没有新增事实，就算重复同一批正向规则，也推不出新事实。',
      '从 P 到 Q 的可行路线可以接上从 Q 到 G 的路线，前提是中间状态满足第二段的起始条件。',
    ],
  },
  'recursive-functions-symbolic-expressions-their': {
    en: [
      'Appending y to an empty list returns y directly. This is the stopping case.',
      'Save the first element a, append y to the rest x, then put a back in front. Only the first list is traversed.',
      'Each nonempty call creates one list cell. Unroll the recurrence n times and the copy count equals the first list’s length n.',
    ],
    zh: [
      '空表后面接 y，直接返回 y。递归在这里停止。',
      '先取出头元素 a，把 y 接在剩余部分 x 后面，再把 a 放回最前面。只需遍历第一个表。',
      '每次非空调用新建一个表单元。展开递推 n 次，复制次数就是第一个表的长度 n。',
    ],
  },
  'machine-oriented-logic-based-resolution': {
    en: [
      'Substitute a for x throughout both clauses. The two opposite literals can then cancel, leaving the other alternatives under the same substitution.',
      'To test whether S entails G, ask whether any interpretation can satisfy S and the negation of G together.',
      'Convert the combined assumptions to clauses, preserving satisfiability. Deriving the empty clause certifies contradiction. A stalled search alone proves nothing.',
    ],
    zh: [
      '在两个子句中都用 a 代替 x。正负文字配对消去后，其余部分仍要应用同一替换。',
      '想知道 S 是否蕴含 G，就看有没有一种解释能同时满足 S 和 G 的否定。',
      '把合并后的假设化成保持可满足性的子句集。推出空子句就证实矛盾。搜索卡住本身没有证明力。',
    ],
  },
  'eliza-computer-program-study-natural': {
    en: [
      'K(x) lists candidate keywords in this input. The star indicates a highest-ranked match. More than one word can tie.',
      'The chosen decomposition rule cuts the input into pieces. One piece can contain an entire phrase.',
      'The reassembly rule places those pieces in a response pattern. A fluent reply can come from rearranging text alone.',
    ],
    zh: [
      'K(x) 收集输入中命中的候选关键词。星号标出排名最高的一项，最高名次可能并列。',
      '选中的分解规则把输入切成若干段。一段可以包含整个短语。',
      '重组规则把这些片段放进回答模板。只靠重排文字也能给出流畅的回应。',
    ],
  },
  'formal-basis-heuristic-determination-minimum': {
    en: [
      'Add the cost already paid to an estimate of the remaining cost. An admissible estimate never exceeds the true cheapest remaining cost.',
      'Consistency tests one edge at a time. The estimate at u cannot exceed the cost of reaching v plus v’s estimate.',
      'For the path extended through that edge, substitute the new cost g(v). Consistency then makes f stay level or rise.',
    ],
    zh: [
      '已付代价加上剩余代价的估计，得到优先级。可采纳估计不能高估真实的最小剩余代价。',
      '一致性逐条检查边。u 的估计不能大于走到 v 的代价与 v 的估计之和。',
      '沿这条边延伸路径，代入新代价 g(v)。由一致性可知，f 只会持平或增大。',
    ],
  },
  strips: {
    en: [
      'An action is applicable only if every required positive fact is already present in the current state.',
      'First remove the delete list D, then unite the remainder with the add list A. Facts outside both lists survive.',
      'For a goal that asks for several positive facts together, the final state may contain extra facts as long as it includes every goal fact.',
    ],
    zh: [
      '只有当前状态包含全部必需的正事实时，才能使用这个动作。',
      '先去掉删除表 D，再并入添加表 A。两张表都没提到的事实保持不变。',
      '若目标要求几个正事实同时成立，终态只要包含全部目标事实即可，允许有多余事实。',
    ],
  },
  'framework-representing-knowledge': {
    en: [
      'Read from the top down. A direct observation takes priority over a default. When neither exists the slot stays unknown, marked ⊥.',
      'Each slot belongs in just one count. A default can fill a slot without adding to the number of verified observations.',
    ],
    zh: [
      '从上往下读。直接观测优先于默认值。两者都没有时，槽位保持未知，用 ⊥ 标记。',
      '每个槽只归入一类。填上默认值可以补齐槽位，却不会增加已核实的观测数。',
    ],
  },
  'computer-science-empirical-inquiry': {
    en: [
      'Count the root once, then add every level through depth d. The last expression sums a geometric series with branching factor b greater than one.',
      'The bottom level alone contains b multiplied by itself d times. This counts leaves, excluding the internal nodes.',
      'Dividing the two leaf counts gives a factor of five per level. The savings compound if recognition reliably narrows every choice.',
    ],
    zh: [
      '根节点算一次，再累加到深度 d 为止的各层。末项用等比数列求和，要求分支数 b 大于一。',
      '只算最底层，节点数等于 d 个 b 相乘。这一行仅计叶子，内部节点另算。',
      '两种叶子数相除，每层相差五倍。若识别每次都能可靠地缩小选择范围，节省的倍数就会逐层累积。',
    ],
  },
  'minds-brains-programs': {
    en: [
      'The question mark flags the disputed inference. Does executing the program E by itself establish understanding U?',
      'Change the subject of U from the operator to the whole system. A claim about one part need not hold for the whole.',
      'In this separate counting example each untested question leaves two choices. The number of possible reply tables doubles with each free entry.',
    ],
    zh: [
      '问号标出争议所在。光是执行程序 E，足以证明具备理解 U 吗？',
      '把 U 的主语从操作者换成整个系统。对局部成立的判断未必适用于整体。',
      '在另一个计数例子里，每个未测问题留下两个选择。每多一个自由表项，可选应答表的数量就翻倍。',
    ],
  },
  'new-approach-linear-filtering-prediction': {
    en: [
      'The prediction and measurement get weights 1 − K and K. Squaring each weight scales its error variance. Uncorrelated errors remove the cross term.',
      'Minimizing that quadratic gives the gain. A less reliable measurement has a larger R, so it moves the estimate less.',
      'For the next prediction, propagate the updated covariance through the motion model F, then add independent process noise covariance Q.',
    ],
    zh: [
      '预测和测量的权重分别为 1 − K 和 K。误差方差要乘权重的平方。误差不相关，交叉项才消失。',
      '把这个二次式最小化，得到增益。测量越不可靠，R 越大，带来的修正越小。',
      '预测下一刻时，用运动模型 F 传播更新后的协方差，再加上独立过程噪声的协方差 Q。',
    ],
  },
  'intelligence-without-representation': {
    en: [
      'The gate turns on at tick s and off at s + d. Including the first tick and excluding the last gives exactly d ticks in the interval.',
      'At zero the base command gets weight one. At one the override replaces it completely.',
      'Sum the gate values only inside the T observed ticks. A command extending past the window contributes only its visible part.',
    ],
    zh: [
      '开关在第 s 拍打开，到 s + d 拍关闭。计入起点、排除终点，区间中恰有 d 拍。',
      '开关为零，基础指令的权重为 1。开关为一，覆盖指令就完全替代它。',
      '只在观测到的 T 拍内把开关值加起来。指令超出窗口时，只数看得见的部分。',
    ],
  },
  'deep-blue': {
    en: [
      'Multiply each search rate by its duration to recover the number of positions examined. Divide total positions by total elapsed time.',
      'Separate tactical and quiet phases. Each rate receives a weight equal to its share of the elapsed time.',
      'Compute p from seconds spent in tactical search. Only equal durations justify a simple average of the two rates.',
    ],
    zh: [
      '每段搜索速度乘持续时间，就得到检查的局面数。总局面数再除以总耗时。',
      '分开战术阶段和平静阶段。每个速度的权重等于该阶段占总耗时的比例。',
      '用战术搜索耗时占比求 p。只有两个阶段用时相同，才适合直接把两个速度平均。',
    ],
  },
} satisfies EquationNotes;
