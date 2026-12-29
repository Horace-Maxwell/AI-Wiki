import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'framework-representing-knowledge',
  edition: 'MIT AI Memo 306, 1974',
  question: t(
    'How do you picture the far side of a room before turning around?',
    '还没转身，你怎么就能想象房间的另一侧？',
  ),
  baseline: t(
    'Walk into a classroom and you might expect a board even if you are facing the door. Turn around and see a projection screen instead. Minsky asks how a system could make an ordinary guess, connect different views of the same place and revise one detail without rebuilding the whole scene.',
    '走进教室，即便正面对门，你也可能预期背后有块黑板。转身却看见了投影幕。明斯基追问，系统如何作出普通猜测，把同一地点的不同视角连起来，又能只改一处细节，无需重建整幅场景。',
  ),
  mechanism: t(
    'A frame represents a familiar situation. Its upper structure captures stable relations and its terminals, or slots, accept specific objects subject to constraints. A default can fill a gap provisionally. Related frames can share terminals across views. Here is a minimal reading rule for one slot with a checked observation o, a compatible default d and an unknown marker ⊥.',
    '框架表示熟悉情境。上层结构记录稳定关系，末端也叫槽位，按约束容纳具体对象。默认值可以暂时补空。相关框架能在不同视角间共享槽位。下面给一个槽位的最简读取规则，用 o 表示核实过的观测，d 表示相容的默认值，⊥ 表示未知。',
  ),
  formula: String.raw`\begin{aligned}V(o,d)&=\begin{cases}o&o\ne\bot\\d&o=\bot,\ d\ne\bot\\\bot&\text{otherwise}\end{cases}\\N&=N_{\rm observed}+N_{\rm default}+N_{\rm unknown}\end{aligned}`,
  walk: t(
    'Start with six slots. Two already have observations, three carry guesses and one is empty. Inspect the wall and correct the guessed blackboard to a screen. The counts become three observed, two provisional and one unknown. Another viewpoint can reuse the newly observed screen if both views refer to the same slot.',
    '先设六个槽位。两个已有观测，三个靠猜，一个空着。查看墙面，把猜测的黑板改成幕布。此时三个已观察，两个暂定，一个未知。若另一视角也指向同一槽位，就能复用幕布这项新观测。',
  ),
  experiment: t(
    'The memo illustrates frames with familiar rooms and social occasions. In Section 6 Minsky contrasts revisable assumptions with monotonic deduction. Adding premises to ordinary classical entailment preserves earlier consequences. Withdrawing a default requires tracking why a conclusion was accepted and which evidence overrode it.',
    '备忘录用熟悉的房间和社交场景说明框架。第 6 节把可修订假设与单调演绎作比较。给普通经典蕴含增加前提，原有推论仍然成立。撤销默认值则需要记录当初接受结论的理由和覆盖它的证据。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'Did a fuller picture mean more verified observations?',
      '画面填得更满，就一定核实得更多吗？',
    ),
    metric: t('Slots by status before checking the wall', '检查墙面之前各类槽位数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Observed', '已观察'), 2.0],
      [t('Provisional', '暂定'), 3.0],
      [t('Unknown', '未知'), 1.0],
    ],
    pair: [0, 2],
    at: t(
      'Six fictional classroom slots classified by evidence status',
      '六个虚构教室槽位，按证据状态分类',
    ),
  },
  interpretation: t(
    'Five slots have a value but only two have direct evidence. Filling an empty slot with another plausible default would reduce the unknown count without improving observation coverage.',
    '五个槽位有值，却只有两个有直接证据。再用一个看似合理的默认值填空，会减少未知数，却不会提高观测覆盖率。',
  ),
  caveat: t(
    'The memo offers a representation proposal and admits many mechanisms remain open. The simple rule here assumes a trusted observation and a single compatible default. Conflicting observations, several plausible frames and costly checks require further decisions.',
    '备忘录提出一种表示方案，也承认许多机制尚未解决。这里的简单规则假设观测可信且只有一个相容默认值。若观测冲突、多个框架都说得通或检查昂贵，还要另作判断。',
  ),
  next: {
    title: 'Programs with Common Sense',
    url: 'https://www-formal.stanford.edu/jmc/mcc59.pdf',
    guide: 'programs-common-sense',
    where: t(
      'Programs with Common Sense, Section 2 on immediate deduction',
      '《具有常识的程序》第 2 节直接演绎',
    ),
    lesson: t(
      'A deduction chain can accumulate consequences from stated premises. A frame also records provisional expectations. Ask which conclusions should be reconsidered if the board turns out to be a screen.',
      '演绎链能从明确前提不断积累后果。框架还记录暂时预期。若黑板其实是幕布，应该重查哪些结论？',
    ),
  },
  checks: [
    [
      t(
        'If two views share a terminal, must they have identical pictures?',
        '两个视角共享一个槽位，图像就一定相同吗？',
      ),
      t(
        'No. The object can stay the same while its projected shape or visibility changes. The shared reference preserves its identity across views.',
        '不必。对象可以相同，投影形状和可见性却不同。共享引用维持跨视角的对象同一性。',
      ),
    ],
    [
      t('Why keep evidence status with a filled slot?', '为什么填好的槽位也要保留证据状态？'),
      t(
        'A guessed value and an observed value can look identical on a screen. Later corrections need to distinguish a defeasible assumption from evidence.',
        '猜出的值和实际看到的值显示出来可能完全一样。以后修正时要能分清可撤销的假设和证据。',
      ),
    ],
  ],
  locations: t(
    'Opening on frames, terminals, default assignments and shared viewpoints, Section 6 on monotonicity.',
    '开篇关于框架、槽位、默认赋值与共享视角的讨论，以及第 6 节单调性。',
  ),
  model: trace(
    'argument',
    t('How many details have actually been checked?', '到底有几处细节经过核实？'),
    t('Additional inspections', '新增检查次数'),
    t(
      'Of six slots, two start verified, three guessed and one empty. Inspect guessed slots first, then the empty slot. Each inspection supplies reliable evidence. Watch verified coverage even when a guess was already correct.',
      '六个槽位中，开始两个核实、三个猜测、一个空白。先依次检查猜测项，再查空白项。每次获得可靠证据。即使猜得对，也要观察核实覆盖率如何改变。',
    ),
    1,
    [0.0, 1.0, 2.0, 3.0, 4.0],
    {
      label: t('Guesses left', '剩余猜测'),
      tex: String.raw`\max(0,3-@x)`,
      compute: (x) => Math.max(0, 3 - x),
    },
    {
      label: t('Empty slots left', '剩余空白'),
      tex: String.raw`\max(0,1-\lfloor @x/4\rfloor)`,
      compute: (x, _a) => Math.max(0, 1 - Math.floor(x / 4)),
    },
    {
      label: t('Verified share (%)', '核实占比（%）'),
      tex: String.raw`\frac{100(6-@a-@b)}6`,
      compute: (_x, a, b) => (100 * (6 - a - b)) / 6,
    },
  ),
} satisfies Review;
