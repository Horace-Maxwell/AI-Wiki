import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'minds-brains-programs',
  edition: 'Behavioral and Brain Sciences, 1980',
  question: t(
    'If every answer looks right, who understands the conversation?',
    '如果每句回答都合适，究竟是谁理解了对话？',
  ),
  baseline: t(
    'Imagine following a rulebook for an unfamiliar language. You can match shapes, copy marks and return a line that a fluent reader accepts. Searle asks whether executing a formal program is by itself enough for understanding. The question becomes sharper when we distinguish the person following rules from the larger system containing the person.',
    '想象自己按一本规则书处理陌生语言。你能匹配形状、抄写符号、交回一句让熟练读者认可的话。塞尔问，执行形式程序本身是否足以产生理解。区分按规则做事的人和包含这个人的整个系统后，问题就更尖锐了。',
  ),
  mechanism: t(
    'Let E mean executing the relevant program and U mean understanding the language. Searle challenges the implication from E to U by describing a case he takes to have E without U. The systems reply disputes the unit of attribution. A predicate can be false of a component while true of the whole. The last line below gives a separate illustration of how little a finite test specifies.',
    '用 E 表示执行相关程序，U 表示理解该语言。塞尔设想一个他认为有 E 而没有 U 的情形，用来质疑从 E 推出 U。系统反驳质疑的是归属单位。某个谓词可以对部件为假，对整体为真。末行另用有限测试说明观测约束有多弱。',
  ),
  formula: String.raw`\begin{aligned}E(x)&\stackrel{?}{\Longrightarrow}U(x)\\\neg U(\text{operator})&\not\Rightarrow\neg U(\text{system})\\N_{\rm compatible}&=2^{m-k}\quad(0\le k\le m)\end{aligned}`,
  walk: t(
    'In a deliberately tiny test, eight distinct questions each permit one of two replies. A fixed answer on three questions leaves five binary choices. There are 32 deterministic response tables consistent with the transcript. This counts behaviors on unasked questions. It gives no count of minds.',
    '刻意做一个小测试，八个不同问题各有两种答复。固定其中三题的答案，还余五个二元选择。共有 32 张确定性应答表与记录相容。数的是未提问题上可能的行为，无法据此数出多少个心灵。',
  ),
  experiment: t(
    'In the Chinese Room, the operator uses instructions in a familiar language to manipulate unfamiliar marks. The systems reply attributes understanding to the whole arrangement. Searle then imagines memorizing the rules and records, arguing that understanding is still absent. His critics can dispute whether introspection settles what the internalized system does.',
    '在中文房间里，操作者用熟悉语言写成的指令处理陌生符号。系统反驳把理解归给整体装置。塞尔接着设想把规则和记录都背下来，主张理解仍然缺席。批评者可以质疑，内省是否足以判断内化后的系统在做什么。',
  ),
  comparison: {
    kind: 'example',
    title: t('How many answer tables fit what we have observed?', '已有观察允许多少张应答表？'),
    metric: t('Compatible deterministic tables', '相容的确定性应答表数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('0 checked', '已查 0 题'), 256.0],
      [t('2 checked', '已查 2 题'), 64.0],
      [t('3 checked', '已查 3 题'), 32.0],
      [t('6 checked', '已查 6 题'), 4.0],
      [t('8 checked', '已查 8 题'), 1.0],
    ],
    pair: [0, 4],
    at: t(
      'Eight distinct questions, two possible answers each, one fixed reply per checked question',
      '八个不同问题，每题两种答复，查过的题各固定一种答复',
    ),
  },
  interpretation: t(
    'Even if all eight answers are fixed, several mechanisms could implement the same table. The counting example separates observing behavior from identifying a mechanism. It cannot decide whether any implementation understands.',
    '即使八个答案全部固定，多种机制也能实现同一张表。计数例子分开了观察行为和确定实现机制，无法判定哪种实现有理解。',
  ),
  caveat: t(
    'Searle allows that a machine could think and argues that the relevant causal powers matter. His argument does not specify a complete test for those powers. The inference from symbol manipulation to an absence of understanding remains contested. No human trial or measured AI score is reported.',
    '塞尔允许机器能够思考，并强调相关因果能力的重要性。他的论证没有为这些能力给出完整测试。从符号操作推断缺乏理解的步骤仍有争议。文中没有受试实验或实测智能分数。',
  ),
  next: {
    title: 'Computing Machinery and Intelligence',
    url: 'https://courses.cs.umbc.edu/471/papers/turing.pdf',
    guide: 'computing-machinery-intelligence',
    where: t(
      'Computing Machinery and Intelligence, Sections 1 and 6',
      '《计算机器与智能》第 1 节与第 6 节',
    ),
    lesson: t(
      'Turing proposes an observable comparison and anticipates objections. Searle asks which conclusion could follow even if external behavior matched perfectly. The protocol and its philosophical interpretation need separate arguments.',
      '图灵提出可观察的比较并预想反对意见。塞尔问，即使外在表现完全一致，能推出什么结论。实验协议和它的哲学解释各自都需要论证。',
    ),
  },
  checks: [
    [
      t(
        'Does the thought experiment depend on anything special about Chinese?',
        '思想实验依赖中文有什么特殊性质吗？',
      ),
      t(
        'The contrast depends on a language unfamiliar to the operator and accessible instructions. A reader who knows Chinese can imagine a different unfamiliar language.',
        '对照需要操作者不懂的一种语言和他能看懂的指令。懂中文的读者可以换想另一种陌生语言。',
      ),
    ],
    [
      t(
        'Would one more checked question halve the possible tables every time?',
        '每多检查一题，相容表的数量都减半吗？',
      ),
      t(
        'Only a new independent question does so in this binary deterministic example. Repeating an already fixed answer adds no constraint.',
        '在这个二元确定性例子中，只有新且独立的问题才会减半。重复一个已确定的答案不增加约束。',
      ),
    ],
  ],
  locations: t(
    'Room argument on p. 2, systems reply and internalization on p. 3, causal discussion and conclusions on pp. 6–7.',
    '第 2 页房间论证、第 3 页系统反驳与内化回应、第 6–7 页因果讨论和结论。',
  ),
  model: trace(
    'argument',
    t('How much behavior remains unspecified?', '还有多少行为没被确定？'),
    t('Distinct questions checked', '检查过的不同问题数'),
    t(
      'Imagine an eight-question response table with binary replies and no context dependence. Fix one correct reply for each checked question. No claim about understanding is encoded in this calculation.',
      '假设应答表含八个问题，答案二选一且不依赖上下文。每查一题就固定一个正确回答。这个计算没有给理解下定义。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    { label: t('Unfixed replies', '未固定答复'), tex: String.raw`8-@x`, compute: (x) => 8 - x },
    {
      label: t('Compatible tables', '相容应答表'),
      tex: String.raw`2^{@a}`,
      compute: (_x, a) => 2 ** a,
    },
    {
      label: t('Other tables still possible', '仍可能的其他应答表'),
      tex: String.raw`@b-1`,
      compute: (_x, _a, b) => b - 1,
    },
  ),
} satisfies Review;
