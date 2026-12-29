import type { StepSolution } from './types';
export default {
  'computable-numbers-application-entscheidungsproblem': {
    answer: {
      en: 'Write down the other machine’s transition rules, its starting state and the input. An interpreter can then simulate one transition at a time. Knowing how to take the next step gives no general way to predict whether the run will stop.',
      zh: '把另一台机器的转移规则、初始状态和输入写下来。解释器就能一步步模拟。知道下一步怎么走，仍然没有通用办法预言运行会不会停下来。',
    },
    to: 'research',
  },
  'logical-calculus-ideas-immanent-nervous': {
    answer: {
      en: 'In this idealized cell, the inhibitory bit I gates the threshold result. With three active excitatory contacts the threshold is already met. Changing I from zero to one forces the next output to zero.',
      zh: '在这个理想化细胞中，抑制位 I 控制阈值判断能否生效。三路兴奋输入已经过阈值。把 I 从零变成一，下一拍的输出就会归零。',
    },
    math: 'y=\\mathbf1[E\\ge 2](1-I)',
    to: 'model',
  },
  'mathematical-theory-communication': {
    answer: {
      en: 'The rare event carries more surprise on the toss where it happens. Relabeling the outcomes swaps both their surprises and their frequencies. The two terms in the average simply trade places.',
      zh: '罕见的那一面出现时，意外程度更大。把两面换个名字，意外程度和出现频率也一同对调。求平均的两项只是换了位置。',
    },
    math: 'H(p)=-p\\log_2 p-(1-p)\\log_2(1-p)=H(1-p)',
    to: 'model',
  },
  'computing-machinery-intelligence': {
    answer: {
      en: 'The interrogator sees written exchanges with hidden respondents. For a fixed version of the game, count correct identifications over repeated trials. Record the time limit and who the judges were before comparing two scores.',
      zh: '询问者看到的是与隐去身份的对话者之间的文字往来。固定游戏规则，多次试验，统计辨认正确的比例。比较分数之前，记下时间限制和评委人选。',
    },
    to: 'research',
  },
  'programming-computer-playing-chess': {
    answer: {
      en: 'In a uniform tree with b moves per position, each current leaf produces b children. With ten choices, one extra ply multiplies the leaf count by ten. Pruning or forced moves change this estimate.',
      zh: '在每个局面都有 b 个走法的均匀树上，一个叶子会长出 b 个子节点。若每处有十种选择，多搜一手，叶子总数就乘十。剪枝或必走的棋会改变这个估计。',
    },
    math: 'b^{d+1}-b^d=(b-1)b^d',
    to: 'model',
  },
  perceptron: {
    answer: {
      en: 'With binary outputs, k bits distinguish at most two to the power k patterns. Eight classes fit in three bits. A ninth needs four. Counting available codes leaves a separate question of whether the perceptron can learn the desired mapping.',
      zh: '二值输出有 k 位，最多能区分二的 k 次方种模式。八类用三位就够了，第九类需要四位。编码够用以后，还得另问感知机能否学会指定的对应关系。',
    },
    math: '2^k\\ge C,\\quad k_{\\mathrm{min}}=\\lceil\\log_2 C\\rceil',
    to: 'model',
  },
  'programs-common-sense': {
    answer: {
      en: 'For example, give the program “the key is in the closed box” and “the agent cannot reach through the lid.” A rule must connect those facts to the missing precondition for picking up the key. Check the exceptions, such as another opening.',
      zh: '例如，告诉程序“钥匙在合着盖子的盒里”和“手不能穿过盒盖”。还得有规则把它们和取钥匙所缺的前提连起来。别忘了排查例外，比如盒子另有开口。',
    },
    to: 'research',
  },
  'recursive-functions-symbolic-expressions-their': {
    answer: {
      en: 'Stop recursion at an atom. For a pair, transform the first element and the rest separately, then join them with cons. Repeatedly appending by copying a growing prefix instead would copy each old element many times.',
      zh: '遇到原子就结束递归。遇到序对，分别处理首项和其余部分，再用 cons 连接。若每次都复制已有前缀来追加，旧元素就会被一遍遍复制。',
    },
    to: 'research',
  },
  'machine-oriented-logic-based-resolution': {
    answer: {
      en: 'Find complementary literals after a consistent substitution. Resolve them away and keep the remaining alternatives. Deriving the empty clause from the premises and a negated goal shows they cannot all hold, so the premises entail the goal.',
      zh: '用一致的代换找出互补文字。消去这一对，保留其余候选。若从前提和目标的否定推出空子句，就说明它们不能同时成立，因而前提蕴含目标。',
    },
    math: '(P\\lor Q),\\,(\\neg P\\lor R)\\vdash Q\\lor R',
    to: 'research',
  },
  'eliza-computer-program-study-natural': {
    answer: {
      en: 'A rule keyed to “mother” could send both “My mother likes chess” and “I miss my mother” to a question about family. This invented pair tests a keyword rule. Try removing that one word.',
      zh: '一条以“母亲”为关键词的规则，可能把“母亲喜欢下棋”和“我想念母亲”都转成关于家庭的提问。这是用来测试关键词规则的例句。试着删掉这个词。',
    },
    to: 'research',
  },
  'formal-basis-heuristic-determination-minimum': {
    answer: {
      en: 'Use nonnegative costs, a heuristic that never overestimates the remaining cost and a zero estimate at the goal. In graph search, reopen a state if a cheaper route reaches it, or require consistency. A goal can enter the queue before a cheaper path is found.',
      zh: '边代价非负，启发式不高估剩余代价，终点估值为零。图搜索中，找到更便宜的路径时要能重开状态，或要求启发式满足一致性。终点刚入队时，更便宜的路可能还没找到。',
    },
    math: 'f(n)=g(n)+h(n),\\quad h(n)\\le h^*(n)',
    to: 'research',
  },
  strips: {
    answer: {
      en: 'Check the action’s preconditions in state S. For a move, remove the old location in the delete list D, then insert the new one in the add list A. Facts that appear on neither list survive. Forgetting the deletion could leave the robot in two rooms at once.',
      zh: '先在状态 S 里检查动作前提。移动时按删除表 D 删掉旧位置，再按添加表 A 加进新位置。两张表都没提到的事实照旧。漏删一项，机器人就可能同时出现在两个房间里。',
    },
    math: "S'=(S\\setminus D)\\cup A",
    to: 'paper-formula',
  },
  'framework-representing-knowledge': {
    answer: {
      en: 'Mark the slot as filled by default. If you expect a door to open inward, leave that value replaceable until you see the hinges or try the door. A guess that proves correct still had a different source from an observation.',
      zh: '在槽位旁标明“默认”。猜测门向内开时，先允许替换这个值，直到看清门铰链或试过门。哪怕猜对了，猜测和观察的依据仍然不同。',
    },
    to: 'research',
  },
  'computer-science-empirical-inquiry': {
    answer: {
      en: 'Instrument a problem solver. Compare which states it inspects, which it discards and where it stalls with predictions made by the proposed mechanism. A successful final move alone is compatible with many different searches.',
      zh: '记录求解器检查、舍弃了哪些状态，又在哪里卡住。把这些记录与所提机制的预言逐一比较。只看最后一步走对了，许多种搜索方法都能解释。',
    },
    to: 'research',
  },
  'minds-brains-programs': {
    answer: {
      en: 'The replies establish a pattern of behavior on the questions asked. Searle argues that the person could follow symbol rules without knowing their meaning. Whether the entire system understands remains disputed.',
      zh: '回答能说明它在所问问题上的行为。塞尔认为，屋里的人可以照符号规则操作，却不懂符号的意思。包括规则和工具在内的整个系统是否理解，仍有争议。',
    },
    to: 'limits',
  },
  'new-approach-linear-filtering-prediction': {
    answer: {
      en: 'For unbiased, uncorrelated scalar errors, the estimate with smaller variance gets more weight. With prediction variance four and measurement variance R, only a fraction of the four-unit disagreement moves into the estimate. Equal variances put it halfway.',
      zh: '标量误差无偏且彼此不相关时，方差较小的一方权重更大。预测方差为四，测量方差为 R，四个单位的分歧只会按一定比例影响估计。两边方差相等，结果就取中点。',
    },
    math: 'K=\\frac{4}{4+R},\\quad \\hat x=10+4K',
    to: 'model',
  },
  'intelligence-without-representation': {
    answer: {
      en: 'A short sensor-to-action loop can turn the wheels as soon as a nearby obstacle is detected. In the timing example an avoidance message temporarily suppresses the ordinary command. No complete map is needed for that turn.',
      zh: '短短一条感知到动作的回路，一发现近处障碍物就能让轮子转向。计时算例里，避障信号暂时压住了普通指令。完成这次转弯用不着整张地图。',
    },
    to: 'model',
  },
  'deep-blue': {
    answer: {
      en: 'Positions need different amounts of work. If tactical positions run at half speed, spending half the clock on them gives three quarters of the usual throughput. Weight the rates by time before adding them.',
      zh: '不同局面所需的工作量不同。战术局面的处理速度若只有平时一半，在它们上面用掉一半时间，总吞吐率就是平时的四分之三。先按用时给速率加权，再相加。',
    },
    math: '\\tfrac12r+\\tfrac12\\cdot\\tfrac12r=\\tfrac34r',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;
