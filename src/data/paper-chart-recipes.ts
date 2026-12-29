import type { Bilingual } from '../lib/types';
/** One hand-worked expression for every row of an illustrative comparison.
 * Keep the original measurements in the separate research records. */
export type ChartRecipe = { why: Bilingual; math: string[]; rule?: string; code: string };
export const chartRecipes: Record<string, ChartRecipe> = {
  'computable-numbers-application-entscheidungsproblem': {
    why: {
      en: 'Compare the three bits with 101 one position at a time. A mismatch contributes 1. Change the target and check which prefixes tie.',
      zh: '逐位和 101 比较，错一位记 1。换个目标串，看看哪些前缀会打平。',
    },
    math: [String.raw`1+0+0`, String.raw`0+1+0`, String.raw`1+1+1`],
    code: `target = '101'
prefixes = ['001', '111', '010']
values = [sum(s[j] != target[j] for j in range(3)) for s in prefixes]`,
  },
  'logical-calculus-ideas-immanent-nervous': {
    why: {
      en: 'Group the eight inputs by the number of active contacts. The group sizes are 1, 3, 3 and 1. Add only the groups that meet the threshold. A threshold of 4 is out of reach.',
      zh: '按活跃接点数给八种输入分组，各组有 1、3、3、1 种。把达到阈值的几组相加。 阈值为 4 时，三个接点全开也达不到。',
    },
    math: [String.raw`3+3+1`, String.raw`3+1`, String.raw`1`, String.raw`0\quad(3<4)`],
    code: `from math import comb
contacts = 3
values = [sum(comb(contacts, j) for j in range(k, contacts+1)) for k in [1, 2, 3, 4]]`,
  },
  'mathematical-theory-communication': {
    why: {
      en: 'Each possible outcome contributes its probability times its surprise in bits. At either endpoint the draw is certain. Swap the two probabilities to test the symmetry.',
      zh: '每种结果贡献“概率 × 以比特计的自信息”。两个端点的抽取结果都确定。交换两项概率，检验对称性。',
    },
    math: [
      String.raw`-\log_2 1`,
      String.raw`-0.1\log_2 0.1-0.9\log_2 0.9`,
      String.raw`-0.25\log_2 0.25-0.75\log_2 0.75`,
      String.raw`-2(0.5)\log_2 0.5`,
      String.raw`-0.9\log_2 0.9-0.1\log_2 0.1`,
      String.raw`-\log_2 1`,
    ],
    code: `from math import log2
chances = [0, 0.1, 0.25, 0.5, 0.9, 1]
values = [-sum(x * log2(x) for x in [p, 1-p] if x > 0) for p in chances]`,
  },
  'computing-machinery-intelligence': {
    why: {
      en: 'The variance of one judgment is 0.7 × 0.3. Divide by the number of independent judgments before taking the square root. Quadruple the sample to halve the standard deviation.',
      zh: '一次判断的方差是 0.7 × 0.3。先除以独立判断的次数，再开方。把样本量变成四倍，看标准差减半。',
    },
    math: [
      String.raw`100\sqrt{0.7\times0.3/10}`,
      String.raw`100\sqrt{0.7\times0.3/40}`,
      String.raw`100\sqrt{0.7\times0.3/100}`,
      String.raw`100\sqrt{0.7\times0.3/400}`,
      String.raw`100\sqrt{0.7\times0.3/1000}`,
    ],
    code: `from math import sqrt
p = 0.7
values = [100 * sqrt(p * (1-p) / n) for n in [10, 40, 100, 400, 1000]]`,
  },
  'programming-computer-playing-chess': {
    why: {
      en: 'A ply is one move by one side. Each extra ply multiplies the number of leaves by 30. Count leaves only. Try a smaller branching factor.',
      zh: '一方走一步算一层。每加一层，叶子数乘 30。这里只数叶子，可以试试更小的分支数。',
    },
    math: [
      String.raw`30^{2}`,
      String.raw`30^{3}`,
      String.raw`30^{4}`,
      String.raw`30^{5}`,
      String.raw`30^{6}`,
    ],
    code: `branches = 30
values = [branches**depth for depth in [2, 3, 4, 5, 6]]`,
  },
  perceptron: {
    why: {
      en: 'Every pair allows two choices, independently. Another independent pair doubles the number of possible codes. A forced choice would contribute a factor of 1.',
      zh: '每对都能独立地二选一。再加一对，可能的编码数就翻倍。如果某一对只能选一个固定答案，它贡献的倍数就是 1。',
    },
    math: [
      String.raw`2^{4}`,
      String.raw`2^{5}`,
      String.raw`2^{6}`,
      String.raw`2^{7}`,
      String.raw`2^{8}`,
    ],
    code: `choices = 2
values = [choices**pairs for pairs in [4, 5, 6, 7, 8]]`,
  },
  'programs-common-sense': {
    why: {
      en: 'Count the starting fact once. Each round adds one fact until all five implications have fired. Shorten the chain to move the plateau earlier.',
      zh: '起点有一个已知事实。每轮增加一个，直到五条蕴含都已触发。把链缩短，看看数值何时不再增加。',
    },
    math: [
      String.raw`1+\min(5,0)`,
      String.raw`1+\min(5,1)`,
      String.raw`1+\min(5,3)`,
      String.raw`1+\min(5,5)`,
      String.raw`1+\min(5,7)`,
    ],
    code: `links = 5
values = [1 + min(links, tick) for tick in [0, 1, 3, 5, 7]]`,
  },
  'recursive-functions-symbolic-expressions-their': {
    why: {
      en: 'Copy one pair cell for each element of the left list and share the right tail. Vary the left length. An empty left list can return the right list directly.',
      zh: '左表每个元素要复制一个序对单元，右表直接共用。试着改变左表长度。左表为空时，直接返回右表。',
    },
    math: [
      String.raw`0\times1`,
      String.raw`1\times1`,
      String.raw`2\times1`,
      String.raw`5\times1`,
      String.raw`10\times1`,
    ],
    code: `cells_per_element = 1
values = [n * cells_per_element for n in [0, 1, 2, 5, 10]]`,
  },
  'machine-oriented-logic-based-resolution': {
    why: {
      en: 'Each clause has one fewer partner than the total number of clauses. Divide by 2 because reversing a pair gives the same candidate.',
      zh: '每个子句能搭配的对象比总数少一个。交换两项仍是同一对，所以要除以 2。',
    },
    math: [
      String.raw`\frac{2(2-1)}2`,
      String.raw`\frac{4(4-1)}2`,
      String.raw`\frac{8(8-1)}2`,
      String.raw`\frac{16(16-1)}2`,
      String.raw`\frac{32(32-1)}2`,
    ],
    code: `from math import comb
values = [comb(n, 2) for n in [2, 4, 8, 16, 32]]`,
  },
  'eliza-computer-program-study-natural': {
    why: {
      en: 'Reserve one word for the anchor. The left gap can take any length from zero to the number of remaining words. Its length fixes the right gap.',
      zh: '给锚点留一个词。左边空位可取零到剩余词数之间的任何整数。左边定了，右边也就定了。',
    },
    math: [String.raw`(3-1)+1`, String.raw`(5-1)+1`, String.raw`(8-1)+1`, String.raw`(13-1)+1`],
    code: `values = [sum(1 for left in range(n)) for n in [3, 5, 8, 13]]`,
  },
  'formal-basis-heuristic-determination-minimum': {
    why: {
      en: 'Add the estimated cost to the 4 already spent. Compare with the direct goal at 10. A tie leaves the next expansion to the tie-breaking rule.',
      zh: '已花费 4，再加上估计的剩余代价，和直达目标的 10 比较。相等时，下一步展开谁取决于平局规则。',
    },
    math: [String.raw`4+0`, String.raw`4+3`, String.raw`4+5`, String.raw`4+6`, String.raw`4+8`],
    code: `spent = 4
values = [spent + h for h in [0, 3, 5, 6, 8]]`,
  },
  'framework-representing-knowledge': {
    why: {
      en: 'Mark each slot O for observed, P for provisional or U for unknown. Count the marks. Change one P to O and check that the total stays six.',
      zh: '把已观察、暂定、未知的槽位分别标成 O、P、U，数每种标记有几个。将一个 P 改成 O，检查总数仍是六。',
    },
    math: [String.raw`1+1`, String.raw`1+1+1`, String.raw`1`],
    code: `slots = 'OOPPPU'
values = [sum(x == tag for x in slots) for tag in 'OPU']`,
  },
  'computer-science-empirical-inquiry': {
    why: {
      en: 'Start with the root and add the nodes at each of the next four depths. Compare this total with the final layer alone.',
      zh: '从根节点开始，依次加上后面四层的节点数。比较整棵树和最后一层各有多少个节点。',
    },
    math: [
      String.raw`1+2+2^2+2^3+2^4`,
      String.raw`1+3+3^2+3^3+3^4`,
      String.raw`1+4+4^2+4^3+4^4`,
      String.raw`1+5+5^2+5^3+5^4`,
      String.raw`1+10+10^2+10^3+10^4`,
    ],
    code: `depth = 4
values = [sum(b**d for d in range(depth+1)) for b in [2, 3, 4, 5, 10]]`,
  },
  'minds-brains-programs': {
    why: {
      en: 'Each checked answer fixes one entry. Each unchecked entry can still take either value. With all eight fixed there is exactly one compatible table.',
      zh: '每核对一个答案就固定一项。其余每项仍然有两种选择。八项都确定后，只剩一张相容的表。',
    },
    math: [
      String.raw`2^{8-0}`,
      String.raw`2^{8-2}`,
      String.raw`2^{8-3}`,
      String.raw`2^{8-6}`,
      String.raw`2^{8-8}`,
    ],
    code: `questions = 8
values = [2**(questions-seen) for seen in [0, 2, 3, 6, 8]]`,
  },
  'new-approach-linear-filtering-prediction': {
    why: {
      en: 'The prediction and measurement errors carry weights 1 − K and K. Squaring the weights gives their variance contributions. Try making the sensor noisier.',
      zh: '预测误差和测量误差的权重分别是 1 − K 和 K。权重平方后才用来算方差贡献。试着增大传感器噪声。',
    },
    math: [
      String.raw`4(1-0)^2+0^2`,
      String.raw`4(1-0.25)^2+0.25^2`,
      String.raw`4(1-0.5)^2+0.5^2`,
      String.raw`4(1-0.8)^2+0.8^2`,
      String.raw`4(1-1)^2+1^2`,
    ],
    code: `prior, sensor = 4, 1
values = [prior*(1-k)**2 + sensor*k**2 for k in [0, 0.25, 0.5, 0.8, 1]]`,
  },
  'nearest-neighbor-pattern-classification': {
    why: {
      en: 'Two independent nearby labels can disagree in either order. Compute one order, double it and express the result as a percent. Try 0.2 and 0.8.',
      zh: '两个独立的邻近标签有两种不同的排列会产生分歧。先算一种，再乘二并换成百分数。试试 0.2 和 0.8。',
    },
    math: [
      String.raw`200\times0.5(1-0.5)`,
      String.raw`200\times0.7(1-0.7)`,
      String.raw`200\times0.8(1-0.8)`,
      String.raw`200\times0.9(1-0.9)`,
      String.raw`200\times1(1-1)`,
    ],
    code: `probs = [0.5, 0.7, 0.8, 0.9, 1]
values = [100 * 2*p*(1-p) for p in probs]`,
  },
  'maximum-likelihood-incomplete-data-em': {
    why: {
      en: 'Apply the same update f at each step, starting at 0.5. Allocate part of the 125 ambiguous observations before updating the fraction. Keep full precision. The last row applies f eight times.',
      zh: '从 0.5 开始，每轮使用同一更新函数 f。先分配 125 个归属不明的观测，再更新比例。中途保留全部精度。最后一行把 f 连用八次。',
    },
    rule: String.raw`s=\frac{125p}{2+p},\quad f(p)=\frac{34+s}{72+s}`,
    math: [
      String.raw`\theta_0=\tfrac12`,
      String.raw`\frac{34+25}{72+25}`,
      String.raw`\frac{34+s_1}{72+s_1},\ s_1=\frac{125\theta_1}{2+\theta_1}`,
      String.raw`f^{\circ 3}(0.5)`,
      String.raw`f^{\circ 8}(0.5)`,
    ],
    code: `path = [0.5]
ambiguous = 125
for step in range(8):
    p = path[-1]
    expected = ambiguous*p / (2+p)
    path = path + [(34+expected) / (72+expected)]
values = [path[i] for i in [0, 1, 2, 3, 8]]`,
  },
  'theory-learnable': {
    why: {
      en: 'Take the natural log of the number of rules divided by the failure budget. Divide by the error tolerance, then round up to a whole sample.',
      zh: '把规则数除以允许的失败概率，取自然对数。再除以误差容忍度，向上取整得到样本量。',
    },
    math: [
      String.raw`\left\lceil\frac{\ln(100/0.01)}{0.2}\right\rceil`,
      String.raw`\left\lceil\frac{\ln(100/0.01)}{0.1}\right\rceil`,
      String.raw`\left\lceil\frac{\ln(100/0.01)}{0.05}\right\rceil`,
      String.raw`\left\lceil\frac{\ln(100/0.01)}{0.02}\right\rceil`,
      String.raw`\left\lceil\frac{\ln(100/0.01)}{0.01}\right\rceil`,
    ],
    code: `from math import ceil, log
rules, failure = 100, 0.01
values = [ceil(log(rules / failure) / e) for e in [0.2, 0.1, 0.05, 0.02, 0.01]]`,
  },
  'decision-theoretic-generalization-line-learning': {
    why: {
      en: 'An error rate of 0.2 contributes a factor of 0.8 per round. Multiply the factors before converting to a percentage. The product bounds the error.',
      zh: '错误率为 0.2 时，每轮的因子是 0.8。先把各轮因子相乘，再换成百分数。乘积给出错误率上界。',
    },
    math: [
      String.raw`100(2\sqrt{0.2\times0.8})^{1}`,
      String.raw`100(2\sqrt{0.2\times0.8})^{2}`,
      String.raw`100(2\sqrt{0.2\times0.8})^{5}`,
      String.raw`100(2\sqrt{0.2\times0.8})^{10}`,
    ],
    code: `from math import sqrt
error = 0.2
factor = 2 * sqrt(error * (1-error))
values = [100 * factor**t for t in [1, 2, 5, 10]]`,
  },
  'random-search-hyper-parameter-optimization': {
    why: {
      en: 'A single draw misses with probability 0.9. Raise that probability to the number of independent trials, then subtract the result from 1. This gives the chance of at least one hit.',
      zh: '一次抽取落空的概率是 0.9。求所有独立试验都落空的概率，要把它连乘相应次数。用 1 减去这个结果，就是至少命中一次的概率。',
    },
    math: [
      String.raw`100(1-0.9^{1})`,
      String.raw`100(1-0.9^{4})`,
      String.raw`100(1-0.9^{8})`,
      String.raw`100(1-0.9^{16})`,
      String.raw`100(1-0.9^{32})`,
    ],
    code: `hit = 0.1
values = [100 * (1 - (1-hit)**n) for n in [1, 4, 8, 16, 32]]`,
  },
  'unified-approach-interpreting-model-predictions': {
    why: {
      en: 'For each feature, average the gain when it enters first and the gain when it enters second. Add the two answers to the empty score of 2 and check that you recover 10.',
      zh: '对每个特征，分别算先加入和后加入的增量，再取平均。两项归因加上空集的 2，检查是否还原 10。',
    },
    math: [String.raw`\frac{(4-2)+(10-5)}2`, String.raw`\frac{(5-2)+(10-4)}2`],
    code: `empty, a_only, b_only, both = 2, 5, 4, 10
b = ((b_only-empty) + (both-a_only)) / 2
a = ((a_only-empty) + (both-b_only)) / 2
values = [b, a]`,
  },
  'causal-diagrams-empirical-research': {
    why: {
      en: 'Use each group’s own fraction of hard tasks for the first two rows. For the last two, give both groups the same mix. The completion rates within each difficulty stay fixed.',
      zh: '前两行按各组实际的难题比例加权。后两行改成两组共用一种比例。各难度下的完成率保持不变。',
    },
    math: [
      String.raw`0.8(50)+0.2(90)`,
      String.raw`0.2(40)+0.8(80)`,
      String.raw`0.5(40)+0.5(80)`,
      String.raw`0.5(50)+0.5(90)`,
    ],
    code: `with_hard, without_hard = 0.8, 0.2
common = (with_hard + without_hard) / 2
values = [with_hard*50 + (1-with_hard)*90,
          without_hard*40 + (1-without_hard)*80,
          common*40 + (1-common)*80,
          common*50 + (1-common)*90]`,
  },
  'learning-representations-back-propagating-errors': {
    why: {
      en: 'Multiply the activation by the distance left to 1. Opposite ends of the sigmoid give the same small slope. Try moving closer to the midpoint.',
      zh: '把激活值乘以它离 1 的距离。曲线两端对称位置的斜率一样小。试着往中点靠。',
    },
    math: [
      String.raw`0.01(1-0.01)`,
      String.raw`0.10(1-0.10)`,
      String.raw`0.50(1-0.50)`,
      String.raw`0.90(1-0.90)`,
      String.raw`0.99(1-0.99)`,
    ],
    code: `activations = [0.01, 0.10, 0.50, 0.90, 0.99]
values = [h*(1-h) for h in activations]`,
  },
  'approximation-superpositions-sigmoidal-function': {
    why: {
      en: 'The target is 1 on this side of the step. Subtract the logistic output from 1. The expression below is the same error written with a positive exponent.',
      zh: '阶跃这一侧的目标是 1。用 1 减去逻辑函数的输出，整理后，误差可以写成下面这个指数为正的式子。',
    },
    math: [
      String.raw`\frac{1}{1+e^{1\times0.25}}`,
      String.raw`\frac{1}{1+e^{4\times0.25}}`,
      String.raw`\frac{1}{1+e^{8\times0.25}}`,
      String.raw`\frac{1}{1+e^{16\times0.25}}`,
    ],
    code: `from math import exp
distance = 0.25
values = [1/(1+exp(k*distance)) for k in [1, 4, 8, 16]]`,
  },
  'adam-method-stochastic-optimization': {
    why: {
      en: 'At the first step both bias corrections cancel the initial shrinkage. Without them, divide the shrunken first moment by the square root of the shrunken second moment.',
      zh: '两项偏差校正一起用，可以抵消第一步的收缩。跳过校正时，拿缩小后的一阶矩除以缩小后的二阶矩的平方根。',
    },
    math: [
      String.raw`2/\sqrt{2^2}`,
      String.raw`0.1/\sqrt{1-0.99}`,
      String.raw`0.1/\sqrt{1-0.999}`,
      String.raw`0.1/\sqrt{1-0.9999}`,
    ],
    code: `from math import sqrt
gradient, beta1 = 2, 0.9
corrected = gradient / sqrt(gradient**2)
values = [corrected] + [(1-beta1)*gradient / sqrt((1-b)*gradient**2) for b in [0.99, 0.999, 0.9999]]`,
  },
  'lottery-ticket-hypothesis': {
    why: {
      en: 'Keep four fifths of the surviving connections at each pass. The fraction removed is fixed, so the number removed gets smaller.',
      zh: '每轮留下现有连接的五分之四。删掉的比例不变，删掉的条数会越来越少。',
    },
    math: [
      String.raw`10000\times0.8^{0}`,
      String.raw`10000\times0.8^{1}`,
      String.raw`10000\times0.8^{2}`,
      String.raw`10000\times0.8^{3}`,
      String.raw`10000\times0.8^{4}`,
    ],
    code: `initial, keep = 10000, 0.8
values = [initial*keep**r for r in range(5)]`,
  },
  'overcoming-catastrophic-forgetting-neural-networks': {
    why: {
      en: 'The old optimum is 2 and the new one is 8. Weight the old one by its importance F and the new one by 1. Divide by the total weight.',
      zh: '旧最优点是 2，新最优点是 8。旧值的权重是重要性 F，新值的权重是 1。加权求和后除以总权重。',
    },
    math: [
      String.raw`\frac{0\times2+8}{0+1}`,
      String.raw`\frac{1\times2+8}{1+1}`,
      String.raw`\frac{3\times2+8}{3+1}`,
      String.raw`\frac{9\times2+8}{9+1}`,
    ],
    code: `old, new = 2, 8
values = [(f*old + new) / (1+f) for f in [0, 1, 3, 9]]`,
  },
  'distinctive-image-features-scale-invariant': {
    why: {
      en: 'Keep the closest match at distance 4. Divide by the runner-up distance. A smaller ratio means the closest match stands out more clearly.',
      zh: '最近的匹配距离固定为 4，除以次近距离。比值越小，第一名的优势越明显。',
    },
    math: [
      String.raw`\frac{4}{4}`,
      String.raw`\frac{4}{5}`,
      String.raw`\frac{4}{8}`,
      String.raw`\frac{4}{10}`,
    ],
    code: `nearest = 4
values = [nearest / second for second in [4, 5, 8, 10]]`,
  },
  'scaling-laws-neural-language-models': {
    why: {
      en: 'Measure compute relative to the first budget. Apply the fitted exponent to that ratio. Doubling compute gives a smaller multiplier for the model size.',
      zh: '用第一档预算作参照，计算计算量倍数，再把它提升到拟合出的幂次。计算量翻倍时，模型规模的倍数小于二。',
    },
    math: [String.raw`1^{0.73}`, String.raw`2^{0.73}`, String.raw`4^{0.73}`, String.raw`10^{0.73}`],
    code: `exponent = 0.73
values = [compute**exponent for compute in [1, 2, 4, 10]]`,
  },
  'auto-encoding-variational-bayes': {
    why: {
      en: 'The two variances both equal 1, so the variance terms cancel. Square the shift in the mean and divide by 2. Try a negative shift of the same size.',
      zh: '两个方差都为 1，方差项抵消。把均值偏移量平方再除以 2。试试大小相同、方向相反的偏移。',
    },
    math: [
      String.raw`\frac{0^2}{2}`,
      String.raw`\frac{0.5^2}{2}`,
      String.raw`\frac{1^2}{2}`,
      String.raw`\frac{2^2}{2}`,
    ],
    code: `means = [0, 0.5, 1, 2]
values = [mu**2 / 2 for mu in means]`,
  },
  'wasserstein-gan': {
    why: {
      en: 'Match points of equal height. Every point travels the same horizontal distance. Moving vertically as well could only add cost.',
      zh: '把高度相同的点配在一起。每个点水平移动的距离相同。若再加上竖直位移，代价只会增加。',
    },
    math: [
      String.raw`\lvert 0\rvert`,
      String.raw`\lvert 0.01\rvert`,
      String.raw`\lvert 0.1\rvert`,
      String.raw`\lvert 1\rvert`,
    ],
    code: `offsets = [0, 0.01, 0.1, 1]
values = [abs(offset) for offset in offsets]`,
  },
  'adding-conditional-control-text-image': {
    why: {
      en: 'Start from the frozen output of 4. Multiply the feature by the new branch weight before adding it. Try a negative weight.',
      zh: '从冻结分支的输出 4 出发。先用新分支的权重乘特征，再相加。试试负权重。',
    },
    math: [
      String.raw`4+0\times3`,
      String.raw`4+0.25\times3`,
      String.raw`4+0.5\times3`,
      String.raw`4+1\times3`,
    ],
    code: `base, feature = 4, 3
values = [base + w*feature for w in [0, 0.25, 0.5, 1]]`,
  },
  'learning-predict-methods-temporal-differences': {
    why: {
      en: 'Count intervals from the left endpoint and divide by the total width. In a fair walk each interior state has the average value of its neighbors.',
      zh: '从左端数已经走过的区间，用区间数除以总宽度。公平游走中，每个内部状态的值都是左右邻点的平均值。',
    },
    math: [
      String.raw`\frac16`,
      String.raw`\frac26`,
      String.raw`\frac36`,
      String.raw`\frac46`,
      String.raw`\frac56`,
    ],
    code: `width = 6
values = [i / width for i in range(1, 6)]`,
  },
  'q-learning': {
    why: {
      en: 'Update the first state before updating the prize state. The first visit therefore sees a prize estimate of zero. The final row uses the known prize directly.',
      zh: '先更新起点，再更新领奖状态。第一次走到起点时，奖赏估计仍是零。最后一行直接使用已知奖赏。',
    },
    math: [
      String.raw`0+0.5(0.9\times0-0)`,
      String.raw`0+0.5(0.9\times2-0)`,
      String.raw`0.9+0.5(0.9\times3-0.9)`,
      String.raw`0.9\times4`,
    ],
    code: `rate, discount, reward = 0.5, 0.9, 4
right, prize = 0, 0
values = []
for visit in range(3):
    right = right + rate*(discount*prize - right)
    prize = prize + rate*(reward - prize)
    values = values + [right]
values = values + [discount*reward]`,
  },
  'simple-statistical-gradient-following-algorithms': {
    why: {
      en: 'Multiply the reward gap of 2 by the probability of each action. This is the expected logit gradient before multiplying by the learning rate.',
      zh: '奖励差为 2，依次乘上两个动作各自的概率。得到的是尚未乘学习率的期望 logit 梯度。',
    },
    math: [
      String.raw`2\times0.1(1-0.1)`,
      String.raw`2\times0.25(1-0.25)`,
      String.raw`2\times0.5(1-0.5)`,
      String.raw`2\times0.75(1-0.75)`,
      String.raw`2\times0.9(1-0.9)`,
    ],
    code: `high, low = 3, 1
values = [(high-low)*p*(1-p) for p in [0.1, 0.25, 0.5, 0.75, 0.9]]`,
  },
  'finite-time-analysis-multiarmed-bandit': {
    why: {
      en: 'Keep the clock at 100. Only the number of pulls of this arm changes. Quadrupling the count halves the exploration bonus.',
      zh: '把总轮数固定在 100，只改变这只臂的尝试次数。次数变成四倍，探索奖励减半。',
    },
    math: [
      String.raw`\sqrt{2\ln(100)/5}`,
      String.raw`\sqrt{2\ln(100)/10}`,
      String.raw`\sqrt{2\ln(100)/20}`,
      String.raw`\sqrt{2\ln(100)/40}`,
      String.raw`\sqrt{2\ln(100)/80}`,
    ],
    code: `from math import log, sqrt
time = 100
values = [sqrt(2*log(time)/n) for n in [5, 10, 20, 40, 80]]`,
  },
  'bandit-based-monte-carlo-planning': {
    why: {
      en: 'Add the exploration bonus to each child’s mean. Both share the same parent count. The less visited child gets a larger bonus. Try setting the exploration factor to zero.',
      zh: '给每个子节点的均值加上探索奖励。二者共用父节点的访问数，访问较少的子节点奖励更大。把探索因子调成零试试。',
    },
    math: [String.raw`0.6+\sqrt{\ln(100)/80}`, String.raw`0.4+\sqrt{\ln(100)/20}`],
    code: `from math import log, sqrt
c, visits = 1, [80, 20]
means = [0.6, 0.4]
values = [means[i]+c*sqrt(log(sum(visits))/visits[i]) for i in range(2)]`,
  },
  'human-level-control-through-deep': {
    why: {
      en: 'Start with the same immediate reward. If the episode ends here, there is no future value. Otherwise add the discounted maximum over the next actions.',
      zh: '两行的即时奖励相同。如果回合在这里结束，未来价值为零。否则，再加下一步各动作中最大价值的折现值。',
    },
    math: [String.raw`1+0`, String.raw`1+0.9\times4`],
    code: `reward, discount, best_next = 1, 0.9, 4
values = [reward + live*discount*best_next for live in [0, 1]]`,
  },
  'deep-reinforcement-learning-human-preferences': {
    why: {
      en: 'Put the score gap into the logistic function. A tie splits the probability equally. Reversing the order of the two clips changes the sign of the gap.',
      zh: '把分差代入逻辑函数。打平时两边概率相同。交换两个片段的顺序，分差就会变号。',
    },
    math: [
      String.raw`\frac{100}{1+e^2}`,
      String.raw`\frac{100}{1+e^1}`,
      String.raw`\frac{100}{1+e^0}`,
      String.raw`\frac{100}{1+e^{-1}}`,
      String.raw`\frac{100}{1+e^{-2}}`,
    ],
    code: `from math import exp
gaps = [-2, -1, 0, 1, 2]
values = [100/(1+exp(-gap)) for gap in gaps]`,
  },
  'soft-actor-critic': {
    why: {
      en: 'Divide the value gap of 1 by the temperature. Normalize the two exponentials after subtracting the larger logit. A larger temperature shrinks the effective gap.',
      zh: '价值差为 1，先除以温度。两个分数都减去较大者，再取指数并归一化。温度升高会缩小实际分差。',
    },
    math: [
      String.raw`\frac{100}{1+e^{-1/0.25}}`,
      String.raw`\frac{100}{1+e^{-1/0.5}}`,
      String.raw`\frac{100}{1+e^{-1/1}}`,
      String.raw`\frac{100}{1+e^{-1/2}}`,
      String.raw`\frac{100}{1+e^{-1/4}}`,
    ],
    code: `from math import exp
gap = 1
values = [100/(1+exp(-gap/t)) for t in [0.25, 0.5, 1, 2, 4]]`,
  },
  'general-reinforcement-learning-algorithm-that': {
    why: {
      en: 'The match report gives wins and losses. Subtract both from the number of games to recover draws. These are game counts in one match.',
      zh: '比赛记录给出了胜负局数。用总局数减去两者，算出和棋局数。这些数只描述这一场比赛。',
    },
    math: [String.raw`L=6`, String.raw`W=155`, String.raw`1000-155-6`],
    code: `games, wins, losses = 1000, 155, 6
values = [losses, wins, games-wins-losses]`,
  },
  'probabilistic-relevance-framework': {
    why: {
      en: 'Divide the mention count by that count plus 1.5. At the average document length this is the saturation fraction. Watch what happens when the count doubles.',
      zh: '提及次数除以它自身加 1.5。在平均文档长度下，这就得到饱和比例。看看次数翻倍后，比例增大多少。',
    },
    math: [
      String.raw`\frac{1}{1+1.5}`,
      String.raw`\frac{2}{2+1.5}`,
      String.raw`\frac{3}{3+1.5}`,
      String.raw`\frac{6}{6+1.5}`,
      String.raw`\frac{12}{12+1.5}`,
    ],
    code: `k1 = 1.5
values = [f/(f+k1) for f in [1, 2, 3, 6, 12]]`,
  },
  'flocks-herds-schools': {
    why: {
      en: 'Scan all neighbors for every member, including its own position in the scan. Doubling the population doubles both dimensions of the table.',
      zh: '每个成员都扫描全体位置，包括自己的位置。群体数量翻倍时，扫描表的行数和列数都翻倍。',
    },
    math: [
      String.raw`20\times20`,
      String.raw`40\times40`,
      String.raw`80\times80`,
      String.raw`160\times160`,
    ],
    code: `flocks = [20, 40, 80, 160]
values = [n*n for n in flocks]`,
  },
  'rapidly-exploring-random-trees': {
    why: {
      en: 'Split the line at the midpoints 2 and 6. The end cells stop at the sampling limits 0 and 10. Divide each cell’s length by the total length.',
      zh: '在中点 2 和 6 处分段。两端的区域止于抽样边界 0 和 10。用每段长度除以总长。',
    },
    math: [
      String.raw`100\frac{2-0}{10}`,
      String.raw`100\frac{6-2}{10}`,
      String.raw`100\frac{10-6}{10}`,
    ],
    code: `x = [1, 3, 9]
edges = [0, (x[0]+x[1])/2, (x[1]+x[2])/2, 10]
values = [100*(edges[j+1]-edges[j]) / (edges[-1]-edges[0]) for j in range(3)]`,
  },
  'k-anonymity': {
    why: {
      en: 'Group records by the fields an observer sees. Count how many records carry each group label. The smallest count sets the guarantee in this table.',
      zh: '按观察者能看到的字段给记录分组。数各组的记录，最小组的大小决定这张表能保证的匿名程度。',
    },
    math: [String.raw`1+1`, String.raw`1+1+1+1`, String.raw`1+1+1+1+1+1`],
    code: `groups = 'AABBBBCCCCCC'
values = [sum(x == tag for x in groups) for tag in 'ABC']`,
  },
  'robust-de-anonymization-large-datasets': {
    why: {
      en: 'Imagine 10,000 cases. Of the cases present, 90% are flagged. Of the rest, 1% are flagged in error. Divide the true flags by all flags.',
      zh: '假设有 10,000 个样本。在集合内的样本有 90% 被标记，其余样本有 1% 被误标。用正确标记数除以全部标记数。',
    },
    math: [
      String.raw`100\frac{90}{90+99}`,
      String.raw`100\frac{450}{450+95}`,
      String.raw`100\frac{900}{900+90}`,
      String.raw`100\frac{4500}{4500+50}`,
    ],
    code: `size = 10000
sensitivity, false_rate = 0.9, 0.01
proportions = [0.01, 0.05, 0.1, 0.5]
hits = [size*p*sensitivity for p in proportions]
false = [size*(1-p)*false_rate for p in proportions]
values = [100*hits[j]/(hits[j]+false[j]) for j in range(4)]`,
  },
  'fairness-through-awareness': {
    why: {
      en: 'Measure the absolute difference from 0.6. Remove the allowed gap of 0.1 and keep only the excess. A zero means the constraint is satisfied. Round only at the end.',
      zh: '算出和 0.6 的绝对差，扣掉允许的 0.1，只保留超出的部分。零表示满足约束。 最后再舍入。',
    },
    math: [
      String.raw`\max(0,\lvert 0.3-0.6\rvert-0.1)`,
      String.raw`\max(0,\lvert 0.5-0.6\rvert-0.1)`,
      String.raw`\max(0,\lvert 0.6-0.6\rvert-0.1)`,
      String.raw`\max(0,\lvert 0.7-0.6\rvert-0.1)`,
      String.raw`\max(0,\lvert 0.8-0.6\rvert-0.1)`,
    ],
    code: `reference, allowed = 0.6, 0.1
values = [max(0,abs(p-reference)-allowed) for p in [0.3,0.5,0.6,0.7,0.8]]`,
  },
  'concrete-problems-ai-safety': {
    why: {
      en: 'The fast route cleans two more desks and damages three objects. Deduct the damage charge three times. A negative difference favors the careful route.',
      zh: '快路线多清理两张桌子，也损坏三件物品。把单件损失扣三次。差值为负时，谨慎路线得分更高。',
    },
    math: [
      String.raw`2-3\times0`,
      String.raw`2-3\times0.5`,
      String.raw`2-3\times1`,
      String.raw`2-3\times1.5`,
    ],
    code: `gain, damaged = 2, 3
values = [gain-damaged*cost for cost in [0, 0.5, 1, 1.5]]`,
  },
  'inherent-trade-offs-fair-determination': {
    why: {
      en: 'Average the scores 0.8 and 0.2 using the positive and negative shares. Subtract the positive share. A zero checks only one necessary mean condition.',
      zh: '用正负样本的比例对 0.8 和 0.2 加权平均，再减去正例比例。即使差为零，也只满足了一个必要的均值条件。',
    },
    math: [
      String.raw`0.8(0.1)+0.2(1-0.1)-0.1`,
      String.raw`0.8(0.25)+0.2(1-0.25)-0.25`,
      String.raw`0.8(0.5)+0.2(1-0.5)-0.5`,
      String.raw`0.8(0.75)+0.2(1-0.75)-0.75`,
      String.raw`0.8(0.9)+0.2(1-0.9)-0.9`,
    ],
    code: `positive, negative = 0.8, 0.2
values = [positive*p+negative*(1-p)-p for p in [0.1, 0.25, 0.5, 0.75, 0.9]]`,
  },
  'model-cards-model-reporting': {
    why: {
      en: 'Among predicted smiles, count the false flags and divide by all positive predictions. Add true and false positives to get that denominator.',
      zh: '在被判为微笑的样本中数出误报，再除以所有预测为正的样本数。分母是真阳性和假阳性之和。',
    },
    math: [
      String.raw`100\frac{14}{18+14}`,
      String.raw`100\frac{10}{16+10}`,
      String.raw`100\frac{8}{15+8}`,
      String.raw`100\frac{4}{13+4}`,
      String.raw`100\frac{2}{12+2}`,
    ],
    code: `indices = [2, 4, 5, 7, 8]
true_counts = [20-j for j in indices]
false_counts = [18-2*j for j in indices]
values = [100*false_counts[i]/(true_counts[i]+false_counts[i]) for i in range(5)]`,
  },
  'datasheets-datasets': {
    why: {
      en: 'At worst every unchecked prediction could change the accuracy count. Divide the unchecked count by the full sample size and convert to percentage points.',
      zh: '最坏情况下，每个未核验的预测都可能改变正确数。用未核验数除以总数，再换算成百分点。',
    },
    math: [
      String.raw`100\frac{1000-500}{1000}`,
      String.raw`100\frac{1000-800}{1000}`,
      String.raw`100\frac{1000-950}{1000}`,
      String.raw`100\frac{1000-1000}{1000}`,
    ],
    code: `total = 1000
values = [100*(total-n)/total for n in [500, 800, 950, 1000]]`,
  },
  'hidden-technical-debt-machine-learning': {
    why: {
      en: 'Apply the scale and offset to each score, then count scores at or above the threshold. Compare changing only the scale with scaling the threshold too.',
      zh: '先对每个分数缩放、平移，再数达到或超过阈值的个数。试试只改分数刻度，再试试同时改阈值。',
    },
    math: [String.raw`0+0+1+1`, String.raw`0+1+1+1`, String.raw`0+0+1+1`, String.raw`0+1+1+1`],
    code: `scores = [0.1, 0.4, 0.6, 0.9]
settings = [(1, 0, 0.5), (2, 0, 0.5), (2, 0, 1), (2, 0.3, 1)]
values = [sum(k*x+b >= cutoff for x in scores) for k,b,cutoff in settings]`,
  },
};
