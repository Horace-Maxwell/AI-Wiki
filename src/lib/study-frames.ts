import type { ExperimentId } from '../data/experiments';
import type { Locale } from './types';
import { formatBytes, formatNumber } from './kv-lab';
import {
  flags,
  edgeSignal,
  mixedRate,
  questionValue,
  smallNetwork,
  walkSlope,
} from './question-math';

export const round = (n: number, digits = 3) =>
  String(Number(n.toFixed(digits))).replace(/^-/, '−');
export const percent = (x: number) =>
  x > 0 && x < 0.001 ? '<0.1%' : x < 1 && x > 0.999 ? '>99.9%' : round(100 * x, 1) + '%';
export const items = [2, 3, 5, 4, 6];
export const totals = items.reduce((a, x) => [...a, a.at(-1)! + x], [0]);
export const firstExamples = [
  'loop',
  'matrix',
  'base',
  'tree',
  'overshoot',
  'network',
  'edge',
  'attention',
  'sample',
  'cache',
  'reward',
  'confound',
] as const;
export type Example = (typeof firstExamples)[number];
export function isExample(id: ExperimentId): id is Example {
  return (firstExamples as readonly string[]).includes(id);
}
export type Four<T> = [T, T, T, T];
export type StudyFrames = {
  title: string;
  labels: Four<string>;
  steps: Four<string>;
  result: string;
  verify: string;
};
export const isGridValue = (value: number, min: number, max: number, step: number) =>
  Number.isFinite(value) &&
  value >= min &&
  value <= max &&
  Math.abs((value - min) / step - Math.round((value - min) / step)) < 1e-7;

export const attentionWords = ['the', 'cat', 'sat', 'here'];
export const sampleWords = ['away', 'back', 'right', 'left'];
export const distribution = (id: 'attention' | 'sample', n: number) => {
  const scores = id === 'attention' ? [0, n, 0.5, 1] : [2, 1, 0.5, 0];
  const scaled = scores.map((x) => (id === 'attention' ? x : x / n));
  const maximum = Math.max(...scaled);
  const exp = scaled.map((x) => Math.exp(x - maximum));
  const denominator = exp.reduce((a, b) => a + b, 0);
  const probabilities = questionValue(id, n);
  const words = id === 'attention' ? attentionWords : sampleWords;
  const winners = words.filter((_, i) => scaled[i] === maximum);
  return { scores, scaled, maximum, exp, denominator, probabilities, words, winners };
};

/** Every caption uses the current slider. The result stays visible even before playback. */
export function studyFrames(id: Example, n: number, locale: Locale): StudyFrames {
  const zh = locale === 'zh';
  const t = (en: string, cn: string) => (zh ? cn : en);
  const name = (en: Four<string>, cn: Four<string>) => (zh ? cn : en);
  const r = round;
  switch (id) {
    case 'network': {
      const {
        hidden: [h],
        logit,
        p,
        gradient,
        loss,
      } = smallNetwork(n);
      const relu =
        n === -0.1
          ? t(
              'At the ReLU corner the derivative is undefined. This code uses 0.',
              'ReLU 正好在拐点，导数不存在。这里的代码取 0。',
            )
          : n < -0.1
            ? t(
                'The first ReLU is closed. This path sends zero gradient back.',
                '第一个 ReLU 已关闭，沿这条路传回的梯度为零。',
              )
            : t('A small increase in w lowers the loss.', '把 w 往上调一点，损失会下降。');
      return {
        title: t('Trace the network', '追踪网络里的信号'),
        labels: name(
          ['Inputs', 'Hidden', 'Output', 'Gradient'],
          ['输入', '隐藏层', '输出', '梯度'],
        ),
        result: t(
          `Prediction ${r(p)}, target 1. Loss ${r(loss, 5)}, slope ${r(gradient, 4)}. ${relu}`,
          `预测 ${r(p)}，目标 1。损失 ${r(loss, 5)}，对 w 的斜率 ${r(gradient, 4)}。${relu}`,
        ),
        steps: name(
          [
            `Start with 1 and 0.5. Only the gold input weight w = ${r(n)} can move. Watch which hidden value changes.`,
            `Multiply, add, then replace negatives with zero. The top unit gives max(0, ${r(n)} × 1 + 0.2 × 0.5) = ${r(h!)}.`,
            `The weighted sum is 1.1 × ${r(h!)} − 0.7 × 0 + 0.9 × 0.9 = ${r(logit)}. The sigmoid turns it into ${r(p)}. Half the squared error is ${r(loss, 5)}.`,
            `Follow the gold path backwards. (p − 1) × p × (1 − p) × 1.1 × ${h! > 0 ? 1 : 0} × 1 = ${r(gradient, 4)}. The last two factors are the ReLU slope and the input.`,
          ],
          [
            `从 1 和 0.5 开始。只允许调节金色的输入权重 w = ${r(n)}。看看哪个隐藏值会变。`,
            `先乘再加，把负数截成零。最上面的单元给出 max(0, ${r(n)} × 1 + 0.2 × 0.5) = ${r(h!)}。`,
            `加权和为 1.1 × ${r(h!)} − 0.7 × 0 + 0.9 × 0.9 = ${r(logit)}。经过 sigmoid 得 ${r(p)}。误差平方的一半为 ${r(loss, 5)}。`,
            `沿金色路径往回走。(p − 1) × p × (1 − p) × 1.1 × ${h! > 0 ? 1 : 0} × 1 = ${r(gradient, 4)}。最后两项是 ReLU 的斜率和输入。`,
          ],
        ),
        verify: t(
          'Move w from 0.8 to 0.85. Watch the prediction and loss change in opposite directions. Then try −0.1 and −0.2. Why does the prediction stop changing?',
          '把 w 从 0.8 调到 0.85，看预测和损失如何反向变化。再试 −0.1 和 −0.2，预测怎么不变了？',
        ),
      };
    }
    case 'loop': {
      const total = totals[n]!,
        before = totals[Math.max(0, n - 1)]!;
      return {
        title: t('Follow the running total', '盯住累加器'),
        labels: name(['List', 'Read', 'Add', 'Keep'], ['列表', '读取', '相加', '保留']),
        result: t(
          `After ${n} ${n === 1 ? 'turn' : 'turns'}, total = ${items.slice(0, n).join(' + ') || 0} = ${total}.`,
          `走完 ${n} 轮，total = ${items.slice(0, n).join(' + ') || 0} = ${total}。`,
        ),
        steps: name(
          [
            `The list stays [2, 3, 5, 4, 6]. The slice items[:${n}] takes the first ${n} items. Start the total at zero.`,
            n
              ? `On turn ${n}, read items[${n - 1}] = ${items[n - 1]}. The first position is numbered zero.`
              : 'The slice is empty. Python skips the loop body entirely.',
            n
              ? `Use the old total before storing the new one. ${before} + ${items[n - 1]} = ${total}.`
              : 'No addition happens, so total stays at 0.',
            n === 5
              ? 'All five items have been added once. The last print is 20.'
              : `Keep ${total}. One more turn would add ${items[n]}, reaching ${totals[n + 1]}.`,
          ],
          [
            `列表仍是 [2, 3, 5, 4, 6]。切片 items[:${n}] 只取前 ${n} 项。累计值从零开始。`,
            n
              ? `第 ${n} 轮读到 items[${n - 1}] = ${items[n - 1]}。第一个位置的编号是零。`
              : '切片为空，Python 直接跳过循环体。',
            n
              ? `先用旧值相加，再把新值存回去。${before} + ${items[n - 1]} = ${total}。`
              : '没有执行加法，total 仍然是 0。',
            n === 5
              ? '五个数各加了一次，最后打印 20。'
              : `保留 ${total}。多走一轮，就加上 ${items[n]}，得到 ${totals[n + 1]}。`,
          ],
        ),
        verify: t(
          'Move the slider back to zero. Predict each total out loud before you move one step right.',
          '把滑块移回零。每向右移一步，先说出接下来的累计值。',
        ),
      };
    }
    case 'matrix': {
      const x = r(1 + n);
      return {
        title: t('Shear a square', '把正方形推斜'),
        labels: name(['Point', 'Row 1', 'Row 2', 'Result'], ['起点', '第一行', '第二行', '结果']),
        result: t(
          `The point (1, 1) lands at (${x}, 1). Every point on the horizontal axis stays put.`,
          `点 (1, 1) 落在 (${x}, 1)。横轴上的点都留在原位。`,
        ),
        steps: name(
          [
            'Follow the top-right corner of the unit square. Its horizontal and vertical coordinates are both 1.',
            `First row [1, ${r(n)}]. Multiply matching entries and add. The new x is 1 × 1 + (${r(n)}) × 1 = ${x}.`,
            'Second row [0, 1]. The new height is 0 × 1 + 1 × 1 = 1.',
            `The upper edge slides by ${r(n)}. The base and height stay 1, so the area stays 1 too.`,
          ],
          [
            '追踪单位正方形的右上角。它的横纵坐标都是 1。',
            `第一行 [1, ${r(n)}] 与坐标逐项相乘再相加。新横坐标是 1 × 1 + (${r(n)}) × 1 = ${x}。`,
            '第二行 [0, 1] 给出新高度 0 × 1 + 1 × 1 = 1。',
            `上边平移 ${r(n)}。底和高仍然是 1，所以面积也是 1。`,
          ],
        ),
        verify: t(
          'Try −1 and then 1. Which corner crosses the vertical axis? What if the starting height were 2?',
          '先试 −1，再试 1。哪个角会经过纵轴？起始高度换成 2 会怎样？',
        ),
      };
    }
    case 'base': {
      const { tp, fp, posterior } = flags(n);
      const matches = 10 * n;
      return {
        title: t('Count the flags', '数清标记的文件'),
        labels: name(['Files', 'Hits', 'False flags', 'Share'], ['文件', '命中', '误报', '占比']),
        result: t(
          `Of ${tp + fp} flags, ${tp} are real matches. That makes ${percent(posterior)} of the flagged files.`,
          `共标记 ${tp + fp} 份文件，真正匹配的有 ${tp} 份，占标记文件的 ${percent(posterior)}。`,
        ),
        steps: name(
          [
            `Among 1,000 files, ${n}% match. That gives ${matches} matches and ${1000 - matches} other files.`,
            `The filter catches 90% of the matches. 0.9 × ${matches} = ${tp} true flags.`,
            `It also flags 10% of the other files. 0.1 × ${1000 - matches} = ${fp} false flags.`,
            `Now count only the flags. ${tp} ÷ (${tp} + ${fp}) = ${percent(posterior)}. The denominator has changed.`,
          ],
          [
            `1,000 份文件中 ${n}% 匹配。分成 ${matches} 份匹配和 ${1000 - matches} 份其他文件。`,
            `筛选器能抓住匹配文件的 90%。0.9 × ${matches} = ${tp} 份命中。`,
            `其他文件也有 10% 被标记。0.1 × ${1000 - matches} = ${fp} 份误报。`,
            `现在只看标记的文件。${tp} ÷ (${tp} + ${fp}) = ${percent(posterior)}。注意分母换了。`,
          ],
        ),
        verify: t(
          'Find the base rate where true and false flags tie. Keep the filter fixed and change only the mix of files.',
          '保持筛选器不变，只改文件构成。找到命中和误报一样多时的匹配率。',
        ),
      };
    }
    case 'tree': {
      const cups = n < 20 ? 40 : 80;
      return {
        title: t('Follow one decision', '沿着条件走一遍'),
        labels: name(['Input', 'Test', 'Branch', 'Stock'], ['输入', '判断', '分支', '备货']),
        result: t(
          `At ${n}°C the stand stocks ${cups} cups. Exactly 20°C goes to the 80-cup branch.`,
          `今天 ${n}°C，备 ${cups} 杯。恰好 20°C 时走备 80 杯的分支。`,
        ),
        steps: name(
          [
            `This tiny model uses just one measurement, today’s temperature of ${n}°C.`,
            `The test is strictly below 20°C. In Python, ${n} < 20 is ${n < 20 ? 'True' : 'False'}.`,
            n < 20
              ? 'Follow the Yes branch. The other leaf is never evaluated.'
              : 'Follow the No branch. This includes equality.',
            `Read ${cups} from the leaf. Move within this branch and the output stays fixed.`,
          ],
          [
            `这个小模型只看一个测量值，今天的气温 ${n}°C。`,
            `条件是严格小于 20°C。在 Python 中，${n} < 20 的结果是 ${n < 20 ? 'True' : 'False'}。`,
            n < 20 ? '走“是”的分支，不用计算另一个叶子。' : '走“否”的分支，等号也归这边。',
            `在叶子上读到 ${cups}。只要没换分支，结果就不变。`,
          ],
        ),
        verify: t(
          'Try 19, 20 and 21. In the Python example change < to <= and rerun the same three cases.',
          '试 19、20 和 21。再把 Python 里的 < 改为 <=，重跑这三个数。',
        ),
      };
    }
    case 'overshoot': {
      const path = walkSlope(n, 3);
      const q = r(1 - 2 * n);
      const why =
        n === 0
          ? t('The rate is zero.', '学习率是零。')
          : n === 1
            ? t('The sign flips, but loss stays fixed.', '正负号交替，损失不变。')
            : n > 1
              ? t('Each bounce grows.', '每次弹得更远。')
              : n === 0.5
                ? t('One update lands at zero.', '一步就到零点。')
                : n > 0.5
                  ? t('Each bounce shrinks.', '每次弹回的距离变短。')
                  : t('The steps shrink on the same side.', '在同一侧逐步靠近。');
      return {
        title: t('Step down the loss curve', '沿损失曲线走三步'),
        labels: name(
          ['Start', 'Step 1', 'Step 2', 'Step 3'],
          ['起点', '第一步', '第二步', '第三步'],
        ),
        result: t(
          `After three steps w = ${r(path[3]!)} and loss w² = ${r(path[3]! ** 2, 6)}. ${why}`,
          `走三步后，w = ${r(path[3]!)}，损失 w² = ${r(path[3]! ** 2, 6)}。${why}`,
        ),
        steps: [
          t(
            `At w = −1, the slope of w² is 2w = −2. Each update multiplies w by 1 − 2 × ${n} = ${q}.`,
            `在 w = −1 处，w² 的斜率为 2w = −2。每次更新都把 w 乘以 1 − 2 × ${n} = ${q}。`,
          ),
          ...[1, 2, 3].map((i) =>
            t(
              `Step ${i}. ${r(path[i - 1]!)} × (${q}) = ${r(path[i]!)}. Loss moves from ${r(path[i - 1]! ** 2, 6)} to ${r(path[i]! ** 2, 6)}.`,
              `第 ${i} 步，${r(path[i - 1]!)} × (${q}) = ${r(path[i]!)}。损失从 ${r(path[i - 1]! ** 2, 6)} 变为 ${r(path[i]! ** 2, 6)}。`,
            ),
          ),
        ] as Four<string>,
        verify: t(
          'Try 0.5, 1 and 1.1. Which steps cross the minimum? Which ones increase the loss?',
          '试试 0.5、1 和 1.1。哪些步子越过最低点？哪些还让损失增大？',
        ),
      };
    }

    case 'edge': {
      const { lum, response } = edgeSignal(n);
      const l = lum[n]!,
        right = lum[n + 2]!;
      return {
        title: t('Slide a 3 × 3 filter', '移动 3 × 3 滤波器'),
        labels: name(['Window', 'Left', 'Right', 'Sum'], ['窗口', '左列', '右列', '总和']),
        result: t(
          `Three copies of (${right} − ${l}) give ${response}. ${response ? 'The window straddles the edge.' : 'This patch is uniform.'}`,
          `把 (${right} − ${l}) 加三次得到 ${response}。${response ? '窗口跨过了边缘。' : '这块区域颜色一致。'}`,
        ),
        steps: name(
          [
            `Blue means 1 and pale means 0. The window starts at column ${n} counting from zero. Each row reads [${lum.slice(n, n + 3).join(', ')}].`,
            `Each left-column pixel has weight −1. Together they contribute ${r(-3 * l)}. The center has weight 0.`,
            `Each right-column pixel has weight +1. Together they contribute ${3 * right}.`,
            `Add both contributions. ${r(-3 * l)} + ${3 * right} = ${response}. The response measures a change from left to right.`,
          ],
          [
            `蓝色为 1，浅色为 0。从第 ${n} 列开始框选，列号从零算。每行都是 [${lum.slice(n, n + 3).join(', ')}]。`,
            `左列像素各乘 −1，合计 ${r(-3 * l)}。中间一列权重为 0。`,
            `右列像素各乘 +1，合计 ${3 * right}。`,
            `把两边相加。${r(-3 * l)} + ${3 * right} = ${response}。这个响应反映从左到右的变化。`,
          ],
        ),
        verify: t(
          'Try positions 1 and 2. The middle column changes. Does the response change? Reverse the subtraction in Python and predict the sign.',
          '试位置 1 和 2。中间列变了，响应变了吗？在 Python 里把减法反过来，先猜结果的正负。',
        ),
      };
    }
    case 'attention':
    case 'sample': {
      const {
        scores,
        scaled,
        words,
        maximum,
        exp,
        denominator,
        probabilities: p,
        winners,
      } = distribution(id, n);
      const att = id === 'attention',
        i = att ? 1 : 0;
      const lead = t(
        winners.length === 1
          ? `“${winners[0]}” has the largest share.`
          : '“cat” and “here” tie for first.',
        winners.length === 1 ? `“${winners[0]}”占比最大。` : '“cat”和“here”并列第一。',
      );
      const tiny = (v: number) => (v > 0 && v < 0.0001 ? v.toExponential(2) : r(v, 4));
      const labels = name(
        ['Scores', att ? 'Shift' : 'Scale', 'Exp', 'Shares'],
        ['得分', att ? '平移' : '缩放', '指数', '占比'],
      );
      return {
        title: att
          ? t('Turn scores into attention', '把分数换成注意力')
          : t('Change the odds of an ending', '改变结尾的概率'),
        labels,
        result: t(
          `“${words[i]}” gets ${percent(p[i]!)}. ${lead} ${att ? 'The shares sum to one.' : 'A sample can still pick a different word.'}`,
          `“${words[i]}”占 ${percent(p[i]!)}。${lead}${att ? '所有占比之和为 1。' : '随机抽样仍可能抽到别的词。'}`,
        ),
        steps: name(
          [
            att
              ? `The final word “here” looks back at four positions including itself. Its match scores are [${scores.join(', ')}].`
              : 'The model offers four endings with scores [2, 1, 0.5, 0]. A higher score makes an ending more likely.',
            att
              ? `Subtract the highest score ${r(maximum)} from every score. This keeps the exponentials at or below 1 without changing any share.`
              : `Divide every score by ${n}. The first becomes ${r(scaled[0]!)}. For numerical stability also subtract the maximum, ${r(maximum)}.`,
            `Exponentiate the shifted scores. The weight for “${words[i]}” is ${tiny(exp[i]!)}. Together the weights add up to ${r(denominator, 5)}. Values on screen are rounded.`,
            `Divide each weight by that sum. The share of “${words[i]}” is ${percent(p[i]!)}. ${att ? 'More attention for one word leaves less for the rest.' : 'Warmer settings spread the probability more evenly.'}`,
          ],
          [
            att
              ? `句末的“here”看向含自身在内的四个位置，匹配分为 [${scores.join(', ')}]。`
              : '模型给四个结尾打分 [2, 1, 0.5, 0]。分数越高，抽到它的概率越大。',
            att
              ? `每个分数都减去最大值 ${r(maximum)}。这样指数值不会超过 1，最后的占比保持不变。`
              : `每个分数都除以 ${n}，第一项变成 ${r(scaled[0]!)}。为保证数值稳定，再都减去最大值 ${r(maximum)}。`,
            `对平移后的分数取指数。“${words[i]}”的权重为 ${tiny(exp[i]!)}，全部权重之和为 ${r(denominator, 5)}。屏幕数字做了舍入。`,
            `各项除以总和。“${words[i]}”占 ${percent(p[i]!)}。${att ? '一个词多分一些，其他词就会少一些。' : '温度越高，几个结尾分到的概率越接近。'}`,
          ],
        ),
        verify: att
          ? t(
              'Set the score of “cat” to 1. What else gets the same share? In Python add 5 to every score. The shares stay fixed.',
              '把“cat”的分数设为 1。谁和它占比相等？在 Python 里给每个分数都加 5，占比仍然不变。',
            )
          : t(
              'Try temperatures 0.5 and 2. The probabilities move, but the order stays fixed. What would division by zero do?',
              '试温度 0.5 和 2。概率在变，顺序却不变。如果用零作除数会怎样？',
            ),
      };
    }
    case 'cache': {
      const tokens = formatNumber(2 ** n),
        sizes = questionValue(id, n).map(formatBytes);
      return {
        title: t('Count the cached numbers', '数一数缓存里的数字'),
        labels: name(['Tokens', 'Keys', 'Values', 'Memory'], ['词元', '键', '值', '显存']),
        result: t(
          `For ${tokens} tokens, two KV heads store ${sizes[1]}. Doubling context doubles the payload.`,
          `${tokens} 个词元、两个 KV 头占 ${sizes[1]}。上下文翻倍，这部分数据量也翻倍。`,
        ),
        steps: name(
          [
            `Hold the model at 8 layers with 64 numbers per head. Cache a single sequence of ${tokens} tokens. One tick doubles its length.`,
            'With two KV heads, each token adds 8 × 2 × 64 = 1,024 key numbers across the model.',
            'Each key also needs a value of the same size. Two bytes per number gives 2 × 1,024 × 2 = 4,096 bytes per token.',
            `Multiply by ${tokens}. Eight KV heads need ${sizes[0]}, two need ${sizes[1]} and one needs ${sizes[2]}. This excludes weights and unused allocation.`,
          ],
          [
            `固定模型为 8 层，每个头 64 个数。缓存一条 ${tokens} 词元的序列。滑块每走一格，长度翻倍。`,
            '两个 KV 头时，一个词元在所有层共添 8 × 2 × 64 = 1,024 个键的数字。',
            '每个键还有一样大的值。每个数占两字节，合计每词元 2 × 1,024 × 2 = 4,096 字节。',
            `再乘 ${tokens}。八个 KV 头占 ${sizes[0]}，两个占 ${sizes[1]}，一个占 ${sizes[2]}。这里不计权重和预留的空闲空间。`,
          ],
        ),
        verify: t(
          'Go up two ticks. Compare the new two-head payload with the old eight-head payload. Would this alone predict latency?',
          '向上调两格。把新的双头用量与原来八个头的用量比。仅凭这一点能预测延迟吗？',
        ),
      };
    }
    case 'reward': {
      const v = 8 * n ** 3;
      return {
        title: t('Bring a future reward back to today', '把未来的奖励折算到今天'),
        labels: name(['Prize', '1 step', '2 steps', 'Today'], ['奖励', '退一步', '退两步', '今天']),
        result: t(
          `Waiting three steps for 8 is worth ${r(v)} today, compared with 4 now. ${v > 4 ? 'Waiting wins.' : v < 4 ? 'Take the 4.' : 'The two tie.'}`,
          `现在拿 4 分，或等三步拿相当于今天 ${r(v)} 分的奖励。${v > 4 ? '等待更划算。' : v < 4 ? '现在拿 4 分更划算。' : '两者相同。'}`,
        ),
        steps: [
          t(
            'The later prize is 8, exactly three steps away. Compare both alternatives at the same time.',
            '晚到的奖励为 8 分，正好还差三步。要比较，就把两项都折算到同一时刻。',
          ),
          ...[1, 2, 3].map((i) =>
            t(
              `Move one step back. ${r(8 * n ** (i - 1))} × ${n} = ${r(8 * n ** i)}. ${i === 3 ? 'Compare this with 4 now.' : `${3 - i} more ${i === 1 ? 'steps' : 'step'} to go.`}`,
              `退回一步，${r(8 * n ** (i - 1))} × ${n} = ${r(8 * n ** i)}。${i === 3 ? '现在可以和 4 分比较了。' : `还要退 ${3 - i} 步。`}`,
            ),
          ),
        ] as Four<string>,
        verify: t(
          'Compare discounts 0.75 and 0.8. The tie is where 8γ³ = 4, or γ ≈ 0.794. The slider straddles that threshold.',
          '对照折扣 0.75 和 0.8。8γ³ = 4 时打平，即 γ ≈ 0.794。滑块的两个取值正好跨过临界点。',
        ),
      };
    }
    case 'confound': {
      const { a, b } = mixedRate(n);
      return {
        title: t('Compare like with like', '让两组做同样难的题'),
        labels: name(['Easy', 'Hard', 'Mix', 'Overall'], ['简单题', '难题', '构成', '总分']),
        result: t(
          `A scores ${percent(a)} overall and B scores ${percent(b)}. ${b < a ? 'B has higher rates on each subset but loses overall.' : 'B has higher rates on each subset and overall.'}`,
          `A 总分 ${percent(a)}，B 总分 ${percent(b)}。${b < a ? 'B 分组都赢，总分却输了。' : 'B 在每组和总体都领先。'}`,
        ),
        steps: name(
          [
            'On easy cases B leads 95% to 90%. That is a difference of five percentage points.',
            'On hard cases B leads 55% to 50%, again by five points.',
            `Hard cases make up 40% for A and ${n}% for B. The remaining ${100 - n}% of B’s cases are easy.`,
            `A averages 0.90 × 0.60 + 0.50 × 0.40 = 0.74. B averages 0.95 × ${r(1 - n / 100)} + 0.55 × ${r(n / 100)} = ${r(b)}.`,
          ],
          [
            '简单题里 B 得 95%，A 得 90%，相差五个百分点。',
            '难题里 B 得 55%，A 得 50%，还是相差五个百分点。',
            `A 的难题占 40%，B 占 ${n}%。B 余下的 ${100 - n}% 都是简单题。`,
            `A 的加权平均为 0.90 × 0.60 + 0.50 × 0.40 = 0.74。B 为 0.95 × ${r(1 - n / 100)} + 0.55 × ${r(n / 100)} = ${r(b)}。`,
          ],
        ),
        verify: t(
          'Give both groups 40% hard cases. Would a difference in success rates by itself show what caused it?',
          '把两组难题比例都调成 40%。仅凭成功率之差能判断原因吗？',
        ),
      };
    }
  }
}
