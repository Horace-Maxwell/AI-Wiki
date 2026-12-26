import type { Bilingual } from '../lib/types';

type Sample = { args: unknown[]; want: unknown; why: Bilingual };
export type Repair = {
  id: string;
  name: string;
  title: Bilingual;
  task: Bilingual;
  topic: string;
  lesson: string;
  starter: string;
  proposal: string;
  solution: string;
  clue: Bilingual;
  reason: Bilingual;
  tests: Sample[];
};
const text = (en: string, zh: string) => ({ en, zh });
const check = (args: unknown[], want: unknown, en: string, zh: string): Sample => ({
  args,
  want,
  why: text(en, zh),
});
export const repairs: Repair[] = [
  {
    id: 'mean',
    topic: 'mean-squared-error',
    lesson: 'loss',
    name: 'mse',
    title: text('Keep the errors from canceling', '别让误差互相抵消'),
    task: text(
      'Return the mean of the squared prediction errors. Inputs are equally long, nonempty lists of numbers. A perfect prediction scores zero.',
      '返回预测误差的平方的平均数。输入是两个等长、非空的数字列表。全部猜对时得 0。',
    ),
    starter: `def mse(actual, predicted):
    errors = [a - p for a, p in zip(actual, predicted)]
    return sum(errors) / len(errors)`,
    proposal: `def mse(actual, predicted):
    errors = [a - p for a, p in zip(actual, predicted)]
    return (sum(errors) / len(errors)) ** 2`,
    solution: `def mse(actual, predicted):
    squares = [(a - p)**2 for a, p in zip(actual, predicted)]
    return sum(squares) / len(squares)`,
    clue: text(
      'Try a prediction one too high and another one too low. When should you square each error?',
      '一个多猜 1，另一个少猜 1。想想应该在哪一步平方。',
    ),
    reason: text(
      'The suggested patch squares the average. Opposite errors have already canceled by then. Squaring each difference first makes both count.',
      '建议的补丁先求平均，再平方。正负误差在求平均时就抵消了。先逐项平方，两次错误才能都算进去。',
    ),
    tests: [
      check([[2], [2]], 0, 'A perfect prediction.', '完全猜对。'),
      check(
        [
          [4, 4],
          [3, 5],
        ],
        1,
        'Two misses of size one.',
        '两次各差 1。',
      ),
      check(
        [
          [4, 8],
          [1, 4],
        ],
        12.5,
        'Average the numbers 9 and 16.',
        '对 9 和 16 求平均。',
      ),
      check(
        [
          [-1, 0, 1],
          [1, 0, -1],
        ],
        8 / 3,
        'The middle term still belongs in the denominator.',
        '中间那一项仍要计入分母。',
      ),
    ],
  },
  {
    id: 'dot',
    topic: 'inner-products',
    lesson: 'dot-product',
    name: 'dot',
    title: text('Catch a silent shape bug', '揪出悄悄消失的维度'),
    task: text(
      'Return the sum of matching products. If the lengths differ return None. Two empty lists have dot product zero.',
      '把对应位置的乘积相加。长度不同就返回 None。两个空列表的点积为 0。',
    ),
    starter: `def dot(a, b):
    return sum(x*y for x, y in zip(a, b))`,
    proposal: `def dot(a, b):
    if len(a) > len(b):
        return None
    return sum(x*y for x, y in zip(a, b))`,
    solution: `def dot(a, b):
    if len(a) != len(b):
        return None
    return sum(x*y for x, y in zip(a, b))`,
    clue: text(
      'Swap the two input lists. A shape check should give the same verdict either way.',
      '交换两个列表。无论谁在前，长度检查的结论都应该一样。',
    ),
    reason: text(
      'zip stops at the shorter list. Testing only one direction still accepts an extra entry in b. Compare the lengths before pairing.',
      'zip 在短列表结束时就停。只检查一个方向会放过 b 多出来的项。先比较长度，再把两列配对。',
    ),
    tests: [
      check(
        [
          [1, 2],
          [3, 4],
        ],
        11,
        '1×3 + 2×4.',
        '1×3 + 2×4。',
      ),
      check([[5, 6], [2]], null, 'A is longer.', 'A 较长。'),
      check([[2], [5, 6]], null, 'B is longer.', 'B 较长。'),
      check([[], []], 0, 'The empty sum is zero.', '空和为零。'),
      check(
        [
          [-1, 3],
          [2, -2],
        ],
        -8,
        'Preserve the sign.',
        '保留符号。',
      ),
    ],
  },
  {
    id: 'split',
    topic: 'data-leakage',
    lesson: 'overfitting',
    name: 'center',
    title: text('Keep tomorrow out of training', '训练时别偷看明天'),
    task: text(
      'Subtract the training mean from every value in both lists. Return [train_result, validation_result]. The training list is never empty. Leave both inputs unchanged.',
      '用训练集的均值给两组数做中心化。返回 [训练结果, 验证结果]。训练集非空，两个原列表都不能改动。',
    ),
    starter: `def center(train, validation):
    all_rows = train + validation
    mean = sum(all_rows) / len(all_rows)
    return [[x - mean for x in rows] for rows in (train, validation)]`,
    proposal: `def center(train, validation):
    def subtract(rows):
        return [x - sum(rows)/len(rows) for x in rows]
    return [subtract(train), subtract(validation)]`,
    solution: `def center(train, validation):
    mean = sum(train) / len(train)
    return [[x - mean for x in rows] for rows in (train, validation)]`,
    clue: text(
      'Keep training fixed and give validation a single very large value. That value should stay large after centering.',
      '固定训练集，验证集只给一个很大的数。中心化后它应该仍然很大。',
    ),
    reason: text(
      'Fit the preprocessing rule once on training data. Refitting on validation hides a distribution shift and uses information unavailable at training time.',
      '只在训练集上估计一次预处理参数。验证集另算均值会掩盖分布变化，还用上了训练时看不到的信息。',
    ),
    tests: [
      check([[1, 3], [2]], [[-1, 1], [0]], 'Both sets have the same mean.', '两组均值相同。'),
      check([[1, 3], [102]], [[-1, 1], [100]], 'Move only the validation point.', '只移动验证点。'),
      check([[4], []], [[0], []], 'An empty validation set is valid.', '允许验证集为空。'),
      check(
        [
          [-2, 0, 2],
          [-3, 3, 6],
        ],
        [
          [-2, 0, 2],
          [-3, 3, 6],
        ],
        'Training mean is zero.',
        '训练均值为零。',
      ),
    ],
  },
  {
    id: 'gradient',
    topic: 'chain-rule',
    lesson: 'chain-rule',
    name: 'slope',
    title: text('Recover a missing gradient path', '找回漏掉的梯度路径'),
    task: text(
      'Let u = w × x and L = u² + 3u. Return the derivative of L with respect to w. x stays fixed.',
      '令 u = w × x，L = u² + 3u。固定 x，返回 L 对 w 的导数。',
    ),
    starter: `def slope(w, x):
    u = w * x
    return 2 * u * x`,
    proposal: `def slope(w, x):
    u = w * x
    return 2 * u * x + 3`,
    solution: `def slope(w, x):
    u = w * x
    return (2*u + 3) * x`,
    clue: text(
      'When x is zero, can a change to w reach either term of the loss?',
      '当 x 为零，改变 w 还能影响损失的任一项吗？',
    ),
    reason: text(
      'Both paths pass through u. The slopes 2u and 3 add there. The sum then travels through u = wx with multiplier x.',
      '两条路都经过 u。在这里先把 2u 和 3 相加，再让总和沿 u = wx 这一步乘以 x。',
    ),
    tests: [
      check([1, 1], 5, 'A unit input can hide the missing factor.', '输入为 1 会掩盖遗漏的因子。'),
      check([2, 3], 45, 'Both terms depend on x.', '两项都依赖 x。'),
      check([4, 0], 0, 'No path remains when x is zero.', 'x 为 0 时两条路都不传递变化。'),
      check([0.5, -2], -2, 'Negative inputs can reverse the sign.', '负输入可能反转符号。'),
    ],
  },
  {
    id: 'stable',
    topic: 'softmax',
    lesson: 'softmax',
    name: 'softmax',
    title: text('Keep large scores finite', '让大分数也能算出概率'),
    task: text(
      'Convert a nonempty list of finite scores into probabilities proportional to their exponentials. Preserve their order. Use plain Python and math.',
      '给一组非空的有限分数，按指数值的比例返回概率列表，顺序不变。用 Python 和 math 就够了。',
    ),
    starter: `import math
def softmax(scores):
    e = [math.exp(x) for x in scores]
    return [v / sum(e) for v in e]`,
    proposal: `import math
def softmax(scores):
    e = [math.exp(min(700, x)) for x in scores]
    return [v / sum(e) for v in e]`,
    solution: `import math
def softmax(scores):
    top = max(scores)
    e = [math.exp(x-top) for x in scores]
    total = sum(e)
    return [v / total for v in e]`,
    clue: text(
      'Subtract the same number from every score. What happens to the common factor in the numerator and denominator?',
      '所有分数都减去同一个数。分子分母里共同出现的因子会怎样？',
    ),
    reason: text(
      'Subtracting the maximum leaves relative scores intact and the largest exponential is 1. Clipping collapses distinct scores and misses underflow on large negatives.',
      '减去最大值能保留相对差异，最大指数值变成 1。截断会合并不同的大分数，也解决不了极小负数的下溢。',
    ),
    tests: [
      check([[0, 0]], [0.5, 0.5], 'Equal scores split the mass.', '等分时各占一半。'),
      check(
        [[1000, 1001]],
        [0.26894142137, 0.73105857863],
        'Large positives differ by one.',
        '两个大正数差 1。',
      ),
      check(
        [[-1001, -1000]],
        [0.26894142137, 0.73105857863],
        'The same gap with negative scores.',
        '换成负数，差值不变。',
      ),
      check([[9]], [1], 'One possible outcome.', '只有一种结果。'),
      check(
        [[2, 1, 0]],
        [0.66524095577, 0.24472847105, 0.09003057317],
        'A three-way comparison.',
        '比较三个分数。',
      ),
    ],
  },
  {
    id: 'mask',
    topic: 'causal-masking',
    lesson: 'no-peeking',
    name: 'attend',
    title: text('Stop a future token leaking in', '挡住未来词元'),
    task: text(
      'Return attention probabilities for a single row at zero-based position i. Allow positions 0 through i. Return a full-length list with zeros to the right.',
      '给出从零开始的第 i 行的注意力概率。允许读取 0 到 i。返回原长度的列表，右侧填零。',
    ),
    starter: `import math
def attend(scores, i):
    e = [math.exp(x) for x in scores]
    return [v/sum(e) if j <= i else 0 for j, v in enumerate(e)]`,
    proposal: `import math
def attend(scores, i):
    allowed = scores[:i]
    e = [math.exp(x) for x in allowed]
    return [v/sum(e) for v in e] + [0]*(len(scores)-len(e))`,
    solution: `import math
def attend(scores, i):
    visible = scores[:i+1]
    top = max(visible)
    e = [math.exp(x-top) for x in visible]
    total = sum(e)
    return [v/total for v in e] + [0]*(len(scores)-len(e))`,
    clue: text(
      'Change only a future score to 1,000. No visible weight should change. At i = 0 one key must stay visible.',
      '只把未来一个分数改成 1000。任何可见权重都不应变化。i = 0 时仍要有一个键可读。',
    ),
    reason: text(
      'Mask before normalization. A Python slice stops before its upper bound, so position i needs the slice ending at i+1.',
      '先遮住未来，再做归一化。Python 的切片不含右端点，要保留 i 就得写到 i+1。',
    ),
    tests: [
      check(
        [[0, 0, 0], 2],
        [1 / 3, 1 / 3, 1 / 3],
        'The final row sees everything.',
        '最后一行都能读。',
      ),
      check([[0, 0, 0], 0], [1, 0, 0], 'The first row sees itself.', '第一行只能看自己。'),
      check(
        [[1, 1, 1000], 1],
        [0.5, 0.5, 0],
        'A future score cannot affect the denominator.',
        '未来分数不能进入分母。',
      ),
      check(
        [[1, 2, 3], 1],
        [0.26894142137, 0.73105857863, 0],
        'The two visible shares sum to one.',
        '可见的两个比例之和为 1。',
      ),
    ],
  },
  {
    id: 'next',
    topic: 'next-token-prediction',
    lesson: 'next-word',
    name: 'pairs',
    title: text('Shift a batch without crossing lines', '移动标签时别跨句'),
    task: text(
      'Return every adjacent pair of token IDs as two-element lists, in reading order. Each row is a separate document. Do not add boundary tokens.',
      '按阅读顺序返回每对相邻的词元编号，每对用一个二元列表表示。每行是一篇独立文档，不添加边界标记。',
    ),
    starter: `def pairs(rows):
    flat = [x for row in rows for x in row]
    return [[a, b] for a, b in zip(flat, flat[1:])]`,
    proposal: `def pairs(rows):
    return [[a, b] for row in rows
            for a, b in zip(row, row[1:]) if a != b]`,
    solution: `def pairs(rows):
    return [[a, b] for row in rows
            for a, b in zip(row, row[1:])]`,
    clue: text(
      'Use a row containing the same ID twice. An adjacent repeat can be a real target.',
      '让一行只包含两个相同的编号。重复词元也可以是真实目标。',
    ),
    reason: text(
      'Build the shifted pairs separately inside each row. Flattening too early predicts across documents. Removing equal IDs discards genuine repeats.',
      '每行单独错开一位再配对。先摊平会跨文档预测，删除相同编号会丢掉真实的重复。',
    ),
    tests: [
      check(
        [[[1, 2, 3]]],
        [
          [1, 2],
          [2, 3],
        ],
        'One input row.',
        '单行输入。',
      ),
      check(
        [
          [
            [1, 2],
            [3, 4],
          ],
        ],
        [
          [1, 2],
          [3, 4],
        ],
        '2 must never point to 3.',
        '2 不能指向 3。',
      ),
      check([[[5, 5], [], [6]]], [[5, 5]], 'Keep the repeated token pair.', '保留重复词元对。'),
      check([[]], [], 'No documents means no pairs.', '没有文档就没有词元对。'),
    ],
  },
  {
    id: 'ranking',
    topic: 'retrieval-metrics',
    lesson: 'using-llms',
    name: 'recall',
    title: text('Audit a search score', '检查检索得分'),
    task: text(
      'Return recall at k. Count distinct relevant IDs among the first k results and divide by all distinct relevant IDs. Define a score of zero when none are relevant. k is nonnegative.',
      '返回 recall@k。前 k 条里命中的不同相关编号数，除以全部不同相关编号数。没有相关编号时记为 0。k 非负。',
    ),
    starter: `def recall(results, relevant, k):
    hits = sum(x in relevant for x in results[:k])
    return hits / len(relevant)`,
    proposal: `def recall(results, relevant, k):
    unique = list(dict.fromkeys(results))
    return len(set(unique[:k]) & set(relevant)) / max(1, len(relevant))`,
    solution: `def recall(results, relevant, k):
    wanted = set(relevant)
    if not wanted:
        return 0
    return len(set(results[:k]) & wanted) / len(wanted)`,
    clue: text(
      'Three results are A, A, B. How many distinct documents are inside the first two slots?',
      '结果依次为 A、A、B。前两个位置实际有几篇不同的文档？',
    ),
    reason: text(
      'Cut off at k first. Deduplicating the whole list before slicing silently moves lower-ranked items into view. Deduplicate the relevant set as well.',
      '先截到 k。整列去重后再切，会让排名更低的文档偷偷补位。相关文档清单也要去重。',
    ),
    tests: [
      check(
        [[2, 1, 3], [2, 3], 2],
        0.5,
        'One of two relevant documents.',
        '两篇相关文档里找到一篇。',
      ),
      check(
        [[1, 1, 2], [1, 2], 2],
        0.5,
        'Duplicate hits occupy real slots.',
        '重复项也占排名位置。',
      ),
      check(
        [[1, 2], [1, 1, 2], 2],
        1,
        'Repeated labels cannot raise the denominator.',
        '重复标签不能扩大分母。',
      ),
      check([[3, 1], [], 2], 0, 'No relevant items.', '没有相关文档。'),
      check([[1], [1], 0], 0, 'A zero cutoff shows no results.', '截断到零时看不到结果。'),
    ],
  },
];
