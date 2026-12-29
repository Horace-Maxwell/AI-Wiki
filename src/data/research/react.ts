import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'react',
  edition: 'ICLR, 2023 · arXiv 2210.03629v3',
  question: t('Why look again before choosing a product?', '挑商品时，为什么要再看一眼？'),
  baseline: t(
    'A request asks for a blue notebook with square ruling under a price limit. A title may confirm the color but hide the ruling. A model that commits before opening the details has to guess. ReAct allows an observation to change the next action.',
    '要求找一本蓝色方格本，还要在限价内。标题可能写了颜色，没写内页。没看详情就拍板，只能猜。ReAct 让新观察改变下一步动作。',
  ),
  mechanism: t(
    'Keep a history h of the task, previous actions and returned observations. The language model proposes a step from that context. A planning note updates the text context. An external action also gets a response from the environment. The next choice can depend on facts that were absent at the start. For evaluation, distinguish the fraction of requirements met from the indicator that every requirement was met.',
    '历史 h 记下任务、以往动作和返回的观察。语言模型据此提出下一步。计划文字会更新上下文，外部动作还会获得环境回复。原来不知道的事实就能影响下一次选择。评估时要分清满足了多少要求和是否满足全部要求。',
  ),
  formula: String.raw`\begin{aligned}a_t&\sim\pi_\theta(\cdot\mid h_t)\\h_{t+1}&=(h_t,a_t,o_{t+1})\\S&=\prod_{j=1}^m\mathbf1[\text{match}_j]\end{aligned}`,
  walk: t(
    'Take four equally weighted attributes. A notebook meets three but exceeds the price cap. Its partial score in this example is 3/4 and its success indicator is 0. Changing the price to meet the last constraint raises partial credit by 0.25 and success by 1. The equation describes an external step and a simple all-conditions check.',
    '假设四个属性等权。笔记本满足三项却超出限价。算例中的部分得分是 3/4，成功标记为 0。降价满足最后一项后，部分得分多 0.25，成功标记增加 1。公式描述一次外部动作和简单的全条件检查。',
  ),
  experiment: t(
    'The WebShop evaluation uses 500 test instructions in a simulated shopping environment. Act prompts actions alone. ReAct interleaves planning with actions and observations. Table 4 reports mean score and the percentage of episodes satisfying all requirements. Act scores 62.3 and ReAct 66.6 on the first measure. Compare the second measure in the chart.',
    'WebShop 在模拟购物环境中用 500 条测试指令。Act 只提示动作，ReAct 穿插计划、动作和观察。表 4 分列平均得分和满足全部要求的回合比例。前一项 Act 得 62.3，ReAct 得 66.6。图表比较后一项。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How often was every requirement met?', '有多少次满足了全部要求？'),
    metric: t('WebShop success rate', 'WebShop 成功率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Imitation learning', '模仿学习'), 29.1],
      [t('Act', 'Act'), 30.1],
      [t('ReAct', 'ReAct'), 40.0],
    ],
    pair: [0, 2],
    at: t('Table 4, WebShop SR column', '表 4，WebShop 的 SR 列'),
  },
  interpretation: t(
    'ReAct clears Act by 9.9 percentage points here. On HotpotQA, Table 1 gives ReAct 27.4 exact match against 29.4 with worked prompting alone. Retrieving the wrong page can lead a longer interaction astray.',
    '这里 ReAct 比 Act 高 9.9 个百分点。转到 HotpotQA，表 1 的精确匹配分是 ReAct 27.4，单用带过程提示 29.4。检索错页面会把后续交互带偏。',
  ),
  caveat: t(
    'A hybrid that starts with ReAct and falls back to a vote scores 35.1 on that question set. It uses a different procedure and additional calls. Neither the shopping comparison nor that score establishes safe autonomous spending.',
    '在那批问答上，先用 ReAct、必要时回退到投票的混合方案得 35.1。流程和调用次数都变了。购物对照与问答得分都不能证明可以放心让模型自主花钱。',
  ),
  next: {
    title: 'Toolformer: Language Models Can Teach Themselves to Use Tools',
    url: 'https://arxiv.org/pdf/2302.04761v1',
    guide: 'toolformer',
    where: t('Toolformer, Section 2 on filtering', 'Toolformer 第 2 节的筛选'),
    lesson: t(
      'Toolformer builds training examples by asking whether the returned value reduces later prediction loss. ReAct can demonstrate the use of an observation directly in the prompt.',
      'Toolformer 看返回值能否降低后文预测损失，再构造训练样本。ReAct 可以直接在提示中示范如何使用观察。',
    ),
  },
  checks: [
    [
      t(
        'Can a higher average attribute score coexist with fewer successes?',
        '平均属性分更高，成功次数却更少，可能吗？',
      ),
      t(
        'Yes. Two products meeting 3 of 4 constraints each get more partial credit than one perfect product and one meeting none. Only the latter pair includes a success.',
        '能。两件商品各满足 4 项中的 3 项，部分均分高于一件全中、一件全错。只有后一对含成功案例。',
      ),
    ],
    [
      t('Does a planning note prove the price?', '计划里写了价格就算核实了吗？'),
      t(
        'No. It records a claim. Check the observation from the product page and its unit before treating the constraint as met.',
        '不算。那只是陈述。要对照商品页返回的观察和计价单位，再决定约束是否满足。',
      ),
    ],
  ],
  locations: t(
    'Sections 3.2–3.3 and Table 1. WebShop setup on p. 7 and Table 4 on p. 8.',
    '第 3.2–3.3 节、表 1，第 7 页 WebShop 设置与第 8 页表 4。',
  ),
  model: trace(
    'experiment',
    t('Is partial credit enough to finish?', '拿到部分分就算办成了吗？'),
    t('Attributes matched', '满足项数'),
    t(
      'Teaching example with four equally weighted, mandatory attributes. Change how many the item meets. The last row is the gap between the two scoring rules.',
      '教学算例。四个属性等权且全部必需。改变满足的项数，末行比较两种评分。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0],
    { label: t('Partial credit', '部分得分'), tex: String.raw`@x/4`, compute: (x) => x / 4 },
    {
      label: t('All conditions met', '全部满足'),
      tex: String.raw`\lfloor @a\rfloor`,
      compute: (_x, a) => Math.floor(a),
    },
    { label: t('Gap', '两种得分差'), tex: String.raw`@a-@b`, compute: (_x, a, b) => a - b },
  ),
} satisfies Review;
