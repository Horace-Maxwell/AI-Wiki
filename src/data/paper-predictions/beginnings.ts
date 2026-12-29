import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'computable-numbers-application-entscheidungsproblem': {
    a: 3,
    b: 4,
    prompt: {
      en: 'Flip all three bits. What happens to the new number when the diagonal changes from 011 to 100?',
      zh: '把三位都取反。对角线从 011 换成 100，新数会怎样变？',
    },
    why: {
      en: 'Each original bit and its opposite add to one. Together the two numbers always sum to binary 111, or 7. Raising the input by one lowers its complement by one.',
      zh: '原来的每一位和反转后的那一位相加都得一。两数之和恒为二进制 111，也就是 7。原数加一，补数就减一。',
    },
  },
  'logical-calculus-ideas-immanent-nervous': {
    a: 3,
    b: 7,
    prompt: {
      en: 'Three excitatory inputs are active. Turn on the inhibitor. How does the neuron’s output change on the next tick?',
      zh: '三条兴奋输入都有效。再打开抑制位，下一拍神经元的放电值会怎样变？',
    },
    why: {
      en: 'Both codes clear the threshold of 2. The extra 4 switches on a veto. It multiplies the entire response by zero, however many excitatory contacts are active.',
      zh: '两个编码都过了阈值 2。多出的 4 打开抑制开关，把整个响应乘以零，兴奋输入再多也无济于事。',
    },
  },
  'mathematical-theory-communication': {
    a: 0.1,
    b: 0.9,
    prompt: {
      en: 'Reverse the bias of a coin. Does the average surprise per toss change?',
      zh: '把硬币的偏向反过来。每次投掷的平均信息量会怎么变？',
    },
    why: {
      en: 'The rare face swaps names. The two terms in the entropy sum trade places, leaving the same average. Try a fair coin to see where that average peaks.',
      zh: '罕见的一面换了名字。熵公式中的两项互换位置，总和不变。再把硬币调到公平，看看平均值在哪里最高。',
    },
  },
  'computing-machinery-intelligence': {
    a: 100,
    b: 400,
    prompt: {
      en: 'Keep the chance of a correct judgment at 70%. How does quadrupling the trial count affect the spread of the measured percentage?',
      zh: '每次判断正确的概率固定为 70%。独立试验次数变为四倍，测得的正确率会有多分散？',
    },
    why: {
      en: 'The variance of the proportion divides by four. Its standard deviation is the square root, so it halves. The underlying success probability never moved.',
      zh: '样本比例的方差变成四分之一。标准差要开平方，所以减半。单次判断正确的概率始终没变。',
    },
  },
  'programming-computer-playing-chess': {
    a: 10,
    b: 20,
    prompt: {
      en: 'A search looks six plies ahead. Double the choices at every position. What happens to the time spent evaluating leaves?',
      zh: '搜索向前看六步棋，双方每落一子各算一步。每个局面的选择都翻倍，评估叶子的用时怎么变？',
    },
    why: {
      en: 'The factor of two enters six times. At one million leaves per second the work grows from 1 second to 64 seconds. The rate of evaluation stays fixed.',
      zh: '每往下一层就多乘一个二，共乘六次。每秒评估一百万个叶子的速度不变，用时从 1 秒变成 64 秒。',
    },
  },
  perceptron: {
    a: 8,
    b: 9,
    prompt: {
      en: 'Use the shortest fixed-length binary codes that fit every class. Add one class. How many distinct codewords become available?',
      zh: '给每类分配尽量短的等长二进制码。再加一类，可用的不同码字数怎么变？',
    },
    why: {
      en: 'Three bits give exactly 8 patterns. A ninth class needs another whole bit, which doubles the space to 16 patterns. Seven remain unused.',
      zh: '三位刚好能写出 8 种模式。第九类迫使编码增加一整位，可用模式翻倍到 16 种，其中七种暂时用不上。',
    },
  },
  'programs-common-sense': {
    a: 1,
    b: 10,
    prompt: {
      en: 'Five rounds scan every rule. Add rules that never fire. How does the gap in inspections against a perfect index change?',
      zh: '每轮扫描所有规则，共五轮。增加永远不会触发的规则，全扫描比完美索引多做的检查会怎么变？',
    },
    why: {
      en: 'Each irrelevant rule is still checked five times. The index only follows the chain, so nine extra rules widen the gap by 45 checks.',
      zh: '无关规则也要各查五遍。索引只沿推理链走，多九条无关规则就让差距增加 45 次检查。',
    },
  },
  'recursive-functions-symbolic-expressions-their': {
    a: 5,
    b: 10,
    prompt: {
      en: 'Build a list by copying the old prefix on every append. Double the final length. How does the total number of copies change?',
      zh: '每追加一项就把旧前缀复制一遍。最终长度翻倍，总复制次数怎么变？',
    },
    why: {
      en: 'The five later appends copy prefixes of length 5 through 9. They alone cost 35 copies, on top of 10 for the first five appends.',
      zh: '后五次追加要复制长度从 5 到 9 的前缀。光这五次就要复制 35 项，前五次合计才 10 项。',
    },
  },
  'machine-oriented-logic-based-resolution': {
    a: 4,
    b: 5,
    prompt: {
      en: 'Store one more clause. How does the number of distinct pairs of possible parents change?',
      zh: '多存一条子句，可作双亲的不同子句对有多少变化？',
    },
    why: {
      en: 'The new clause can pair with each of four existing clauses once. That adds four candidate pairs. Whether a pair can resolve is a separate test.',
      zh: '新子句能与已有四条子句各配一次，多出四对候选。能否归结还要另查。',
    },
  },
  'eliza-computer-program-study-natural': {
    a: 3,
    b: 5,
    prompt: {
      en: 'Two required words must occur in order. Lengthen the sentence. How many placements can match before you check the words?',
      zh: '两个指定词必须按顺序出现。句子变长时，核对词语之前有多少种候选放法？',
    },
    why: {
      en: 'Choose any two positions. The earlier one must take the first word. Five positions give 5 × 4 ÷ 2 = 10 layouts because reversing the same pair adds nothing.',
      zh: '任选两个位置，靠前的位置必须放第一个词。五个位置有 5 × 4 ÷ 2 = 10 种布局，交换同一对位置不会增加新布局。',
    },
  },
  'formal-basis-heuristic-determination-minimum': {
    a: 5,
    b: 6,
    prompt: {
      en: 'The direct goal costs 10. Reaching A costs 4 and the last edge costs 3. Raise the estimate at A by one. What cost does A* return if ties favor the goal?',
      zh: '直达终点花 10，到 A 花 4，剩下一条边花 3。把 A 的估价调高一，平局时先取终点，A* 返回的代价会怎么变？',
    },
    why: {
      en: 'At first A has priority 9 and reveals a route costing 7. Now its priority ties the direct goal at 10. The overestimate and the tie rule together let the expensive route finish first.',
      zh: '原来 A 的优先值为 9，展开后能找到代价 7 的路线。现在它和直达终点同为 10。高估加上平局规则，让较贵的路线先到终点。',
    },
  },
  strips: {
    a: 2,
    b: 10,
    prompt: {
      en: 'Only the proof engine gets faster. What happens to total running time if the rest of the task still takes 18.1 seconds?',
      zh: '只给证明引擎提速，任务其余部分仍用 18.1 秒。总用时怎么变？',
    },
    why: {
      en: 'Divide the 104.9 seconds of proof work by the speed factor, then add the fixed time. Even an infinitely fast prover would leave 18.1 seconds.',
      zh: '把证明部分的 104.9 秒除以加速倍数，再加上固定开销。即使证明瞬间完成，也得花 18.1 秒。',
    },
  },
  'framework-representing-knowledge': {
    a: 0,
    b: 1,
    prompt: {
      en: 'A guessed slot turns out to be correct. What happens to the verified share after the inspection?',
      zh: '一个猜填的槽位碰巧猜对了。核实以后，已验证比例会怎么变？',
    },
    why: {
      en: 'The entry keeps its value and gains evidence. The count of verified slots rises from two of six to three of six. Correct guesses were still guesses until checked.',
      zh: '数值没变，但有了证据。六个槽位里已核实的从两个增加到三个。猜对了也得核查后才能算已验证。',
    },
  },
  'computer-science-empirical-inquiry': {
    a: 2,
    b: 5,
    prompt: {
      en: 'Keep more moves at each of four levels. What happens to the ratio of full-tree leaves to retained leaves?',
      zh: '四层搜索每层都多保留一些走法。完整树的叶子数与保留的叶子数之比怎么变？',
    },
    why: {
      en: 'The full tree stays at 10,000 leaves. The smaller tree grows from 16 to 625 leaves. A larger denominator cuts the ratio, even though you now evaluate more moves.',
      zh: '完整树仍有 10,000 个叶子。保留的叶子从 16 增到 625 个。分母增大让比值变小，实际要算的走法却更多。',
    },
  },
  'minds-brains-programs': {
    a: 6,
    b: 8,
    prompt: {
      en: 'Two entries in an eight-answer binary table are still unchecked. Verify both. How many alternative tables can still agree?',
      zh: '一张八题的二元答案表还有两题没查。把两题都核对后，仍与已查答案相符的其他表会有多少？',
    },
    why: {
      en: 'Two free bits allow four tables, including the intended one. Fix both bits and only that table survives. Complete agreement here says nothing about the next unseen question.',
      zh: '两个自由位允许四张表，其中一张是目标表。两位都固定后只剩目标表。这里全部答对，也无法说明碰到没见过的题会怎样。',
    },
  },
  'new-approach-linear-filtering-prediction': {
    a: 4,
    b: 12,
    prompt: {
      en: 'The prediction is 10 and the sensor still says 14. Increase the uncertainty of the sensor. Where does the updated estimate move?',
      zh: '预测值是 10，传感器仍读到 14。把传感器的不确定性调高，更新后的位置往哪里移？',
    },
    why: {
      en: 'The sensor initially gets half the weight. Tripling its variance cuts its weight to a quarter. Only one unit of the four-unit discrepancy now reaches the estimate.',
      zh: '起初传感器权重为一半。它的方差增至三倍后，权重只剩四分之一。四个单位的偏差只把估计往上推了一个单位。',
    },
  },
  'intelligence-without-representation': {
    a: 7,
    b: 10,
    prompt: {
      en: 'An override begins at tick 3. Watch only ticks 0 to 9. What happens to the count of ordinary messages if the override lasts even longer?',
      zh: '从第 3 拍开始覆盖，只观察第 0 至 9 拍。再延长覆盖，普通消息数会怎样变？',
    },
    why: {
      en: 'All seven observable ticks after the switch are already covered. The three earlier messages stay in the count. Extending the override outside the window changes nothing here.',
      zh: '从切换开始，能看到的七拍已经全被覆盖。前三条普通消息仍在统计中。覆盖延伸到观察窗外，在这里看不出区别。',
    },
  },
  'deep-blue': {
    a: 60,
    b: 90,
    prompt: {
      en: 'A chess engine processes tactical positions at half its usual rate. Spend more of the same 120 seconds on tactics. How does the mean rate change?',
      zh: '国际象棋引擎处理战术局面的速度只有平时一半。把固定的 120 秒中更多时间分给战术局面，平均速度会怎样变？',
    },
    why: {
      en: 'The slower phase occupies three quarters of the second run. In millions of positions per second, the weighted rate is 100 × 0.75 + 200 × 0.25 = 125.',
      zh: '第二次运行有四分之三时间花在慢速阶段。按时长给两种速度加权，以百万局面每秒为单位，结果是 100 × 0.75 + 200 × 0.25 = 125。',
    },
  },
} satisfies Record<string, PredictionPrompt>;
