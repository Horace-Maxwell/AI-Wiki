import type { StepSolution } from './types';
export default {
  'learning-predict-methods-temporal-differences': {
    answer: {
      en: 'Treat the later prediction as a temporary target. Move the earlier value through a fraction of the gap. This example uses no intervening reward or discount, so an improved later forecast raises the earlier one.',
      zh: '先把后一次预测当成暂时目标，用两次预测差的一部分修正前值。这里中间没有奖励，也没有折扣，后面的预测提高，前面的估计就随之上升。',
    },
    math: "V'=0.4+0.1(V_{\\rm next}-0.4)",
    to: 'model',
  },
  'q-learning': {
    answer: {
      en: 'For a nonterminal transition, take the largest action value at the next state. Discount it and add the reward just observed. The behavior policy can still try another action. At a terminal state the future term vanishes.',
      zh: '非终止转移要在下个状态的各动作估值里取最大值，打折后加上刚观察到的奖励。实际行动仍然可以选择别的动作去探索。若到终止状态，未来那一项就归零。',
    },
    math: "y=r+\\gamma\\max_{a'}Q(s',a')",
    to: 'try',
  },
  'simple-statistical-gradient-following-algorithms': {
    answer: {
      en: 'Subtract the baseline from the sampled return. If the baseline rises above the reward of three, the advantage turns negative. In this example the log probability derivative is positive, so the sampled update changes sign too.',
      zh: '从采样回报里减去基线。基线超过奖励三时，优势就转负。算例里对数概率的导数为正，这一次更新也就跟着变号。',
    },
    math: '\\Delta z=0.1(3-b)\\cdot0.75',
    to: 'model',
  },
  'finite-time-analysis-multiarmed-bandit': {
    answer: {
      en: 'The less sampled choice has the larger uncertainty bonus. At a fixed round t, quadrupling its pull count n halves that bonus even when its average reward stays unchanged.',
      zh: '试得较少的选项有更大的不确定性奖励。固定当前轮次 t，拉动次数 n 翻两番，哪怕平均收益不变，奖励也会减半。',
    },
    math: 'b(n)=\\sqrt{2\\ln(t)/n},\\quad b(4n)=b(n)/2',
    to: 'model',
  },
  'bandit-based-monte-carlo-planning': {
    answer: {
      en: 'Each visited node counts visits to itself and its children. Selecting a child spends one simulation down that path. Backing up its return updates the counts and means on the path, so later simulations can take another branch.',
      zh: '每个访问过的节点都记录自己和子节点的访问次数。选中一个子节点，就沿这条路花掉一次模拟。把回报传回来，更新沿途的次数和均值，往后就可能改走另一支。',
    },
    to: 'research',
  },
  'reduction-imitation-learning-structured-prediction': {
    answer: {
      en: 'Small errors can push the learner toward the edge, where clean demonstrations rarely go. Collect expert actions at the states the learner visits. A higher overall error can come entirely from spending more time in hard states. Here p is the fraction of edge visits.',
      zh: '微小误差会把学习器带到边缘，顺利完成的示范很少经过那里。要在学习器实际到达的状态上收集专家动作。即使每类状态的错误率不变，光是更多时间停在困难状态，总错误率也会升高。这里 p 表示到达边缘的比例。',
    },
    math: 'e(p)=0.05(1-p)+0.50p',
    to: 'model',
  },
  'human-level-control-through-deep': {
    answer: {
      en: 'Only the largest next-state estimate enters this target. Raising a lower value until it ties the winner changes neither the maximum nor the target. Keep the target network and transition fixed for this comparison.',
      zh: '这个目标只看下一状态的最高估值。把较低的估值抬高到刚好打平，最大值没动，目标也就没动。检验时要固定目标网络和这条转移。',
    },
    math: 'y=1+0.9\\max(2,x)=2.8\\quad(x\\le2)',
    to: 'model',
  },
  'continuous-control-deep-reinforcement-learning': {
    answer: {
      en: 'Differentiate the critic with respect to the action, then multiply by the actor’s action derivative. In this example the critic peaks at three. Increasing the action helps to its left and hurts to its right.',
      zh: '先对动作求评价函数的导数，再乘策略网络输出的动作对参数的导数。这里评价函数在三处达到峰值。左边增大动作有利，右边再增大就不利。',
    },
    math: 'a=2\\theta,\\quad \\frac{dQ}{d\\theta}=-2(a-3)\\cdot2',
    to: 'model',
  },
  'mastering-game-go-deep-neural': {
    answer: {
      en: 'Use the same player’s perspective for the value and rollout. Mixing the network’s 0.6 with a loss worth −1 pulls the leaf value down by 1.6 times the rollout weight. Fold that result into the branch’s running mean.',
      zh: '价值估计和模拟胜负都按同一方的视角计算。把网络给的 0.6 和输棋的 −1 混合，叶子估值就减少模拟权重的 1.6 倍。再把结果并入分支的累计均值。',
    },
    math: 'v=(1-\\lambda)0.6-\\lambda',
    to: 'model',
  },
  'proximal-policy-optimization-algorithms': {
    answer: {
      en: 'For positive advantage here, the sampled term stops growing once the ratio reaches 1.2. Negative advantage reverses which side goes flat. Other samples or loss terms can still move the policy beyond either threshold.',
      zh: '算例中优势为正，概率比到 1.2 时，这一项就停止增长。优势为负，变平的一侧会对调。其他样本或损失项仍可能把策略推过这些阈值。',
    },
    math: 'L(r,A)=A\\min(r,1.2)\\qquad(A>0)',
    to: 'try',
  },
  'deep-reinforcement-learning-human-preferences': {
    answer: {
      en: 'A vote says which clip the person prefers. A simple model sums predicted rewards within each clip and fits the difference between the sums. The vote by itself gives no absolute reward scale or precise location of the decisive frame.',
      zh: '投票说明人更喜欢哪段短片。简单模型把每段里的预测奖励加起来，拟合两段总和的差。单张选票既没有给奖励规定绝对尺度，也没有标出决定胜负的具体画面。',
    },
    math: 'P(A\\succ B)=\\sigma(R_A-R_B)',
    to: 'model',
  },
  'mastering-game-go-without-human': {
    answer: {
      en: 'Raise each positive visit count to the inverse temperature and normalize across moves. This search policy supplies a training target. The game outcome supplies a separate target for the value head.',
      zh: '把各走法的正访问次数取温度倒数次幂，再在走法间归一化。这份搜索策略用作训练目标。棋局胜负另外给价值头提供目标。',
    },
    math: '\\pi_a=\\frac{N_a^{1/\\tau}}{\\sum_b N_b^{1/\\tau}},\\quad \\tau>0',
    to: 'model',
  },
  'soft-actor-critic': {
    answer: {
      en: 'With entropy weight one, the objective adds the average reward and the entropy of the action probabilities. Near certainty the loss of entropy can outweigh the small reward gain. Set the derivative to zero to locate the best mix.',
      zh: '熵的权重为一时，目标把平均奖励与动作概率的熵相加。接近只选一个动作时，熵的损失可能超过那一点奖励增益。把导数设为零，就能找到最佳比例。',
    },
    math: '1+\\ln\\frac{1-p}{p}=0\\;\\Rightarrow\\;p=\\frac{e}{1+e}',
    to: 'model',
  },
  'recurrent-world-models-facilitate-policy': {
    answer: {
      en: 'If a future can land only at minus two or plus two, the average may lie somewhere the system never visits. A planner that acts on the mean alone can miss the risk of the less likely outcome.',
      zh: '未来若只能落在负二或正二，均值却可能位于系统永远到不了的地方。规划器只盯着均值做决定，就可能漏掉低概率结果带来的风险。',
    },
    math: '\\mathbb E[X]=2p-2(1-p)=4p-2',
    to: 'model',
  },
  'mastering-atari-go-chess-shogi': {
    answer: {
      en: 'The learned dynamics advance a hidden state and predict a reward. A prediction head supplies a move prior and a value. A search can add the imagined rewards and a discounted leaf value without reconstructing every pixel.',
      zh: '学到的动力学推进隐藏状态并预测奖励。预测头给出走法先验和价值。搜索把想象中的奖励与折扣后的叶子价值相加，用不着逐个恢复像素。',
    },
    math: 'G=r_1+\\gamma r_2+\\gamma^2v_2',
    to: 'model',
  },
  'general-reinforcement-learning-algorithm-that': {
    answer: {
      en: 'Under half-point scoring, a draw earns half a win. Two agents with the same win rate can therefore have different scores. Report the win, draw and loss counts as well as the game and time control.',
      zh: '按半分制，一局和棋抵半场胜利。胜率相同的两个智能体，得分仍可能不同。除了棋类和时限，还要报告胜、和、负的局数。',
    },
    math: 's=\\frac{W+D/2}{W+D+L}',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;
