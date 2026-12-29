import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'deep-blue',
  edition: 'Technical report, 2001',
  question: t(
    'How can one chess computer have four different search speeds?',
    '同一台下棋的计算机怎么会有四种搜索速度？',
  ),
  baseline: t(
    'Ask how fast a chess program is and the answer depends on the position and the clock. A tactical line with long forcing sequences can occupy a worker differently from a quiet position with many alternatives. The Deep Blue report gives characteristic rates, a match average with a duration condition and a maximum.',
    '国际象棋程序跑多快，要看局面和计时方式。带长串强制着法的战术线路与有许多选择的平静局面，占用工作节点的方式可能不同。深蓝报告给出了典型速度、带时长条件的比赛平均值和最大值。',
  ),
  mechanism: t(
    'A master processor searches the upper tree, workers extend selected positions and special chess chips handle lower search. The system combines selective extensions, evaluation and parallel work. To combine rates r measured over durations t, add positions first and divide by total time. Averaging the rates directly gives equal weight to short and long intervals.',
    '主处理器搜索上层树，工作节点继续搜索分配到的局面，专用国际象棋芯片处理更深层的搜索。系统结合选择性延伸、局面评估和并行工作。合并各时间段 t 测得的速度 r 时，先加总局面数，再除以总时长。直接平均速度会给长短不同的时间段同样权重。',
  ),
  formula: String.raw`\begin{aligned}N&=\sum_j r_j t_j,\qquad\bar r=\frac{N}{\sum_jt_j}\\\bar r&=p r_{\rm tactical}+(1-p)r_{\rm quiet}\\p&=t_{\rm tactical}/(t_{\rm tactical}+t_{\rm quiet})\end{aligned}`,
  walk: t(
    'For 30 seconds at 100 million positions per second and 90 seconds at 200 million, count 3 billion and 18 billion positions. The combined 21 billion over 120 seconds gives 175 million per second. The unweighted mean of 150 would fit equal durations.',
    '先用每秒 1 亿局面跑 30 秒，再用每秒 2 亿跑 90 秒，分别得到 30 亿和 180 亿个局面。总计 210 亿除以 120 秒，得到每秒 1.75 亿。直接平均的每秒 1.5 亿适用于等时长。',
  ),
  experiment: t(
    'The 1997 system won the match against Garry Kasparov 3.5 to 2.5. Its evaluation function used over 8,000 features compared with about 6,400 before. Searches lasting longer than a minute averaged 126 million positions per second during the match. The report gives a maximum sustained rate of 330 million.',
    '1997 年系统以 3.5 比 2.5 战胜加里·卡斯帕罗夫。评估函数从先前约 6,400 项特征增至 8,000 多项。比赛里持续超过一分钟的搜索平均每秒处理 1.26 亿个局面。报告给出的持续速度最大值为每秒 3.3 亿。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much did the kind of position matter?', '局面类型会影响多少速度？'),
    metric: t('Typical million positions per second', '典型速度（百万局面/秒）'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Tactical', '战术局面'), 100.0],
      [t('Quiet', '平静局面'), 200.0],
    ],
    pair: [0, 1],
    at: t(
      'Section 2, approximate rates by position, separate from the match average and peak',
      '第 2 节，按局面给出的近似速度，区别于比赛平均和峰值',
    ),
  },
  interpretation: t(
    'The representative quiet rate is roughly twice the tactical rate. A throughput advantage can disappear if it is spent on branches that do not change a decision. The historical average cannot identify the exact mix of positions from two approximate rates.',
    '代表性的平静局面速度约为战术局面的两倍。若多出的吞吐量花在不改变决策的分支上，优势就可能消失。不能凭两个近似速度从历史均值反推出确切的局面构成。',
  ),
  caveat: t(
    'Many features, tuned parameters, opening preparation and search choices changed together. A six-game result cannot isolate any one contribution or determine general playing strength with high precision. The authors discuss search and tuning improvements in their conclusion.',
    '大量特征、调过的参数、开局准备和搜索选择一起变化。六局比赛无法分离任何单项贡献，也难以精确确定一般棋力。作者在结论里还讨论了搜索和调参的改进空间。',
  ),
  next: {
    title: 'Programming a Computer for Playing Chess',
    url: 'https://archive.computerhistory.org/projects/chess/related_materials/text/2-0%20and%202-1.Programming_a_computer_for_playing_chess.shannon/2-0%20and%202-1.Programming_a_computer_for_playing_chess.shannon.062303002.pdf',
    guide: 'programming-computer-playing-chess',
    where: t(
      'Programming a Computer for Playing Chess, Sections 2 and 6',
      '《为计算机编写国际象棋程序》第 2 和第 6 节',
    ),
    lesson: t(
      'Shannon multiplies an assumed leaf cost by a tree-size estimate. Deep Blue reports actual position throughput under selective search. Compare the units and the work represented by one counted node before forming a speed ratio.',
      '香农把假设的叶子成本乘以树规模估计。深蓝报告选择性搜索中的实际局面吞吐量。算速度比之前，要先比较单位和被计一次的节点各做了多少工作。',
    ),
  },
  checks: [
    [
      t(
        'Can we multiply 330 million by the whole match time?',
        '能用每秒 3.3 亿乘整场比赛时长吗？',
      ),
      t(
        'That is a maximum sustained rate for a particular interval. Search speeds varied, and the report specifies which durations enter the 126 million average.',
        '那是特定区间的持续速度最大值。搜索速度会变，而且报告规定了每秒 1.26 亿这个均值计入哪些时长。',
      ),
    ],
    [
      t(
        'Would twice the throughput necessarily add one full ply?',
        '吞吐量翻倍一定能多看一个完整半回合吗？',
      ),
      t(
        'No. The expansion factor varies across the selective tree. Some lines can deepen while other lines absorb much more work.',
        '不能保证。选择性搜索树各处的扩展因子不同。一些线路能搜得更深，另一些线路可能消耗更多工作量。',
      ),
    ],
  ],
  locations: t(
    'Section 1.4 and Section 2 on pp. 3–5, chip search on p. 8 and Section 9 on p. 25.',
    '第 3–5 页第 1.4 节与第 2 节、第 8 页芯片搜索、第 25 页第 9 节。',
  ),
  model: trace(
    'system',
    t('What belongs in a time-weighted average?', '按时间加权时要放进哪些量？'),
    t('Tactical seconds', '战术用时（秒）'),
    t(
      'Split 120 seconds between two illustrative rates of 100 and 200 million positions per second. Change the time spent on tactics. All counts below are in millions.',
      '在每秒 1 亿和 2 亿局面两种示意速度之间分配 120 秒。改变战术局面的用时。以下计数都以百万为单位。',
    ),
    3,
    [0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0],
    {
      label: t('Tactical positions (M)', '战术局面（百万）'),
      tex: String.raw`100\cdot @x`,
      compute: (x) => 100 * x,
    },
    {
      label: t('Quiet positions (M)', '平静局面（百万）'),
      tex: String.raw`200(120-@x)`,
      compute: (x, _a) => 200 * (120 - x),
    },
    {
      label: t('Mean rate (M/s)', '均速（百万/秒）'),
      tex: String.raw`\frac{@a+@b}{120}`,
      compute: (_x, a, b) => (a + b) / 120,
    },
  ),
} satisfies Review;
