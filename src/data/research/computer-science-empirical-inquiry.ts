import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'computer-science-empirical-inquiry',
  edition: 'Communications of the ACM, 1976',
  question: t(
    'How can a chess master look at fewer moves and still choose a better one?',
    '国际象棋大师为什么看得更少，反而可能选得更好？',
  ),
  baseline: t(
    'Suppose a board position suggests two promising plans to an experienced player and ten to a novice. The expert can spend more effort testing each plan. Newell and Simon use examples like this to connect stored patterns, search and the question of what sort of physical system can act intelligently.',
    '面对同一盘棋，熟手也许立刻想到两种有希望的计划，新手却要在十种之间犹豫。熟手可以给每个计划投入更多检验时间。纽厄尔和西蒙借这类例子把已有模式、搜索以及何种物理系统能表现出智能联系起来。',
  ),
  mechanism: t(
    'Their physical symbol system hypothesis claims that manipulating physical symbol structures supplies the necessary and sufficient means for general intelligent action. Their heuristic search hypothesis concerns how a system can find a solution within limited resources. A heuristic uses information about the problem to prioritize some alternatives. A regular tree makes the resource issue visible.',
    '物理符号系统假说认为，操作物理符号结构提供了通用智能行动所需的必要和充分手段。启发式搜索假说关心系统怎样在资源有限时找到解。启发方法利用问题信息给某些候选更高优先级。规则树能把资源问题显示出来。',
  ),
  formula: String.raw`\begin{aligned}N(b,d)&=\sum_{k=0}^d b^k=\frac{b^{d+1}-1}{b-1},\quad b>1\\L(b,d)&=b^d\\\frac{L(10,d)}{L(2,d)}&=5^d\end{aligned}`,
  walk: t(
    'Four choices in succession with ten alternatives each produce 10,000 leaves. Keeping two per step leaves 16. The fraction left to inspect is 16/10,000 = 1/625. If the right first move was among the eight discarded, the smaller search has no way to recover it without revisiting that decision.',
    '连续四步，每步十个选择，得到 10,000 个叶子。每步只留两个，就剩 16 个，需要检查的叶子占原来的 16/10,000 = 1/625。若第一步就丢掉了正确着法，除非回头重选，小树里再也找不到它。',
  ),
  experiment: t(
    'The authors draw on programs and studies of human problem solving. Their discussion of chess suggests that master play may involve recognizing on the order of 50,000 patterns. It is a scale estimate for a proposed explanation. They also discuss how few programs then matched experts and how difficult perception and action remained.',
    '作者借用程序和人类解题研究的证据。关于国际象棋的讨论提出，大师可能会识别约 50,000 个模式。这是针对一种解释的数量级估计。文中也讨论当时达到专家水平的程序有多少，以及感知与行动仍面临的困难。',
  ),
  comparison: {
    kind: 'example',
    title: t('What is the price of keeping extra candidates?', '每步多留几个候选要付出多少？'),
    metric: t('Nodes including the root at depth four', '搜索到四层时含根节点的总数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('b = 2', 'b = 2'), 31.0],
      [t('b = 3', 'b = 3'), 121.0],
      [t('b = 4', 'b = 4'), 341.0],
      [t('b = 5', 'b = 5'), 781.0],
      [t('b = 10', 'b = 10'), 11111.0],
    ],
    pair: [0, 4],
    at: t(
      'Full regular tree to depth four, one root, no merged positions',
      '完整规则树，深度四，根节点一个，不合并相同局面',
    ),
  },
  interpretation: t(
    'Counting all nodes gives 11,111 versus 31 in the two endpoint trees. The earlier ratio of 625 counts leaves alone. The work per node can differ as well, especially if recognizing promising moves is expensive.',
    '两端的树若数全部节点，分别为 11,111 和 31。先前的 625 倍只数叶子。各节点成本也可能不同，尤其是识别好着本身就昂贵时。',
  ),
  caveat: t(
    'These hypotheses invite empirical tests. A small search tree demonstrates a possible efficiency gain, while leaving the necessity of symbolic organization unsettled. To evaluate a heuristic, measure missed solutions as well as time and memory.',
    '这些假说需要经验检验。小搜索树展示一种可能的效率收益，仍无法确定符号组织是否必要。评测启发法时，除时间和内存还要数漏掉的解。',
  ),
  next: {
    title: 'Programming a Computer for Playing Chess',
    url: 'https://archive.computerhistory.org/projects/chess/related_materials/text/2-0%20and%202-1.Programming_a_computer_for_playing_chess.shannon/2-0%20and%202-1.Programming_a_computer_for_playing_chess.shannon.062303002.pdf',
    guide: 'programming-computer-playing-chess',
    where: t(
      'Programming a Computer for Playing Chess, Section 6',
      '《为计算机编写国际象棋程序》第 6 节',
    ),
    lesson: t(
      'Shannon’s selective search elaborates forcing lines and leaves quiet choices aside. Ask how the cost of recognizing promising patterns changes the savings from exploring fewer branches.',
      '香农的选择性搜索会深查强制线路，略过一些安静选择。可以追问，识别有希望的模式需要花多少，是否会抵消少走分支省下的时间。',
    ),
  },
  checks: [
    [
      t(
        'Does every symbol system automatically behave intelligently?',
        '任何符号系统都会自动表现出智能吗？',
      ),
      t(
        'The claim concerns the means available to a suitably organized system. A device that merely stores symbols need not solve a problem.',
        '该主张说的是适当组织的系统具备哪些手段。只存放符号的装置未必会解题。',
      ),
    ],
    [
      t('When is discarding a move safe for optimality?', '什么时候舍弃一个走法仍能保住最优性？'),
      t(
        'A sound bound showing the move cannot improve the current best result can justify pruning. A low heuristic ranking alone offers no such proof.',
        '若可靠的界说明这步不可能改进当前最好结果，就有理由剪枝。仅凭启发排名靠后得不到这个证明。',
      ),
    ],
  ],
  locations: t(
    'Part I on p. 4, Part II on p. 8 and the experience and semantic recognition discussions on pp. 12–13.',
    '第 4 页第一部分、第 8 页第二部分、第 12–13 页经验总结和语义识别讨论。',
  ),
  model: trace(
    'argument',
    t('How much work can recognition save?', '模式识别能省多少工作？'),
    t('Choices retained', '每步保留数'),
    t(
      'Begin with ten legal choices per step for four steps. Select the same number at each step. Compare leaf counts only and ignore the cost of deciding which moves to keep.',
      '开始每步有十个合法选择，连续四步。每一步都保留同样多的选择。只比较叶子数，忽略决定保留哪些走法的成本。',
    ),
    1,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('After two steps', '两步后候选数'), tex: String.raw`@x^2`, compute: (x) => x ** 2 },
    {
      label: t('After four steps', '四步后候选数'),
      tex: String.raw`@a^2`,
      compute: (_x, a) => a ** 2,
    },
    {
      label: t('Leaf work ratio', '原叶子数与现值之比'),
      tex: String.raw`\frac{10^4}{@b}`,
      compute: (_x, _a, b) => 10000 / b,
    },
  ),
} satisfies Review;
