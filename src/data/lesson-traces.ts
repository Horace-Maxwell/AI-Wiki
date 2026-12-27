import type { Bilingual } from '../lib/types';

/** A worked example plus a transfer question. The two languages share the
 * same expressions. Code is a line to inspect, never an implied runnable cell. */
type Line = { explanation: Bilingual; math?: string; code?: string };
type Trace = { steps: [Line, Line, Line]; ask: Bilingual; answer: Bilingual };
const t = (en: string, zh: string) => ({ en, zh });
const x = (math: string, en: string, zh: string): Line => ({ math, explanation: t(en, zh) });
const c = (code: string, en: string, zh: string): Line => ({ code, explanation: t(en, zh) });
const r = (
  a: Line,
  b: Line,
  d: Line,
  ask: string,
  q: string,
  answer: string,
  z: string,
): Trace => ({ steps: [a, b, d], ask: t(ask, q), answer: t(answer, z) });
export const lessonTraces: Record<string, Trace> = {
  'what-ai-does': r(
    x(
      '3\\times28=84',
      'At 28 degrees the rule predicts 84 cups. We can check its past guesses against actual sales.',
      '28 度时，按这个规则明天会卖 84 杯。先用过去的销量检验它。',
    ),
    x(
      '2+2+2+1+1=8',
      'Count the size of each miss. Guessing two too high and two too low costs four cups in total.',
      '逐天看差了几杯。一天多猜两杯，一天少猜两杯，合起来差四杯。',
    ),
    x(
      '8/5=1.6',
      'Spread the eight cups across the five days. The unit is cups per day.',
      '五天一共差八杯，平均每天差 1.6 杯。',
    ),
    'If a sixth day misses by four, what is the new average?',
    '第六天差四杯，新的平均误差是多少？',
    '(8 + 4) ÷ 6 = 2 cups per day. A new day changes both the sum and the count.',
    '(8 + 4) ÷ 6 = 2 杯。总误差和天数都变了。',
  ),
  'first-code': r(
    c(
      'print(3 * 28)',
      'Python works out the product inside the parentheses first.',
      'Python 先算括号里的乘法。',
    ),
    x(
      '3\\times28=84',
      'The printed number is a count of cups. Python has no idea what the unit is.',
      '屏幕上的 84 指杯数。Python 本身并不知道单位。',
    ),
    x(
      '3\\times30=84+3\\times2=90',
      'Two extra degrees add two groups of three cups.',
      '多两度，就多两份三杯。',
    ),
    'Which line prints the forecast at 26 degrees?',
    '哪行代码能打印 26 度时的预测？',
    'print(3 * 26) prints 78. A missing * would give Python no multiplication instruction.',
    'print(3 * 26) 会打印 78。星号告诉 Python 这里要相乘。',
  ),
  variables: r(
    c(
      'knob = 3\ntemperature = 20',
      'These names now refer to two numbers.',
      '这两个名字现在各自指向一个数。',
    ),
    c(
      'cups = knob * temperature',
      'Evaluate the right side now. Store the result, 60, under cups.',
      '先算右边，得到 60。现在 cups 指向这个结果。',
    ),
    c(
      'temperature = 30\nprint(cups)  # 60',
      'Changing one name leaves the earlier result alone.',
      '重新给 temperature 赋值，先前算好的杯数依然是 60。',
    ),
    'How do you make cups hold 90?',
    '怎样让 cups 变成 90？',
    'Run cups = knob * temperature again after the change. Printing only reads a value.',
    '改完再运行 cups = knob * temperature。print 只读取已有的值。',
  ),
  lists: r(
    c(
      'sold = [32, 43, 62, 74, 91]',
      'Point to each sale, counting the steps from the left edge.',
      '从最左边那笔销量出发，数数要移动几格。',
    ),
    c(
      'sold[0]  # 32\nsold[2]  # 62',
      'The first sale takes zero steps. Two steps reach the middle.',
      '第一笔走零格。走两格就到中间。',
    ),
    c(
      'sold[len(sold) - 1]  # 91',
      'There are five sales and four gaps between them.',
      '五笔销量之间只有四个间隔。',
    ),
    'Append 101. What do sold[4] and sold[-1] give now?',
    '末尾添上 101。此时 sold[4] 和 sold[-1] 各是多少？',
    '91 and 101. Index 4 stays put. Index −1 counts from the new end.',
    '分别是 91 和 101。下标 4 位置没动，−1 从新的末尾倒着数。',
  ),
  decisions: r(
    c(
      '28 > 25  # True',
      'The first branch runs because 28 clears the cutoff.',
      '28 超过阈值，进入第一个分支。',
    ),
    c(
      '25 > 25  # False',
      'At equality a strict comparison fails. Python takes the other branch.',
      '刚好相等时，严格大于不成立，程序走另一条路。',
    ),
    c(
      '25 >= 25  # True',
      'Adding the equals sign moves the boundary case to the first branch.',
      '添一个等号，刚好踩线的情况就归到第一个分支。',
    ),
    'Which of 24, 25 and 26 changes branch when > becomes >=?',
    '把 > 改成 >=，24、25、26 中哪个会换分支？',
    'Only 25. Always test the boundary and one point on either side.',
    '只有 25。检验规则时，边界和边界两侧都要试。',
  ),
  loops: r(
    c(
      'temps = [10, 15, 20, 25, 30]',
      'Each item gets one turn as the current temperature.',
      '列表里每个数都要轮流当一次当前温度。',
    ),
    c(
      'for t in temps:\n    print(3 * t)',
      'On the first turn t is 10, so the program prints 30. On the fifth it prints 90.',
      '第一轮 t 是 10，打印 30。第五轮打印 90。',
    ),
    c(
      'temps.append(35)',
      'Run the loop again after this edit. The new final pass prints 105.',
      '加完再跑一遍循环。新增的最后一轮会打印 105。',
    ),
    'If two temperatures are both 20, how often does their 60 print?',
    '有两天气温都是 20 度，对应的 60 会打印几次？',
    'Twice. The loop visits list positions, including repeated values.',
    '两次。循环逐个访问列表位置，重复的值也会访问。',
  ),
  functions: r(
    c(
      'def guess(knob, temperature):\n    return knob * temperature',
      'The two inputs have local names. The body runs when you call the function.',
      '两个输入在函数里各有一个名字。调用时才会执行函数体。',
    ),
    c(
      'guess(3, 28)  # 84',
      'The first input fills knob. The second fills temperature.',
      '第一个数交给 knob，第二个数交给 temperature。',
    ),
    c(
      'guess(2, 20)  # 40',
      'A new call uses fresh inputs with the same rule.',
      '再次调用，换了输入，沿用原来的规则。',
    ),
    'Would testing only guess(28, 3) catch an input swap?',
    '只测 guess(28, 3) 能发现参数顺序弄反了吗？',
    'No. Multiplication gives 84 either way. Try named arguments to make each role explicit.',
    '不能。交换顺序乘积还是 84。用参数名传值能看清各自的作用。',
  ),
  'counting-words': r(
    c(
      '"the cat sat on the mat the cat ran".split()',
      'Splitting on whitespace gives nine words.',
      '按空白切开，得到九个词。',
    ),
    c(
      '["cat", "mat", "cat"]',
      'Keep only immediate neighbours to the right of “the”. Three places qualify.',
      '只留 the 紧右边的词，符合条件的位置有三个。',
    ),
    x(
      'P(\\mathrm{cat}\\mid\\mathrm{the})=2/3',
      'Two of those three neighbours are cat. This fraction describes this tiny text.',
      '三个邻居中两个是 cat。这个比例只描述这段小文本。',
    ),
    'If we append just “the”, do we get a fourth observed neighbour?',
    '只在句末添一个 the，能观察到第四个邻居吗？',
    'No. That final word has no word on its right. Count complete pairs for this estimate.',
    '不能。最后一个词右边没有词，这里只数完整词对。',
  ),
  errors: r(
    c(
      'temperature = 28',
      'Spell the name once and follow the same letters into the next line.',
      '先记下赋值时的拼写，逐个字母对照下一行。',
    ),
    c(
      'print(3 * tempreture)  # NameError',
      'In a fresh session Python cannot look up this different name. The multiplication never finishes.',
      '在新会话里，Python 查不到这个拼错的名字，乘法还没算完就停了。',
    ),
    c(
      'print(3 * temperature)  # 84',
      'Fix the name, then check 84 by hand.',
      '改好名字，再手算一下 84 对不对。',
    ),
    'Could a misspelling run without an error?',
    '拼错的名字也可能运行成功吗？',
    'Yes, if that name already has a value. Restarting with a clean session can expose this mistake.',
    '可能。那个名字如果恰好有值，程序就能跑。重新开一个干净的会话能帮你发现问题。',
  ),
  numpy: r(
    c(
      'temps = [10, 15, 20, 25, 30]',
      'Start with five measurements in a Python list.',
      '把五次测量结果放进 Python 列表。',
    ),
    c(
      'len(temps * 3)  # 15',
      'For a list, * 3 repeats the whole sequence three times.',
      '对列表来说，* 3 会把整个序列重复三遍。',
    ),
    c(
      'np.array(temps) * 3\n# [30, 45, 60, 75, 90]',
      'With NumPy imported as np, each number is tripled and keeps its position.',
      '用 np 作为 NumPy 的名字。转成数组后，按原来的位置逐项乘三。',
    ),
    'What is the second entry in each result?',
    '两种结果的第二项各是多少？',
    'The repeated list still has 15 there. The array has 45. The same symbol acts on two different types.',
    '重复后的列表第二项还是 15，数组第二项是 45。相同符号遇到不同类型，操作也不同。',
  ),
  'functions-graphs': r(
    x(
      'x=2,\\quad 3x=6,\\quad 2x+1=5',
      'Compare heights at the same horizontal coordinate.',
      '先固定同一个横坐标，再比高度。',
    ),
    x('2^2=4<5<6', 'At 2, the square sits below both lines.', '在 2 处，平方曲线低于两条直线。'),
    x(
      '4^2=16>12>9',
      'At 4, the square is above both lines. Each answer depends on the chosen input.',
      '换到 4，平方曲线超过两条直线。高低取决于输入。',
    ),
    'Where do the square and 3x tie besides zero?',
    '除了 0，平方曲线和 3x 在哪里一样高？',
    'At 3. Both give 9. Factoring x² − 3x as x(x − 3) finds both crossings.',
    '在 3 处，都等于 9。把 x² − 3x 写成 x(x − 3)，就能找到两个交点。',
  ),
  slope: r(
    x(
      '\\Delta x=1,\\quad\\Delta y=3',
      'Take one step right. Rising three gives a slope of three.',
      '向右走一格，上升三格，斜率就是三。',
    ),
    x(
      'm=\\Delta y/\\Delta x=0/1=0',
      'With no rise, a horizontal line has slope zero.',
      '没有升降时，水平线的斜率为零。',
    ),
    x(
      'y=10-3x,\\quad y(1)=7',
      'This line falls by three but is still above zero after one step.',
      '这条直线每步下降三格，走一步后依然高于零。',
    ),
    'If the slope stays −3 for two steps to the right, how far does the line fall?',
    '斜率一直是 −3，向右走两格会下降多少？',
    'Six units. Multiply the horizontal distance by −3 to get the change −6.',
    '下降六格。水平距离乘以 −3，得到变化量 −6。',
  ),
  derivatives: r(
    x(
      '\\frac{4^2-3^2}{4-3}=7',
      'A full step includes some steeper ground farther up the curve.',
      '走一整步，还会经过曲线上更陡的一段。',
    ),
    x(
      '\\frac{(3+h)^2-9}{h}=6+h',
      'Expand the square and cancel h while the step is nonzero.',
      '展开平方项。只要步长 h 非零，就能约去 h。',
    ),
    x(
      '\\lim_{h\\to0}(6+h)=6',
      'At a step of 0.01 the slope is 6.01. Closing the gap gives the slope at 3.',
      '步长 0.01 时斜率为 6.01。间隔趋近于零，就得到 3 处的斜率。',
    ),
    'Why not put zero into the original fraction?',
    '为什么不能直接把零代入原分式？',
    'That would give 0 ÷ 0. First simplify at nonzero steps, then take the limit.',
    '会得到 0 ÷ 0。先在步长非零时化简，再取极限。',
  ),
  'chain-rule': r(
    x('2\\times3=6', 'Two more degrees give six more cups.', '气温升两度，多卖六杯。'),
    x(
      '6\\times6=36',
      'At six dollars per cup those six cups bring in 36 dollars.',
      '每杯六美元，这六杯带来 36 美元。',
    ),
    x(
      '\\frac{\\$}{\\mathrm{cup}}\\cdot\\frac{\\mathrm{cup}}{^{\\circ}\\mathrm C}=\\frac{\\$}{^{\\circ}\\mathrm C}',
      'The cup units cancel. Revenue grows by 18 dollars per degree under these fixed rates.',
      '杯这个单位约掉了。在这两个固定比率下，每升一度，收入多 18 美元。',
    ),
    'If the price halves, how much extra revenue comes from the same two degrees?',
    '单价减半，同样升两度能多收多少钱？',
    '18 dollars. The number of extra cups stays six. Each now brings in three dollars.',
    '18 美元。多卖的仍是六杯，现在每杯三美元。',
  ),
  'many-knobs': r(
    x(
      'f(2,1)=2^2+1^2=5',
      'Think of the two numbers as coordinates on a hill. The result is your height.',
      '把两个数当作山坡上的坐标，计算结果就是高度。',
    ),
    x(
      '\\nabla f=(2x,2y)=(4,2)',
      'Measure the uphill tendency along each axis separately.',
      '沿两个坐标轴分别测量上升的快慢。',
    ),
    x(
      '(2,1)-0.1(4,2)=(1.6,0.8)',
      'Move a tenth of the way against the arrow. Squaring and adding gives a lower height of 3.2.',
      '沿箭头反向走十分之一。再平方相加，高度降到 3.2。',
    ),
    'What if you add the same update instead?',
    '如果改为加上同样的更新量呢？',
    'You reach (2.4, 1.2). The height is 7.2, which is uphill.',
    '会走到 (2.4, 1.2)，高度变成 7.2，走上坡了。',
  ),
  vectors: r(
    x(
      'u=(2,3),\\quad v=(4,1)',
      'Read the first coordinate as sweetness and the second as sourness.',
      '第一项读作甜度，第二项读作酸度。',
    ),
    x('u_1+v_1=2+4=6', 'Move six units along the sweetness axis.', '沿甜度轴一共走六格。'),
    x(
      'u+v=(6,3+1)=(6,4)',
      'Add the sourness in its own slot. These are teaching units.',
      '酸度在自己那一格里相加。这些单位只用来演示。',
    ),
    'What is the average of the two vectors?',
    '这两个向量的平均值是多少？',
    'Divide each coordinate of (6, 4) by two. The midpoint is (3, 2).',
    '把 (6, 4) 的每个坐标都除以二，中点是 (3, 2)。',
  ),
  'dot-product': r(
    x(
      'w=(5,1)',
      'This customer gives one unit of sweetness five times the weight of one unit of sourness.',
      '对这位顾客来说，一格甜度的分量是一格酸度的五倍。',
    ),
    x(
      '(2,3)\\cdot w=10+3=13',
      'Lemonade earns ten points for sweetness and three for sourness.',
      '柠檬水的甜度得十分，酸度得三分。',
    ),
    x(
      '(4,1)\\cdot w=20+1=21',
      'Cola wins by eight under these preferences.',
      '按这组偏好，可乐多得八分。',
    ),
    'Swap the weights to (1, 5). Who wins?',
    '把权重换成 (1, 5)，谁得分更高？',
    'Lemonade wins 17 to 9. Same drinks, different priorities.',
    '柠檬水以 17 比 9 胜出。饮料没变，偏好变了。',
  ),
  matrices: r(
    x(
      'r_B=\\begin{bmatrix}1&4\\end{bmatrix}',
      'Read across customer B’s row. It lists two priorities.',
      '横着读顾客 B 这一行，得到两项偏好。',
    ),
    x(
      'c=\\begin{bmatrix}2\\\\3\\end{bmatrix}',
      'Read down the lemonade column in the same flavour order.',
      '沿柠檬水这一列往下读，味道的顺序要和刚才一致。',
    ),
    x(
      'r_Bc=1\\cdot2+4\\cdot3=14',
      'Two matched products collapse into one score. Keep the row and move to another column to score another drink.',
      '两项分别相乘再相加，得到一个分数。固定行，换一列，就能给另一种饮料打分。',
    ),
    'What score does B give cola with column (4, 1)?',
    '可乐的列是 (4, 1)，顾客 B 给几分？',
    '1 × 4 + 4 × 1 = 8. The customer row stays fixed.',
    '1 × 4 + 4 × 1 = 8。顾客所在的行不变。',
  ),
  'exp-log': r(
    x(
      'e^2\\approx7.389056',
      'Exponentiation turns the number 2 into a positive value.',
      '对 2 取指数，得到一个正数。',
    ),
    x(
      '\\ln(e^2)=2',
      'The natural log asks which power of e produced that value.',
      '自然对数问的是，e 的多少次方能得到这个值。',
    ),
    x(
      '\\ln(7.4)\\approx2.00148',
      'Rounding before the return trip changes the number going into the log.',
      '中途先四舍五入，对数接到的数就变了。',
    ),
    'Can a real input make exp return exactly zero?',
    '输入一个实数，指数函数能恰好返回零吗？',
    'Mathematically no. A computer can round a very tiny result to zero when it runs out of range.',
    '数学上不能。计算机的表示范围有限，极小的结果可能被舍入为零。',
  ),
  probability: r(
    x(
      'p=5/10=1/2',
      'Replace the ball and mix. Every draw starts with the same ten balls.',
      '放回球再摇匀。每次抽之前都是原来的十个球。',
    ),
    x(
      '7/10=0.7',
      'Suppose seven of ten draws are red. That is a result of this run.',
      '假设十次里七次抽到红球。这个比例描述刚才这轮。',
    ),
    x(
      '7/11\\approx0.636',
      'One more draw of another colour shifts the fraction. With 1,000 draws, one ball has much less influence.',
      '再抽一次别的颜色，比例就变了。抽到一千次时，一个球的影响就小得多。',
    ),
    'After three reds in a row, what is the chance of red next?',
    '连续三次红球后，下次抽到红球的概率是多少？',
    'Still one half under independent draws with replacement. Past reds do not use up the red balls.',
    '放回并独立抽取时仍是二分之一。之前的红球没有被消耗掉。',
  ),
  'fit-a-line': r(
    x(
      'y=2x+10',
      'A slope of two means each extra degree adds two cups. The 10 shifts the whole line up.',
      '斜率为二，每升一度多两杯。加十把整条线向上移。',
    ),
    x(
      '2\\cdot20+10=50',
      'At twenty degrees, ten of the fifty cups come from that shift.',
      '在二十度时，五十杯里有十杯来自这次平移。',
    ),
    x(
      '2\\cdot20+0=40',
      'Remove the shift. This guess falls by ten, just like every other guess.',
      '去掉平移。这次预测和其他每次预测一样，都少十杯。',
    ),
    'What happens at zero degrees before and after the change?',
    '在零度时，改动前后各预测多少杯？',
    'The prediction goes from 10 to 0. That is where you can read the intercept directly.',
    '预测从 10 杯变成 0 杯。在横坐标为零的地方可以直接读出截距。',
  ),
  loss: r(
    x(
      'e=\\hat y-y=2',
      'Subtract actual sales from the forecast. A positive error means we guessed too high.',
      '预测销量减实际销量。误差为正，说明猜高了。',
    ),
    x(
      'e^2=2^2=4',
      'Squaring treats misses of +2 and −2 alike. Picture a square of side two.',
      '误差为 +2 和 −2，平方之后贡献相同。想象一个边长为二的正方形。',
    ),
    x(
      '(2e)^2=4e^2=16',
      'Double both sides of that square. Its area grows fourfold.',
      '正方形的长和宽都翻倍，面积就变成四倍。',
    ),
    'Two misses are 2 and 4. What is their mean squared error?',
    '两次误差分别是 2 和 4，均方误差是多少？',
    '(4 + 16) ÷ 2 = 10. Averaging first and squaring would give 9 and answer a different question.',
    '(4 + 16) ÷ 2 = 10。先求平均再平方会得到 9，两种顺序算的是不同的量。',
  ),
  'gradient-descent': r(
    x(
      "w=0,\\quad L'(0)=-2714",
      'On these sales, increasing the weight a little from zero lowers the mean squared error.',
      '对这组销量，从零稍微增大权重会让均方误差变小。',
    ),
    x(
      '0-0.001(-2714)=2.714',
      'Subtract a small multiple of the slope. The two minus signs send the weight right.',
      '减去斜率的一小部分。两个负号相抵，权重向右走。',
    ),
    x(
      '0-0.003(-2714)=8.142',
      'A larger step in the same direction jumps over the bottom near 3.016.',
      '同一个方向走大步，越过了约在 3.016 的最低点。',
    ),
    'Why recompute the slope before the second step?',
    '第二步前为什么要重算斜率？',
    'It is local. After crossing the bottom the slope has the opposite sign. Reusing the old slope would keep walking away.',
    '斜率描述当前位置。越过最低点后它会变号，沿用旧斜率会越走越远。',
  ),
  'yes-or-no': r(
    x(
      'p=\\frac1{1+e^0}=0.5',
      'A score of zero gives the returning customer a probability of one half.',
      '分数为零时，顾客会回来的概率是二分之一。',
    ),
    x('1-p=0.5', 'The other outcome gets the remaining half.', '另一半概率留给没有回来的情况。'),
    x(
      '-\\ln(0.5)\\approx0.693',
      'Choose the probability of what actually happened. Either observation costs the same here.',
      '取实际发生的结果所对应的概率。在这里，两种结果损失相同。',
    ),
    'If p rises to 0.9 but the customer stays away, what goes into the log?',
    '假如 p 升到 0.9，顾客却没回来，对哪个数取对数？',
    'Use 1 − p = 0.1. The loss is about 2.303. A confident miss is expensive.',
    '用 1 − p = 0.1。损失约 2.303。越有把握却猜错，代价越高。',
  ),
  softmax: r(
    x(
      's=(2,1,0),\\quad w_i=\\frac{e^{s_i}}{\\sum_j e^{s_j}}',
      'Turn each score into a positive number. Divide by their total so the shares add to one.',
      '把每个分数变成正数，再除以总和，各项占比之和就是一。',
    ),
    x(
      'w_1=\\frac{1}{1+e^{-1}+e^{-2}}\\approx0.665',
      'Divide top and bottom by the largest exponential. The gaps to the leader are now easy to see.',
      '分子分母同除以最大的指数项。现在一眼就能看出各项离第一名差多少。',
    ),
    x(
      '\\frac{e^{s_i+1}}{\\sum_j e^{s_j+1}}=\\frac{e\\,e^{s_i}}{e\\sum_j e^{s_j}}=w_i',
      'Add one to every score. The same multiplier cancels, keeping all three shares fixed.',
      '每一项都加一。分子分母的新因子相消，三项占比保持不变。',
    ),
    'What if only the first score rises by one?',
    '如果只有第一项加一呢？',
    'Its share grows to about 0.844. Only its exponential gets the extra multiplier. The gaps have widened.',
    '第一项占比升到约 0.844。只有它的指数项乘上了新的因子，分差扩大了。',
  ),
  overfitting: r(
    x(
      'p(x)=a_0+a_1 x',
      'A line has two adjustable coefficients. A bend needs more freedom.',
      '直线有两个可调系数。要弯曲就得增加自由度。',
    ),
    x(
      'p(x)=\\sum_{j=0}^6 a_j x^j',
      'A degree of at most six gives seven coefficients. Seven distinct training inputs can each be matched exactly.',
      '最高六次的多项式有七个系数，可以穿过横坐标各异的七个训练点。',
    ),
    x(
      'E_{\\rm train}=0\\;\\not\\Rightarrow\\;E_{\\rm new}=0',
      'Training dots tell us what happens at those seven locations. Check the gaps on fresh days.',
      '训练点只告诉我们七处的情况。拿新一天的数据看看空隙里的表现。',
    ),
    'You repeatedly pick the degree using the same fresh days. Can those days still give a clean final test?',
    '用同一批新数据反复挑选次数，还能用它们做干净的最终测试吗？',
    'They have become validation data. Keep a separate test set that stays unseen until the choice is fixed.',
    '它们已经成了验证数据。另留一份测试集，选择定下来以后再用。',
  ),
  neuron: r(
    x(
      'z=3t+10s+1',
      'The temperature t and the weekend flag s each have a weight. The last 1 is a fixed offset.',
      '气温 t 和周末标记 s 各有一个权重。最后的 1 是固定偏置。',
    ),
    x(
      '3\\cdot28+10\\cdot0+1=85',
      'On a weekday the weekend term contributes zero.',
      '工作日的周末项贡献为零。',
    ),
    x(
      '3\\cdot28+10\\cdot1+1=95',
      'On a weekend only the middle term changes.',
      '换成周末，只有中间那项变了。',
    ),
    'At 29 degrees on a weekend, how many cups does the rule predict?',
    '周末 29 度时，规则会预测多少杯？',
    '98 cups. The extra degree adds three while the weekend term stays at ten.',
    '98 杯。多一度加三杯，周末项保持十杯。',
  ),
  activation: r(
    x(
      'R(u)=\\max(0,u)',
      'A ReLU passes a positive number through and clips a negative one to zero.',
      'ReLU 让正数直接通过，把负数压到零。',
    ),
    x(
      'R(2-1)-2R(2-3)=1',
      'At 2 only the first ramp is rising.',
      '输入为 2 时，只有第一段斜坡在上升。',
    ),
    x(
      'R(4-1)-2R(4-3)=3-2=1',
      'Past 3 the second ramp subtracts two for each extra unit while the first adds one.',
      '超过 3 后，每多一个单位，第二段减二，第一段加一。',
    ),
    'Where is the peak, and how high is it?',
    '最高点在哪里，有多高？',
    'At 3 the output reaches 2. The slope changes from +1 to −1 there.',
    '输入为 3 时，输出达到 2。这里的斜率由 +1 变为 −1。',
  ),
  layers: r(
    x(
      '(0,1),(1,0)\\mapsto1',
      'The lamp lights only when the two switches disagree.',
      '只有两个开关不同，灯才亮。',
    ),
    x(
      'h_1=\\max(0,a-b),\\quad h_2=\\max(0,b-a)',
      'Make two detectors. One responds when the left input is larger and one when the right is larger.',
      '做两个检测器，一个看左边是否更大，一个看右边是否更大。',
    ),
    x(
      'h_1+h_2=|a-b|',
      'For binary inputs, adding the detectors gives exactly the desired light. This is one possible construction.',
      '输入只有零和一时，把这两个检测结果相加，就得到了灯的开关。这是一种实现方式。',
    ),
    'What happens at (1, 1)?',
    '输入 (1, 1) 会怎样？',
    'Both differences are zero. The lamp stays off even though both switches are on.',
    '两个差都是零。两个开关都打开，灯却不亮。',
  ),
  backprop: r(
    x(
      '\\hat y=2w_1w_2=24,\\quad y=20',
      'Set the two weights to 3 and 4. The prediction is four too high.',
      '两个权重取 3 和 4。预测比目标高四。',
    ),
    x(
      'L=(\\hat y-20)^2,\\quad\\frac{\\partial L}{\\partial\\hat y}=8',
      'Start at the loss. Twice the miss gives the slope with respect to the prediction.',
      '从损失出发。误差的两倍就是损失相对预测值的斜率。',
    ),
    x(
      '\\nabla_w L=8(2w_2,2w_1)=(64,48)',
      'Follow both routes backwards. The prediction changes eight units per unit of the first weight and six per unit of the second.',
      '沿两条路径反推。第一个权重每变一个单位，预测变八个单位。第二个对应六个单位。',
    ),
    'If you lower only the second weight by 0.5, what is the new squared loss?',
    '只把第二个权重降低 0.5，新的平方损失是多少？',
    '2 × 3 × 3.5 = 21. The miss is one, so the loss is one. A gradient describes a local rate. Recompute after a finite step.',
    '2 × 3 × 3.5 = 21。误差是一，平方后还是一。梯度描述局部变化率，走完有限的一步要重算。',
  ),
  'training-loop': r(
    x(
      'z=w_1x_1+w_2x_2+b',
      'One hidden unit first reduces each point to one score along a single direction.',
      '一个隐藏单元先沿一个方向把每个点压成一个分数。',
    ),
    x(
      'h_i=\\max(0,z_i)',
      'Several units can each choose a different direction and turn on in different regions.',
      '多个单元可以选不同方向，在不同区域激活。',
    ),
    x(
      '\\text{accuracy}=120/120=1',
      'If all 120 training dots are correct, training accuracy is 100%. The spaces between dots are still untested.',
      '假如 120 个训练点全部分对，训练准确率就是 100%。点与点之间依旧没测过。',
    ),
    'How would you compare two networks that fit all training dots?',
    '两个网络都分对了所有训练点，怎样比较它们？',
    'Use the same fresh labelled dots for both. Look near the boundaries, where two fitted surfaces can disagree.',
    '给它们同一批带标签的新点。尤其留意边界附近，两种分法可能在那里产生分歧。',
  ),
  images: r(
    x(
      '6-3+1=4',
      'A 3-wide filter fits four starting positions across a width of six at stride one with no padding.',
      '宽度为六，核宽为三。步幅一、不补边时，一行可从四个位置开始。',
    ),
    x(
      '4\\times4=16',
      'There are four starting rows too. Each of the sixteen outputs reads its own patch.',
      '竖直方向也有四个起点。十六个输出各看一个小块。',
    ),
    x(
      '\\Delta y=k_{ij}\\Delta x',
      'In a given patch a pixel change is multiplied by the filter coefficient above it. A zero coefficient blocks that change.',
      '在某个小块内，像素变化要乘上压在它上面的滤波器系数。系数是零，影响就传不过去。',
    ),
    'Can changing the top-left pixel change all sixteen outputs?',
    '改左上角的像素，会影响所有十六个输出吗？',
    'Only the first patch contains that pixel. Even that output stays fixed if its top-left coefficient is zero.',
    '只有第一个小块包含这个像素。要是左上角系数为零，连这个输出也不变。',
  ),
  sequences: r(
    x(
      'h_t=0.5h_{t-1}+x_t',
      'Keep half of the old memory, then add the new input. Start at zero.',
      '保留旧记忆的一半，再加上新输入。初始记忆为零。',
    ),
    x(
      '1\\to0.5\\to0.25\\to0.125',
      'Feed a 1 and then three zeros. Each zero leaves the old signal half as large.',
      '输入 1，再输入三个零。每个零都把原来的信号减半。',
    ),
    x(
      '0\\to0\\to0\\to1',
      'Move the 1 to the end. It has no time to fade.',
      '把 1 移到末尾。它还来不及衰减。',
    ),
    'After [0, 1, 0, 0], what remains?',
    '输入 [0, 1, 0, 0]，最后还剩多少？',
    '0.25. Two steps come after the 1, so halve it twice.',
    '0.25。1 后面有两步，减半两次。',
  ),
  'next-word': r(
    x(
      'N(\\mathrm{cat})=2,\\quad N(\\mathrm{mat})=1',
      'Count the words immediately after “the”. The first sample favours cat.',
      '只数紧跟在 the 后的词。第一段文本里 cat 更多。',
    ),
    x(
      'N(\\mathrm{mat})=1+2=3',
      'Append “the mat the mat”. Both new pairs add to the same count.',
      '追加 the mat the mat。两个新词对都增加 mat 的次数。',
    ),
    x(
      'P(\\mathrm{mat}\\mid\\mathrm{the})=3/5',
      'Three of five observed pairs now point to mat. A random draw can still pick cat.',
      '五对中有三对指向 mat。随机抽一次仍可能得到 cat。',
    ),
    'Append “the cat” once more. Which word leads?',
    '再加一组 the cat，哪个词领先？',
    'They tie at three each. The model now gives each a half share.',
    '各三次，打平了。现在两个词各占一半。',
  ),
  tokens: r(
    c(
      'l o w   ·   l o w e r   ·   l o w e s t',
      'Start with one piece per letter. Look for the same neighbouring pair across words.',
      '从单个字母开始，在几个词里找相同的相邻字母对。',
    ),
    c(
      'lo w   ·   lo w e r   ·   lo w e s t',
      'After the first merge, lo acts as one piece.',
      '第一次合并后，lo 算作一块。',
    ),
    c(
      'low   ·   low e r   ·   low e s t',
      'Join lo and w. The same single token now appears in every word.',
      '把 lo 和 w 连起来。三个单词都含有同一块 low。',
    ),
    'How many pieces make up “lowest” after those two merges?',
    '两次合并后，lowest 有几块？',
    'Four pieces remain, low, e, s and t. A token can span several letters.',
    '还剩四块，分别是 low、e、s、t。一个词元可以包含好几个字母。',
  ),
  embeddings: r(
    x(
      'u=(4,1),\\quad v=(4,2)',
      'Look up the two vectors for cat and dog. Each word gets a point with two coordinates.',
      '查出 cat 和 dog 的两个向量。每个词对应一个带两个坐标的点。',
    ),
    x(
      'u\\cdot v=4\\cdot4+1\\cdot2=18',
      'The matching first coordinates contribute sixteen of the eighteen points.',
      '第一对坐标的乘积就贡献了十八分里的十六分。',
    ),
    x(
      'u\\cdot(2v)=36',
      'Double the second vector’s length without turning it. The score doubles too.',
      '只把第二个向量拉长一倍，方向不动。分数也翻倍。',
    ),
    'Which comparison removes this length effect for nonzero vectors?',
    '非零向量用哪种比较能去掉这个长度影响？',
    'Divide the dot product by both lengths. This gives cosine similarity, which stays fixed under positive rescaling.',
    '把点积除以两个向量长度的乘积，得到余弦相似度。正比例缩放时它保持不变。',
  ),
  attention: r(
    x(
      's=(a,a,a)\\Rightarrow w=(1/3,1/3,1/3)',
      'Three equal scores mean three equal weights after softmax, whatever the common score a is.',
      '三个分数相同，经过 softmax 后权重就相同。共同的分数 a 取多少都一样。',
    ),
    x(
      'v_1+v_2+v_3=(1,0)+(0,1)+(1,1)',
      'The weights decide how much to take. The values supply the two numbers to mix.',
      '权重决定各取多少，值向量提供要混合的两个数。',
    ),
    x(
      'o=(2,2)/3=(2/3,2/3)',
      'Average one coordinate at a time. This vector is what reaches “it”.',
      '每个坐标单独求平均。得到的向量就是传给 it 的信息。',
    ),
    'Keep all scores fixed. Add 3 to the first coordinate of just one value. How does the result move?',
    '不动分数，只给一个值向量的第一项加 3。输出怎么变？',
    'Only the first output coordinate grows, by 3 × ⅓ = 1. The scores did not use those values.',
    '只有输出的第一项增加 3 × ⅓ = 1。计算分数时没用到这些值。',
  ),
  qkv: r(
    x(
      'q=(1,2),\\quad qK^\\top=(1+2,1+4)=(3,5)',
      'The cat query meets keys (1, 1) and (1, 2). Multiply matching coordinates and add. Each score belongs to one key.',
      'cat 的查询依次遇到键 (1, 1) 和 (1, 2)。对应分量相乘再相加，每个键得到一个分数。',
    ),
    x(
      'w_2=\\frac{1}{1+e^{(3-5)/\\sqrt2}}\\approx0.80443',
      'Divide by the square root of the key width, then use softmax. Dividing both exponentials by the larger one leaves this two-key shortcut.',
      '先除以键向量维数的平方根，再做 softmax。分子分母同除以较大的指数项，两个键时就能写成这样。',
    ),
    x(
      'o=(1-w_2)(2,0)+w_2(1,3)\\approx(1.196,2.413)',
      'Bring the weight back to the value in the same row. The second value supplies the entire second coordinate.',
      '把权重交给同一行的值。输出第二项全部来自第二行的值。',
    ),
    'Change just the last 3 in the values to 0. Does the second key still win?',
    '只把值向量末尾的 3 改成 0。第二个键还会胜出吗？',
    'Yes. Q and K still give it about 80.4%. The new output is about (1.196, 0). This isolates the role of V.',
    '会。Q 和 K 仍给它约 80.4% 的权重。新输出约为 (1.196, 0)。这就单独看到了 V 的作用。',
  ),
  'no-peeking': r(
    c(
      'the   cat   sat   down',
      'At cat the training target is the next word, sat. The full sentence sits in memory during training.',
      '读到 cat 时，训练目标是下一个词 sat。训练时内存里有完整句子。',
    ),
    x(
      's_{\\rm cat}=(a,b,-\\infty,-\\infty)',
      'Before softmax, block the two positions to the right. Leave the current word visible.',
      '在 softmax 前挡住右边两个位置，当前位置仍可见。',
    ),
    x(
      '\\exp(-\\infty)=0,\\quad w=(p,1-p,0,0)',
      'The blocked columns receive zero weight. The two visible columns share all the weight.',
      '被挡住的列权重为零。全部权重由可见的两列来分。',
    ),
    'Could you replace the blocked scores with zero before softmax?',
    '能把被挡住的分数设为零再做 softmax 吗？',
    'That would leak information. exp(0) = 1, so the hidden positions would still get positive weight.',
    '这样会泄露信息。exp(0) = 1，被挡住的位置仍会得到正权重。',
  ),
  'transformer-block': r(
    x(
      'X\\in\\mathbb R^{3\\times4}',
      'Start with three tokens, each carrying four numbers. Follow one row all the way through.',
      '三个词元，每个带四个数。选一行，从头跟到尾。',
    ),
    x(
      'H=X+\\Delta_{\\rm attn}',
      'Attention can gather from other visible rows. Its projected update must have the same shape for this addition.',
      '注意力可以从其他可见行取信息。为了逐项相加，投影后的更新量要与输入同形。',
    ),
    x(
      'Y=H+\\Delta_{\\rm FFN}\\in\\mathbb R^{3\\times4}',
      'The small feed-forward network processes each row separately. These equations show the additions, leaving normalization inside the updates in this example.',
      '小型前馈网络逐行处理。这里画出两次相加，把这个例子中的归一化等细节放进更新量里。',
    ),
    'If the last update is all zeros, what reaches the next block?',
    '最后一次更新全为零，下一块会收到什么？',
    'It receives H through the direct addition path. Information can pass through unchanged.',
    '沿直接相加的路径收到 H。信息可以原样传下去。',
  ),
  sampling: r(
    x(
      's=(2,1,0),\\quad z=s/T',
      'Divide scores by a positive temperature before softmax. Compare the rarest choice with the most likely one.',
      '做 softmax 前，先用正温度除分数。比较最少见和最常见的选择。',
    ),
    x(
      'T=0.5:\\quad p_3/p_1=e^{-4}\\approx0.018',
      'A gap of four gives the last choice less than two percent of the first choice’s probability.',
      '分差为四时，末项的概率还不到首项概率的百分之二。',
    ),
    x(
      'T=2:\\quad p_3/p_1=e^{-1}\\approx0.368',
      'The gap shrinks to one. This is a ratio of two probabilities. All three choices still share the full total.',
      '分差缩小到一。这里算的是两个概率的比值，全部概率仍由三项共同分配。',
    ),
    'Does raising a positive temperature alone change which score ranks first?',
    '只调高正温度，第一名会换吗？',
    'No. Division by the same positive number preserves order. Sampling can still choose a different token.',
    '不会。除以同一个正数保持顺序，但随机抽样仍可能抽到其他词元。',
  ),
  'train-tiny-gpt': r(
    x(
      '7.622-4.392=3.230',
      'In this training record the held-out loss falls by 3.230 between updates 1 and 1,001.',
      '这份训练记录里，从第 1 次更新到第 1,001 次，留出文本的损失降低了 3.230。',
    ),
    x(
      '4.392-3.841=0.551',
      'From update 1,001 to 14,000 we see a smaller additional drop over many more updates.',
      '从第 1,001 次到第 14,000 次，更新次数更多，额外下降的幅度反而小了。',
    ),
    x(
      '\\frac{3.230}{7.622-3.841}\\approx85.4\\%',
      'The first interval accounts for most of the observed drop. This compares three checkpoints of one run.',
      '前一段占观察到的总降幅的大部分。这里比较的是一次训练中的三个检查点。',
    ),
    'Can we predict exactly how much another model will improve by step 1,001?',
    '能据此准确预测另一个模型到第 1,001 步会进步多少吗？',
    'No. Model size, data, optimization and the evaluation set can change the curve. Measure the new run on its own held-out data.',
    '不能。规模、数据、优化方式和评测集都会影响曲线。要用新实验自己的留出数据来测。',
  ),
  'chat-assistant': r(
    c(
      'user → assistant',
      'Keep the user question fixed across the three scripted replies. A plausible next line in a document could simply be another question.',
      '看三条预写回复时，先固定用户问题。一篇文档接下来完全可能又是一道题。',
    ),
    c(
      'question → worked answer',
      'Examples of conversations show how a reply in the assistant role relates to a request.',
      '对话示例展示了助手角色的回复怎样回应请求。',
    ),
    c(
      'reply A ↔ reply B',
      'Preference data can compare possible replies. A preferred style alone cannot establish that a statement is true.',
      '偏好数据可以比较候选回复。更受欢迎的说法依旧需要核实真假。',
    ),
    'What evidence would tell you whether a training change actually helped?',
    '什么证据能判断一次训练改动有没有效果？',
    'Compare the models on the same unseen prompts with explicit criteria and independent checks of correctness. These scripted replies illustrate the idea only.',
    '让两个模型回答相同的未见问题，按明确标准比较，并独立核查正确性。这里的预写回复只作说明。',
  ),
  'using-llms': r(
    x(
      '3\\cdot5=15',
      'In the toy search the hours page receives 15 points. A score chooses a passage to read.',
      '在小搜索示例里，营业时间页得到 15 分。分数帮我们挑出一段值得读的文字。',
    ),
    c(
      'Saturday → weekend → 22:00',
      'Find the exact schedule entry and check that Saturday falls under its heading.',
      '找到具体的时间表条目，确认星期六属于这一栏。',
    ),
    c(
      'claim ↔ passage ↔ date',
      'The passage supports 22:00 for a normal Saturday. For a particular visit, check the effective date and any holiday exception.',
      '这段话支持普通周六 22:00 关门。若要实际前往，还得核对生效日期和节假日例外。',
    ),
    'The highest-ranked page only lists weekdays. Can you infer Saturday’s hours?',
    '排名最高的页面只写了工作日。能推出周六的时间吗？',
    'No. Retrieve a weekend schedule or say the available passage leaves the question open.',
    '不能。继续找周末时间表，或者明确说明手头的文字回答不了这个问题。',
  ),
  limits: r(
    x(
      '\\bar x=(32+43+62+74+91)/5=60.4',
      'Some claims can be checked directly. Sum the five recorded sales and divide by five.',
      '有些说法可以直接核算。把五笔销量相加，再除以五。',
    ),
    c(
      '[32, 43, 62, 74, 91][2]  # 62',
      'Other claims can be tested by running a tiny piece of code. This list uses zero-based positions.',
      '有些说法跑一小段代码就能检验。列表的位置从零开始数。',
    ),
    x(
      '\\text{rate}=\\frac{\\text{successes}}{\\text{trials}}',
      'A claimed success rate needs the original test, the definition of success and the number of trials.',
      '判断一个成功率，需要找到原始测试、成功的定义和试验次数。',
    ),
    'Two reports both say 90%. What if one tested ten examples and the other a thousand?',
    '两份报告都写 90%，一份只测十例，一份测一千例，有什么区别？',
    'One could mean 9/10 and the other 900/1,000. Check sampling uncertainty and whether the tasks and populations match before comparing them.',
    '可能分别是 9/10 和 900/1,000。比较前要核对抽样不确定性、任务和样本人群是否可比。',
  ),
};
