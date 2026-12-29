import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'general-reinforcement-learning-algorithm-that',
  edition: 'Science 2018',
  question: t(
    'How can a player win 155 games out of 1,000 and still win the match?',
    '一千局只赢 155 局，为什么还能赢下比赛？',
  ),
  baseline: t(
    'Chess has a third possible outcome, a draw. A model predicting only wins cannot distinguish a draw from a loss. AlphaZero keeps the self-play and search loop of AlphaGo Zero but predicts an expected game outcome that includes draws. This changes how both training and match results should be read.',
    '国际象棋还有第三种结果，和局。只预测是否获胜就无法分清和棋与输棋。AlphaZero 沿用 AlphaGo Zero 的自我对弈和搜索循环，改为预测包含和局的期望结果。训练与比赛数字都要相应解读。',
  ),
  mechanism: t(
    'Given a position s, one network predicts move probabilities p and a value v. Search uses exact legal moves and state transitions. Its root visits define a target policy π. For the player to move, the terminal label z is +1 for a win, 0 for a draw and −1 for a loss. Value regression and policy cross-entropy share the network.',
    '给定局面 s，一个网络预测落子概率 p 和价值 v。搜索使用准确的合法走子和状态转移，根节点访问定义目标策略 π。对当前棋手，终局标签 z 胜为 +1、和为 0、负为 −1。价值回归和策略交叉熵共享网络。',
  ),
  formula: String.raw`\begin{aligned}\ell&=(z-v)^2-\pi^\top\log p+c\|\theta\|^2\\\mathbb E[z]&=P(\text{win})-P(\text{loss})\\{\rm score}&=\frac{W+D/2}{N}=\frac{1+\bar z}{2}\end{aligned}`,
  walk: t(
    'With 155 wins and 6 losses in 1,000 games, draws account for 839. Scoring a draw as half a point yields 574.5 points, or 57.45%. The signed average outcome is 0.149 and the raw win rate is 15.5%. These are three different summaries.',
    '1,000 局中胜 155、负 6，和局有 839 局。和棋计半分得到 574.5 分，即 57.45%。带符号平均结果为 0.149，纯胜率为 15.5%。这是三种不同的概括。',
  ),
  experiment: t(
    'The paper’s main chess match against Stockfish uses three hours per game plus 15 seconds per move. Training uses 5,000 first-generation TPUs for generating games. The authors report first surpassing their reference opponents after about four hours in chess, two hours in shogi and 30 hours in Go. These are milestones within longer training runs.',
    '论文中对 Stockfish 的国际象棋主赛用时为每局三小时，每步另加 15 秒。训练用 5,000 块第一代 TPU 生成棋局。作者报告首次超过对照对手的时间，国际象棋约四小时，将棋两小时，围棋 30 小时。这些只是更长训练中的里程碑。',
  ),
  comparison: {
    kind: 'example',
    title: t('What fills the rest of the chess match?', '国际象棋比赛其余对局是什么结果？'),
    metric: t('Games in the Stockfish match', '对 Stockfish 的局数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Losses', '负局'), 6.0],
      [t('Wins', '胜局'), 155.0],
      [t('Draws', '和局'), 839.0],
    ],
    pair: [0, 2],
    at: t(
      'Results on p. 5. Wins and losses reported, draws derived from the 1,000 games.',
      '第 5 页结果。胜负取自原文，和局由 1,000 局总数相减得到。',
    ),
  },
  interpretation: t(
    'Draws account for 83.9% of games. The 149-game excess of wins over losses determines the positive signed average. The 61% win rate reported against AlphaGo Zero in Go is a separate match with a different opponent.',
    '和局占 83.9%。胜局比负局多 149 局，决定带符号均值为正。围棋对 AlphaGo Zero 报告的胜率为 61%，来自另一场对阵不同对手的比赛。',
  ),
  caveat: t(
    'The algorithm is shared but trained networks are game-specific. Exact rules allow reliable lookahead. Hardware, time controls and opponent versions affect the comparison. The results do not establish equal playing strength under every resource limit.',
    '共享的是算法，训练出的网络按游戏区分。精确规则使前瞻可靠。硬件、用时规则与对手版本都会影响比较。结果无法确定各种资源限制下的相对棋力。',
  ),
  next: {
    title: 'Mastering the Game of Go without Human Knowledge',
    url: 'https://discovery.ucl.ac.uk/id/eprint/10045895/1/agz_unformatted_nature.pdf',
    guide: 'mastering-game-go-without-human',
    where: t(
      'AlphaGo Zero, Equation 1 and its self-play data',
      'AlphaGo Zero，公式 1 与自我对弈数据',
    ),
    lesson: t(
      'The loss structure remains recognizable. A binary Go outcome becomes a three-valued outcome when draws are allowed. Distinguish predicting the expected result from predicting the probability of a win.',
      '损失结构仍可辨认。允许和局后，围棋的二元胜负换成三值结果。注意区分预测期望结果与预测获胜概率。',
    ),
  },
  checks: [
    [
      t(
        'With no decisive games, what are the signed mean and score fraction?',
        '若全是和局，带符号均值和得分比例是多少？',
      ),
      t(
        'Every label is zero, giving mean zero and a score of one half.',
        '每个标签都是零，均值为零，得分比例为一半。',
      ),
    ],
    [
      t(
        'Can two players have equal expected outcome but different win rates?',
        '两名棋手期望结果相同，胜率却能不同吗？',
      ),
      t(
        'Yes. A player drawing every game and one winning half and losing half both average zero under signed outcomes.',
        '可以。每局都和与一半胜一半负，带符号结果均值都为零。',
      ),
    ],
  ],
  locations: t(
    'Self-play objective on pp. 2–3 and training and match conditions on pp. 4–5.',
    '第 2–3 页自我对弈目标与第 4–5 页训练及比赛条件。',
  ),
  model: trace(
    'experiment',
    t('How many losses would erase the lead?', '负多少局会让优势消失？'),
    t('Losses', '负局数'),
    t(
      'Hold total games at 1,000 and wins at 155. Convert draws into losses and score one point per win and half per draw. The two players tie at 50%.',
      '固定 1,000 局和 155 胜。将和棋改为负局，胜得一分、和得半分。双方得分率 50% 时打平。',
    ),
    1,
    [0.0, 6.0, 20.0, 50.0, 100.0, 130.0, 150.0, 155.0, 160.0, 200.0, 300.0, 500.0, 845.0],
    { label: t('Remaining draws', '剩余和局'), tex: String.raw`845-@x`, compute: (x) => 845 - x },
    {
      label: t('Match points', '比赛得分'),
      tex: String.raw`155+@a/2`,
      compute: (_x, a) => 155 + a / 2,
    },
    {
      label: t('Score (%)', '得分率（%）'),
      tex: String.raw`100\cdot @b/1000`,
      compute: (_x, _a, b) => (100 * b) / 1000,
    },
  ),
} satisfies Review;
