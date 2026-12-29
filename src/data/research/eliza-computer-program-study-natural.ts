import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'eliza-computer-program-study-natural',
  edition: 'Communications of the ACM, 1966',
  question: t(
    'How can a program ask about your train without knowing what a train is?',
    '程序不知道火车是什么，怎么还能追问你那趟车？',
  ),
  baseline: t(
    'Type “I missed my train”. A program can turn that into “What happened after you missed your train?” by saving part of the sentence, changing a pronoun and inserting the result into a question. The reply is tied to your words even if the program knows nothing about timetables.',
    '输入“我错过了我的火车”。程序可以保留一部分句子，替换代词，再把结果填进问句，生成“你错过你的火车后发生了什么？”回答扣住了原话，程序却可以对时刻表一无所知。',
  ),
  mechanism: t(
    'ELIZA separates the engine from a script. A keyword can have a precedence rank and several decomposition patterns. The digit zero in a decomposition stands for a variable-length run of words. A matching pattern binds pieces. A reassembly rule can refer to them by position. The formula sketches one successful branch after a keyword is chosen.',
    'ELIZA 把执行引擎和脚本分开。关键词可以有优先级和多条分解模式。分解式里的数字零代表长度可变的词串。匹配成功后就绑定各片段。重组规则能按位置引用片段。下式示意选定关键词后的一条成功分支。',
  ),
  formula: String.raw`\begin{aligned}k^\star&\in\arg\max_{k\in K(x)}\operatorname{rank}(k)\\(u_1,\ldots,u_m)&=D_{k^\star}(x)\\y&=R_{k^\star}(u_1,\ldots,u_m)\end{aligned}`,
  walk: t(
    'In an invented pattern with two gaps around “missed”, the left gap captures “I” and the right gap captures “my train”. A pronoun rule changes “my” to “your”. A template inserts that phrase after “you missed”. Removing the keyword leaves this rule with no match.',
    '在自拟的模式中，“错过了”两边各有一个空位。左边取得“我”，右边取得“我的火车”。代词规则把“我的”改为“你的”，模板再把它放在“你错过”后。若移除关键词，这条规则就匹配不上。',
  ),
  experiment: t(
    'Weizenbaum’s sample dialogue later returns to a remark about a boyfriend. The paper describes fallback behavior when keywords are missing and notes scripts in English, Welsh and German. The discussion explains why a conversational role that invites the speaker to elaborate makes limited knowledge less obvious.',
    '魏岑鲍姆的对话示例稍后又提到先前关于男友的话。论文描述无关键词时的后备行为，也提到英语、威尔士语和德语脚本。讨论解释了为什么一种鼓励谈话者展开叙述的角色能让知识不足不那么显眼。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'How many ways could a wildcard pattern split a sentence?',
      '通配模式有多少种切句方法？',
    ),
    metric: t('Candidate splits before testing words', '检查词语前的候选切分数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('3 words', '3 词'), 3.0],
      [t('5 words', '5 词'), 5.0],
      [t('8 words', '8 词'), 8.0],
      [t('13 words', '13 词'), 13.0],
    ],
    pair: [0, 3],
    at: t(
      'Two possibly empty gaps around one required word, try each possible anchor position',
      '一个必需词前后各有一段可空词串，逐一尝试锚点位置',
    ),
  },
  interpretation: t(
    'A sentence of five words gives five possible places for the required word. If it occurs only once, exactly one split survives. This combinatorial example counts potential bindings and makes no timing claim about the original engine.',
    '五个词的句子给必需词留下五个可能位置。若该词只出现一次，就只有一种切法能通过。这个组合例子数的是潜在绑定，不能用来推断原引擎的运行时间。',
  ),
  caveat: t(
    'A sample conversation cannot establish how often people were persuaded, how useful the exchange was or whether the system understood a word. The speaker’s willingness to supply context is part of the demonstration.',
    '一段对话不能证明有多少人信服、交流有多少帮助，或系统是否理解词义。谈话者愿意自行补足语境，也是演示能成立的原因。',
  ),
  next: {
    title: 'Computing Machinery and Intelligence',
    url: 'https://courses.cs.umbc.edu/471/papers/turing.pdf',
    guide: 'computing-machinery-intelligence',
    where: t('Computing Machinery and Intelligence, Section 1', '《计算机器与智能》第 1 节'),
    lesson: t(
      'Turing’s game asks a judge to make an identification under specified conditions. ELIZA supplies a mechanism that can yield convincing local turns. To compare the two one would need a controlled task and a scoring rule.',
      '图灵的游戏让裁判在规定条件下判断身份。ELIZA 给出能生成局部可信对话的机制。要比较两者，还需要受控任务和评分规则。',
    ),
  },
  checks: [
    [
      t('What happens if a keyword occurs twice?', '关键词出现两次会怎样？'),
      t(
        'Both positions can satisfy the simple gap pattern. A matching order or a more specific pattern is needed to determine which captured phrase to use.',
        '简单空位模式可能在两个位置都成立。要用哪段捕获内容，还需匹配顺序或更具体的模式。',
      ),
    ],
    [
      t(
        'Does recalling an old remark require a model of the event?',
        '复述旧话一定需要理解那件事吗？',
      ),
      t(
        'A stored fragment can be brought back by a later rule. That suffices to explain the recurrence of a phrase without establishing an account of the event.',
        '后续规则可以调出保存的片段。这就能解释一句话为何再次出现，仍不足以说明程序理解了事件。',
      ),
    ],
  ],
  locations: t(
    'ELIZA Program, keyword precedence and the decomposition and reassembly examples, opening dialogue and Discussion in the HTML reprint.',
    '网页重印本的 ELIZA 程序、关键词优先级、分解与重组示例、开篇对话和讨论。',
  ),
  model: trace(
    'system',
    t('How many ways could two anchors fit?', '两个锚词能放在多少对位置上？'),
    t('Sentence length in words', '句子词数'),
    t(
      'Extend the example to two required one-word anchors in fixed order with three possibly empty gaps. Count candidate positions before checking the actual words.',
      '把例子扩展到两个顺序固定的单词锚点，中间和两端共三段可空词串。先不检查词语内容，只数候选位置。',
    ),
    3,
    [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 15.0, 20.0],
    {
      label: t('Positions after the first', '首位之后的位置'),
      tex: String.raw`@x-1`,
      compute: (x) => x - 1,
    },
    {
      label: t('Product before halving', '折半前乘积'),
      tex: String.raw`@x\cdot @a`,
      compute: (x, a) => x * a,
    },
    {
      label: t('Ordered anchor layouts', '顺序固定的布局'),
      tex: String.raw`\frac{@b}{2}`,
      compute: (_x, _a, b) => b / 2,
    },
  ),
} satisfies Review;
