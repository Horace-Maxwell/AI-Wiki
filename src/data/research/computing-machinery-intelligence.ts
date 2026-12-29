import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'computing-machinery-intelligence',
  edition: 'Mind, 1950',
  fullText: 'https://courses.cs.umbc.edu/471/papers/turing.pdf',
  question: t(
    'If a judge guesses correctly seven times out of ten, what have we learned about the machine?',
    '裁判十次猜对七次，我们对机器究竟知道了什么？',
  ),
  baseline: t(
    'Turing begins with a guessing game involving two people and an interrogator who cannot see them. He asks what happens when a machine takes the part of one participant. Written replies remove clues from appearance and voice. Now the choice of questions, participants and time limit matters a great deal.',
    '图灵先描述一个猜测游戏。两个人作答，一位看不见他们的提问者负责判断。然后他问，机器代替其中一人会怎样。书面回答去掉了外貌和声音线索。于是问题、参与者和时间限制如何选择就很重要。',
  ),
  mechanism: t(
    'To study a simplified identification experiment, count one correct or incorrect judgment per trial. If n trials are independent with a common probability p of correct identification, the sample proportion estimates p. Its sampling standard deviation shrinks as the square root of the trial count grows. This statistical model is an illustration added to the paper’s proposal.',
    '为了研究简化的识别实验，每次记录一次判断的对错。若 n 次独立试验的正确识别概率都是 p，样本比例就估计 p。抽样标准差随试验次数的平方根增大而缩小。这是为解释论文提案另加的统计模型。',
  ),
  formula: String.raw`\begin{aligned}X_i&=\mathbf1\{\text{correct identification}\}\\\hat p&=n^{-1}\sum_{i=1}^n X_i\\\mathrm{SD}(\hat p)&=\sqrt{p(1-p)/n}\end{aligned}`,
  walk: t(
    'Assume p = 0.7 for illustration. In 10 trials the expected number correct is 7 and the standard deviation of the proportion is about 14.49 percentage points. With 1,000 independent trials the expectation is 700 correct and the standard deviation is about 1.45 points. The underlying probability has stayed fixed.',
    '示意设 p = 0.7。试验 10 次，期望答对 7 次，比例的标准差约 14.49 个百分点。若做 1,000 次独立试验，期望答对 700 次，标准差约 1.45 个百分点。背后的概率没有改变。',
  ),
  experiment: t(
    'In Section 6 Turing predicted that in about fifty years an average interrogator would have at most a 70% chance of correct identification after five minutes. This was a forecast. Section 7 proposes experimenting with a child program and its education, making learning part of the research agenda. No measured pass rate appears.',
    '第 6 节中，图灵预想约五十年后，普通提问者在五分钟问答后正确识别的机会至多为 70%。这是预测。第 7 节建议试验儿童程序及其教育方式，把学习纳入研究议程。文中没有实测通过率。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'How variable is the observed proportion in repeated trials?',
      '反复试验时观测比例会波动多少？',
    ),
    metric: t('Standard deviation in percentage points', '标准差（百分点）'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('10', '10'), 14.49],
      [t('40', '40'), 7.25],
      [t('100', '100'), 4.58],
      [t('400', '400'), 2.29],
      [t('1,000', '1,000'), 1.45],
    ],
    pair: [0, 4],
    at: t(
      'Trial counts under independent judgments with p = 0.7, no historical measurements',
      '各项为独立判断次数，假设 p = 0.7，均非历史实测',
    ),
  },
  interpretation: t(
    'Four times as many independent judgments halve the standard deviation. That reduces sampling noise while leaving the definition of the task untouched. A precise answer about one protocol can still have limited reach.',
    '独立判断次数变为四倍，标准差减半。这能减少抽样噪声，任务定义仍不变。对某种协议给出的精确答案，适用范围仍可能很有限。',
  ),
  caveat: t(
    'Judges can learn from repeated conversations or exchange strategies. Shared prompts can correlate trials. Even a careful identification study leaves open questions about understanding, other abilities and how the behavior was produced.',
    '裁判可能从多次交流里学习或彼此分享策略。共用问题也会让试验相关。即使识别实验设计周密，理解、其他能力和行为如何产生仍是开放问题。',
  ),
  next: {
    title: 'Minds, Brains, and Programs',
    url: 'https://home.csulb.edu/~cwallis/382/readings/482/searle.minds.brains.programs.bbs.1980.pdf',
    guide: 'minds-brains-programs',
    where: t(
      'Minds, Brains, and Programs, the room argument and systems reply',
      '《心灵、大脑与程序》的房间论证与系统反驳',
    ),
    lesson: t(
      'Turing makes a question about observable interaction testable. Searle asks what such behavior could establish about understanding and whether we should attribute it to one person or a larger system.',
      '图灵把可观察互动变成可以检验的问题。塞尔追问这样的行为能证明多少理解，以及理解应该归属于一个人还是更大的系统。',
    ),
  },
  checks: [
    [
      t('Is 70% a universal passing line for intelligence?', '70% 是智能的通用合格线吗？'),
      t(
        'It is a bound in Turing’s time-limited prediction about the judge. A new experiment must define its own assignment, outcome and uncertainty.',
        '它是图灵对限时条件下裁判表现的预测上限。新的实验必须说明自己的分派方式、结果和不确定性。',
      ),
    ],
    [
      t(
        'Would extending the conversation leave the result unchanged?',
        '延长对话后还能沿用原来的结果吗？',
      ),
      t(
        'Extra time changes what a judge can probe and what a machine must sustain. The five-minute forecast cannot settle the longer condition.',
        '额外时间会改变裁判能追问什么，以及机器需要维持怎样的表现。五分钟预测无法决定更长条件下的结果。',
      ),
    ],
  ],
  locations: t(
    'Section 1 on the imitation game, Section 6 including p. 8 on the forecast and Section 7 including p. 19 on education.',
    '第 1 节模仿游戏、第 6 节及第 8 页预测、第 7 节及第 19 页教育设想。',
  ),
  model: trace(
    'argument',
    t('How stable would repeated judgments be?', '重复判断会有多稳定？'),
    t('Independent trials', '独立试验数'),
    t(
      'Assume independent trials with a fixed 70% chance of a correct judgment. Increase the trial count. The result measures sampling variation in points, not machine intelligence.',
      '假设各次独立，判断正确概率固定 70%。增加试验次数。结果用百分点度量抽样波动，不能用来给机器智能打分。',
    ),
    1,
    [5.0, 10.0, 20.0, 40.0, 80.0, 100.0, 200.0, 400.0, 800.0, 1000.0],
    {
      label: t('Single variance', '单次方差'),
      tex: String.raw`0.7\cdot0.3`,
      compute: (_x) => 0.7 * 0.3,
    },
    {
      label: t('Proportion variance', '比例方差'),
      tex: String.raw`\frac{@a}{@x}`,
      compute: (x, a) => a / x,
    },
    {
      label: t('Standard deviation (points)', '标准差（百分点）'),
      tex: String.raw`100\sqrt{@b}`,
      compute: (_x, _a, b) => 100 * Math.sqrt(b),
    },
  ),
} satisfies Review;
