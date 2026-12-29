import { lesson } from '../../lib/paper-picture';

export default {
  'computable-numbers-application-entscheidungsproblem': lesson(
    'diagonal',
    [
      'Read the three blue cells down the diagonal. The left bit has weight four. Flip it first.',
      'The two low bits encode a number from zero to three. Subtracting it from three flips both bits.',
      'The new code @c differs from row one at its first bit, row two at its second, and row three at its third.',
    ],
    [
      '沿对角线读三个蓝格。最左一位权重是四，先翻转它。',
      '低两位表示零到三的数，用三减去它就同时翻转两位。',
      '新编码 @c 在第一位与首行不同，第二位与次行不同，第三位与末行不同。',
    ],
  ),
  'logical-calculus-ideas-immanent-nervous': lesson(
    'veto',
    [
      'The top three wires supply @a active inputs. A count of two is enough to reach the threshold.',
      'The dashed wire has its own job. When its bit is one, it blocks the entire response.',
      'The gate emits @c one tick later. Compare codes 3 and 7 to isolate the veto.',
    ],
    [
      '上面三条线送入 @a 个活跃信号。两个就能达到阈值。',
      '虚线另有作用。它的值为一时会阻断整个反应。',
      '过一拍后，门输出 @c。比较编码 3 和 7，单独看否决效果。',
    ],
  ),
  'mathematical-theory-communication': lesson(
    'coin',
    [
      'At probability @x, multiply the surprise of heads by how often heads occurs. The blue point is the heads term alone.',
      'Tails has probability 1 − @x. Its contribution follows the mirror image of the heads curve. The horizontal axis still measures the probability of heads.',
      'A fair coin reaches the peak at one bit. A nearly certain result makes the next toss easier to predict.',
    ],
    [
      '正面概率为 @x 时，用正面的信息量乘它出现的概率。蓝点只表示正面这一项。',
      '反面的概率是 1 − @x。反面这项的曲线是正面曲线的镜像。横轴始终表示正面概率。',
      '公平硬币在一比特处达到峰值。结果越确定，下一次越好猜。',
    ],
  ),
  'computing-machinery-intelligence': lesson(
    'sampling',
    [
      'The single judgment has variance @a. More trials leave this starting value unchanged.',
      'Averaging @x independent judgments divides that variance by @x.',
      'The blue band extends one standard deviation either side of 70%. Quadruple the count to halve its width.',
    ],
    [
      '一次判断的方差是 @a。增加试验次数，这个起点也不变。',
      '平均 @x 次独立判断，方差就除以 @x。',
      '蓝带向 70% 两侧各延伸一个标准差。把次数变为四倍，宽度减半。',
    ],
  ),
  'programming-computer-playing-chess': lesson(
    'branches',
    [
      'Each layer multiplies the previous count by @x. Outlines use 30 choices. Heights show log₁₀(1 + leaves).',
      'Two blocks of three plies multiply their counts. Depth six has @b leaves.',
      'A million leaves take one second here. Compare 18 and 20 choices to find the one-minute boundary.',
    ],
    [
      '每层把上一层数量乘 @x。外框按 30 种选择。高度为 log₁₀(1 + 叶子数)。',
      '两个三层块的数量相乘，到第六层有 @b 个叶子。',
      '这里每秒处理一百万个叶子。比较 18 与 20 个选择，找出一分钟的分界。',
    ],
  ),
  perceptron: lesson(
    'words',
    [
      'Each filled square needs a different label. The unrounded logarithm measures the information required.',
      'A fixed-length code needs whole bits. Round upward to @b even if a single class crosses the boundary.',
      'Each extra bit doubles the available squares. Outlined squares are unused codes.',
    ],
    [
      '每个实心格都需要不同标签。未取整的对数表示所需信息量。',
      '定长编码只能用整数位。即使只有一个类越过边界，也要向上取整到 @b。',
      '每多一位，可用方格数翻倍。空心格代表未用的编码。',
    ],
  ),
  'programs-common-sense': lesson(
    'scan',
    [
      'Each line is one scan. Only one of the @a rules advances the chain in that round.',
      'Multiply by five scans. The narrow blue part is the share of each scan that produced the next fact.',
      'An ideal index would inspect five useful rules. The remaining @c checks measure work that could be avoided.',
    ],
    [
      '每行表示一轮扫描。@a 条规则里只有一条能让这轮的链向前延伸。',
      '要做五轮扫描。蓝色部分表示每轮真正推出下个事实的占比。',
      '理想索引只查五条有用规则。其余 @c 次检查是可省的工作。',
    ],
  ),
  'recursive-functions-symbolic-expressions-their': lesson(
    'copy',
    [
      'Bar height counts earlier cells copied at each append. The last append copies @a cells.',
      'Pair the first bar with the last. The dashed line marks their average height, also the mean of the sequence.',
      'The sum is @c copied cells. Doubling the final length more than doubles the copying work.',
    ],
    [
      '柱高表示每次追加复制的旧单元数。最后一次要复制 @a 格。',
      '把首柱和末柱配对。虚线表示它们的平均高度，也是整列的均值。',
      '累计复制 @c 格。终表长度翻倍，复制工作量增加到两倍以上。',
    ],
  ),
  'machine-oriented-logic-based-resolution': lesson(
    'pairs',
    [
      'Each clause can pair with @a others. The pale diagonal removes pairing a clause with itself.',
      'The two triangles represent the same pairs in opposite orders. Large inputs show only the first ten rows and columns.',
      'Keep one triangle. Its full size is @c possible pairs, before checking for compatible literals.',
    ],
    [
      '每条子句可搭配 @a 条其他子句。浅色对角线去掉自己配自己。',
      '两个三角区表示顺序相反的同一批对子。大输入只画前十行和前十列。',
      '只留一半三角区。检查文字能否匹配之前，完整候选数为 @c 对。',
    ],
  ),
  'eliza-computer-program-study-natural': lesson(
    'anchors',
    [
      'Place the first required word at the start. The second has @a positions left.',
      'Each cell chooses two different positions. The upper triangle places the first word earlier. The grid caps at ten words.',
      'Only the forward order is allowed. There are @c layouts before the script checks the words.',
    ],
    [
      '把第一个必需词放在开头，第二个词就还有 @a 个位置。',
      '每格选两个不同位置。上三角表示第一个词在前。方阵最多示意十个词。',
      '只允许先后顺序正确的布局。检查实际词语之前有 @c 种。',
    ],
  ),
  'formal-basis-heuristic-determination-minimum': lesson(
    'paths',
    [
      'A has cost 4 so far. Add the estimate @x and compare @a with the direct route’s 10.',
      'Blue marks the winning branch. At a tie this example takes the complete route first.',
      'At 4 the estimate already exceeds the true remainder. The wrong route first wins at 6.',
    ],
    [
      '到 A 已花 4。加估计 @x，再把 @a 与直达的 10 比较。',
      '蓝色是抢先出队的一支。这里约定平局先取完整路线。',
      '估计为 4 时已经高于真实余程。到 6 时错误路线才首次胜出。',
    ],
  ),
  strips: lesson(
    'prover',
    [
      'The gold segment is the fixed work. No change to proving speed can remove it.',
      'Divide the original proof time by @x. Only the blue segment shrinks.',
      'Add both segments. The unfilled part of the bottom strip is time saved from 123 seconds.',
    ],
    [
      '金色段是固定开销。无论证明器多快都省不掉。',
      '原证明时间除以 @x。缩短的只有蓝色段。',
      '两段相加。底条的空白部分是相对原来 123 秒省下的时间。',
    ],
  ),
  'framework-representing-knowledge': lesson(
    'slots',
    [
      'Question marks stand for guesses. Checking a guess can confirm or replace its value.',
      'The last empty slot has no value to revise. The fourth inspection gives it a value for the first time.',
      'Only check marks count as direct observations. Divide their count by six for verified coverage.',
    ],
    [
      '问号代表猜测。核查后可能确认它，也可能替换它。',
      '最后的空槽没有旧值可改。第四次检查才第一次给它赋值。',
      '只把勾号计为直接观测。勾号数除以六就是核实覆盖率。',
    ],
  ),
  'computer-science-empirical-inquiry': lesson(
    'select',
    [
      'Compare solid bars with the ten-way outline at depth two. Heights use log₁₀(1 + leaves).',
      'After four steps, only @b leaves remain in the reduced tree. No discarded move can reappear here.',
      'The full tree has 10,000 leaves. Dividing by @b measures work saved only if each leaf costs the same.',
    ],
    [
      '看第二层实心柱与十叉树外框。高度按 log₁₀(1 + 叶子数) 计算。',
      '四步后，缩小的树里只剩 @b 个叶子。被删的走法不会在这里重现。',
      '全树有 10,000 个叶子。仅在每个叶子成本相同时，除以 @b 才能衡量工作量比。',
    ],
  ),
  'minds-brains-programs': lesson(
    'tables',
    [
      'Every check mark fixes one reply. Each question mark leaves a binary choice open.',
      'The @a free answers can vary independently, producing @b complete answer tables.',
      'Remove one candidate table. There are still @c alternatives consistent with the checked replies.',
    ],
    [
      '每个勾号固定一个回答。每个问号还留有一次二选一。',
      '余下 @a 个答案可独立变化，形成 @b 张完整应答表。',
      '除去其中一张候选表，还剩 @c 张与已核查回答一致的其他表。',
    ],
  ),
  'new-approach-linear-filtering-prediction': lesson(
    'sensor',
    [
      'Blue shows the fraction of the four-unit gap assigned to the sensor. Raise the measurement variance and the fraction shrinks.',
      'Multiply that fraction by the four-unit gap. This gives the correction, before adding back the prior.',
      'The dot is the updated estimate. Equal variances put it exactly halfway at 12.',
    ],
    [
      '蓝色表示四个单位的差距中要听取传感器意见的比例。测量方差越大，这一份越小。',
      '比例乘四个单位的差距，得到修正量。此时还没加回原预测。',
      '圆点是更新后的估计。两边方差相等时，它恰好落在中点 12。',
    ],
  ),
  'intelligence-without-representation': lesson(
    'override',
    [
      'Each box represents one tick. Input B takes over at tick 3 and stops before tick @a.',
      'Count the A boxes after the override. If the signal returns at 10 or later, that count is zero.',
      'Add the three earlier A messages. Extending the override beyond this window changes no visible box.',
    ],
    [
      '每格是一拍。输入 B 从第 3 拍接管，在第 @a 拍前结束。',
      '数替换结束后的 A 格。若第 10 拍或更晚才恢复，数量就是零。',
      '再加上前面三条 A 消息。让替换延续到窗口外不会改变可见方格。',
    ],
  ),
  'deep-blue': lesson(
    'clock',
    [
      'Blue represents tactics. At 100 million positions per second this part covers @a million positions.',
      'Gold represents quiet play. Each second contributes twice as many positions, so the two strips can have different proportions.',
      'Divide the total positions by 120 seconds. Equal times give 150 million per second.',
    ],
    [
      '蓝色代表战术局面。每秒处理一亿个，这一段共处理 @a 百万个局面。',
      '金色代表平静局面。每秒处理数是两倍，两条的占比就可能不同。',
      '总局面数除以 120 秒。两段用时相等时，平均每秒处理 1.5 亿个。',
    ],
  ),
};
