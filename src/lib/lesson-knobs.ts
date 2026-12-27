import { averageMiss, days, guess } from './one-knob';
import {
  backprop,
  bendyFit,
  convolve,
  dots,
  fade,
  makeNet,
  netLoss,
  oneWeight,
  runNet,
  seeded,
  sigmoid,
  softmax,
  trainStep,
  xorNet,
} from './lesson-nets';
import { attend, followers, lossLog, mergePair, mix, pairCounts, qkv } from './lesson-llm';
import { hingeRow, tent } from './net-experiments';
import { updatesAt } from './score-tokens';
import { retrieveShop } from './assistant-examples';
import type { WorkPicture } from './recall';
import type { Locale } from './types';
import { texNumber as num } from './tex-number';

export type Work =
  { kind: 'math'; rule: string; value?: string } | { kind: 'python' | 'dialogue'; code: string };
const tex = String.raw;
// Group related substitutions vertically so the final value stays in view
// at phone widths. Both rows survive in copied TeX and accessible MathML.
const pair = (a: string, b: string) => tex`\begin{gathered}${a}\\${b}\end{gathered}`;
const math = (rule: string, value?: string): Work => ({ kind: 'math', rule, value });
const trace = (code: string): Work => ({ kind: 'python', code });

/** One independent counterfactual per lesson. The lesson text stays fixed
 * when a learner changes this panel. All values are derived, no quiz keys.
 * Only the index along a bounded, public axis can travel with a link. */
export type Variation = {
  handle: string;
  setting: string;
  index: number;
  last: number;
  picture: WorkPicture;
  readout: string;
  work: Work;
};
type Picture = WorkPicture;
const range = (n: number) => Array.from({ length: n }, (_, i) => i);
const labels = (xs: (number | string)[]) => xs.map(String);
const cupCounts = days.map((d) => d.cups);
const flow = (names: string[], values: (number | string)[]): Picture => ({
  type: 'flow',
  names,
  values: labels(values),
});
const slots = (
  names: (number | string)[],
  values: (number | string)[],
  ...active: number[]
): Picture => ({ type: 'slots', labels: labels(names), values: labels(values), active });
const bars = (
  names: string[],
  values: number[],
  limit = Math.max(...values, 1),
  percent = false,
): Picture => ({ type: 'bars', labels: names, values, limit, percent });
const shares = (names: string[], values: number[]) => bars(names, values, 1, true);
const f = (x: number, d = 3) => String(+x.toFixed(d)).replace('-', '−');
const vector = (xs: number[]) => '[' + xs.map((x) => f(x)).join(', ') + ']';
const sentence = 'the cat sat on the mat the cat ran';
const square = (x: number) => x * x;
const prob = (x: number) => f(x * 100, 1) + '%';
const fruit = (x: number) => hingeRow(tent, x, true).sum;
const slope = (
  low: number,
  high: number,
  min: number,
  max: number,
  x: number,
  fn: (u: number) => number,
  m?: number,
  h?: number,
): Picture => ({ type: 'curve', low, high, min, max, x, f: fn, slope: m, secant: h });

export function variation(id: string, locale: Locale, requested?: number): Variation {
  const t = (en: string, zh: string) => (locale === 'zh' ? zh : en);
  const axis = (
    handle: string,
    last: number,
    initial: number,
    run: (i: number) => [string | number, Picture, string, Work],
  ): Variation => {
    const index =
      requested !== undefined &&
      Number.isSafeInteger(requested) &&
      requested >= 0 &&
      requested <= last
        ? requested
        : initial;
    const [setting, picture, readout, work] = run(index);
    return { handle, index, last, setting: String(setting), picture, readout, work };
  };
  const cup = t('cups', '杯'),
    temp = t('Temperature', '气温'),
    pred = t('Forecast', '预测'),
    score = t('Score', '分数');
  const start = t('Start', '起点'),
    end = t('Result', '结果'),
    old = t('Before', '原来'),
    now = t('After', '后来');

  const yes = t('Yes', '是'),
    no = t('No', '否');
  switch (id) {
    case 'what-ai-does':
      return axis(t('Cups per degree', '每度杯数'), 20, 10, (i) => {
        const w = 2 + i / 10;
        const misses = days.map((d) => Math.abs(guess(w, d.temp) - d.cups));
        const avg = f(averageMiss(w), 2);
        return [
          f(w),
          bars(
            days.map((d) => d.temp + '°'),
            misses,
            31,
          ),
          t(
            `Each bar is one day’s absolute miss. The mean is ${avg} cups. At 28° the forecast is ${f(28 * w)}. Matching one day can make another worse.`,
            `每根柱子是一天的绝对误差，平均差 ${avg} 杯。28 度时预测 ${f(28 * w)} 杯。一天猜准了，另一天可能差得更远。`,
          ),
          math(
            tex`\frac{${misses.map((n) => num(n)).join('+')}}{5}=${num(averageMiss(w))}`,
            tex`28\times ${num(w)}=${num(28 * w)}`,
          ),
        ];
      });
    case 'first-code':
      return axis(temp, 12, 8, (i) => {
        const n = 20 + i;
        return [
          n + '°',
          flow([temp, '×', pred], [n, 3, 3 * n]),
          t(
            `Python prints ${3 * n}. Move one degree and the answer moves by three.`,
            `Python 会打印 ${3 * n}。气温每变一度，结果就变三杯。`,
          ),
          trace(`temperature = ${n}\nprint(3 * temperature)  # ${3 * n}`),
        ];
      });
    case 'variables':
      return axis(t('Lines run', '已运行行数'), 5, 3, (i) => {
        const a = [
          'knob = 3',
          'temperature = 20',
          'cups = knob * temperature',
          'print(cups)',
          'temperature = 30',
          'cups = knob * temperature',
        ];
        return [
          i + 1,
          slots(
            ['knob', 'temperature', 'cups'],
            [3, i === 0 ? '—' : i >= 4 ? 30 : 20, i < 2 ? '—' : i === 5 ? 90 : 60],
            [0, 1, 2, 2, 1, 2][i]!,
          ),
          a[i] +
            ' · ' +
            (i < 2
              ? t('A dash means unassigned.', '横线表示尚未赋值。')
              : i === 4
                ? t(
                    'Only temperature changed. The earlier product still holds.',
                    '温度改了，之前的乘积还在。',
                  )
                : i === 3
                  ? t('Print reads 60.', '打印时读到的是 60。')
                  : t('Evaluate the product at this line.', '在这一行重新求乘积。')),
          trace(a.slice(0, i + 1).join('\n')),
        ];
      });
    case 'lists':
      return axis(t('Index', '下标'), 6, 3, (i) => {
        const k = i - 1;
        const v = cupCounts.at(k);
        return [
          k,
          slots(range(5), cupCounts, k === -1 ? 4 : k),
          v === undefined
            ? t(
                'sold[5] raises IndexError. The last item is at position 4.',
                'sold[5] 会触发 IndexError。最后一项在位置 4。',
              )
            : `sold[${k}] = ${v}` +
              (k < 0 ? t(' · −1 reads from the end.', ' · −1 从末尾取值。') : ''),
          trace(`sold = [${cupCounts.join(', ')}]\nprint(sold[${k}])  # ${v ?? 'IndexError'}`),
        ];
      });
    case 'decisions':
      return axis(temp, 6, 3, (i) => {
        const n = i + 22;
        return [
          n + '°',
          slots(
            ['°C', '> 25', '≥ 25'],
            [n, n > 25 ? 'True' : 'False', n >= 25 ? 'True' : 'False'],
            ...(n === 25 ? [1, 2] : [0]),
          ),
          n === 25
            ? t('The equality case separates these two tests.', '恰好相等时，两个判断结果不同。')
            : t(
                'Both comparisons agree here. Try exactly 25.',
                '这次两个条件的结果相同。再试试 25。',
              ),
          trace(
            `t = ${n}\nprint(t > 25)   # ${n > 25 ? 'True' : 'False'}\nprint(t >= 25)  # ${n >= 25 ? 'True' : 'False'}`,
          ),
        ];
      });
    case 'loops':
      return axis(t('Pass', '第几轮'), 5, 0, (i) => {
        const temps = [10, 15, 20, 25, 30, 35];
        return [
          i + 1,
          slots(
            temps.map((x) => 't=' + x),
            temps.map((v, k) => (k <= i ? 3 * v : '—')),
            i,
          ),
          t(
            `Pass ${i + 1} prints ${3 * temps[i]!}. Each completed slot is one printed line.`,
            `第 ${i + 1} 轮打印 ${3 * temps[i]!}。每个填好的格子对应一行输出。`,
          ),
          trace(
            `temps = [${temps.join(', ')}]\nfor t in temps[:${i + 1}]:\n    print(3 * t)\n# ${temps
              .slice(0, i + 1)
              .map((k) => 3 * k)
              .join(', ')}`,
          ),
        ];
      });
    case 'functions':
      return axis(t('First argument', '第一个参数'), 6, 3, (i) => [
        i,
        flow(['knob', '°C', 'return'], [i, 28, 28 * i]),
        `guess(${i}, 28) = ${28 * i}` +
          t(' · The return value is available to the caller.', ' · 调用者可以接着用这个返回值。'),
        trace(`def guess(knob, t):\n    return knob * t\n\nprint(guess(${i}, 28))  # ${28 * i}`),
      ]);
    case 'counting-words':
      return axis(t('Word position', '词的位置'), 8, 0, (i) => {
        const w = sentence.split(' '),
          a = w[i]!,
          b = w[i + 1];
        const count = b ? followers(sentence).get(a)!.get(b)! : 0;
        return [
          i,
          flow(
            [t('Word', '当前词'), t('Next', '下一词'), t('Pair count', '词对次数')],
            [a, b ?? '—', b ? count : '—'],
          ),
          b
            ? t(
                `The count for “${a} ${b}” in this sentence is ${count}. Look for the same pair elsewhere.`,
                `“${a} ${b}” 在这句话里共出现 ${count} 次。换个位置，看看能否再次遇见它。`,
              )
            : t('The final word has no right neighbour.', '最后一个词没有右邻居。'),
          trace(
            `words = "${sentence}".split()\ni = ${i}\nprint(words[i:i + 2])  # ['${w.slice(i, i + 2).join("', '")}']` +
              (b
                ? `\npairs = list(zip(words, words[1:]))\nprint(pairs.count(("${a}", "${b}")))  # ${count}`
                : ''),
          ),
        ];
      });
    case 'errors':
      return axis(t('Spelling', '拼写'), 1, 0, (i) => [
        i ? t('Corrected', '改正') : t('Original', '原样'),
        flow(
          [t('Name', '名字'), t('Lookup', '查找'), end],
          [i ? 'temperature' : 'tempreture', i ? 28 : '?', i ? 84 : 'error'],
        ),
        i
          ? t('Python finds 28 and multiplies by 3.', 'Python 找到 28，再乘三。')
          : t(
              'The name tempreture has no value in this example. Python raises NameError before multiplying.',
              '新会话中没有 tempreture 这个名字，乘法之前就触发 NameError。',
            ),
        trace(
          `temperature = 28\nprint(3 * ${i ? 'temperature' : 'tempreture'})  # ${i ? '84' : 'NameError'}`,
        ),
      ]);
    case 'numpy':
      return axis(t('Multiplier', '倍数'), 4, 3, (i) => {
        const items = days.map((d) => d.temp);
        return [
          i,
          slots(
            items,
            items.map((x) => x * i),
            ...range(5),
          ),
          t(
            `The NumPy array still has 5 values. A Python list repeated ${i} times has ${5 * i} entries.`,
            `NumPy 数组仍有 5 个数。Python 列表重复 ${i} 次后会有 ${5 * i} 项。`,
          ),
          trace(
            `import numpy as np\nt = [${items.join(', ')}]\nprint(len(t * ${i}))  # ${items.length * i}\nprint((np.array(t) * ${i}).tolist())\n# [${items.map((x) => i * x).join(', ')}]`,
          ),
        ];
      });
    case 'functions-graphs':
      return axis('x', 10, 4, (i) => {
        const x = i / 2;
        return [
          x,
          bars(['3x', '2x + 1', 'x²'], [3 * x, 2 * x + 1, x * x], 25),
          t(
            `Read heights at x = ${x}. The square and 3x meet at 0 and 3.`,
            `比较 x = ${x} 时的高度。平方曲线与 3x 在 0 和 3 处相交。`,
          ),
          math(tex`3\cdot ${x}=${3 * x},\quad 2\cdot ${x}+1=${2 * x + 1}`, tex`${x}^2=${x * x}`),
        ];
      });
    case 'slope':
      return axis(t('Slope', '斜率'), 6, 6, (i) => {
        const m = i - 3;
        return [
          m,
          slope(0, 3, 0, 20, 1, (x) => 10 + m * x),
          t(
            `From x = 0 to 1 the height goes from 10 to ${10 + m}. The change is ${f(m)}.`,
            `从 x = 0 走到 1，高度从 10 变到 ${10 + m}，变化量为 ${f(m)}。`,
          ),
          math(tex`y(1)=10+(${m})\cdot 1=${10 + m}`, tex`\frac{${10 + m}-10}{1-0}=${m}`),
        ];
      });
    case 'derivatives':
      return axis(t('Step h', '步长 h'), 4, 1, (i) => {
        const h = [0.01, 0.1, 0.25, 0.5, 1][i]!;
        return [
          h,
          slope(1.5, 4.3, 0, 19, 3, square, 6, h),
          t(
            `The dashed secant has slope ${f(6 + h, 2)}. As h shrinks it approaches the tangent slope 6.`,
            `虚线割线的斜率为 ${f(6 + h, 2)}。步长缩小时，它趋近切线斜率 6。`,
          ),
          math(tex`\frac{(3+${h})^2-3^2}{${h}}=6+${h}`, tex`6+${h}=${num(6 + h)}`),
        ];
      });
    case 'chain-rule':
      return axis(t('Dollars per cup', '每杯美元数'), 8, 5, (i) => [
        i + 1,
        flow(['Δ °C', 'Δ ' + cup, 'Δ $'], [2, 6, 6 * (i + 1)]),
        t(
          `Six extra cups at $${i + 1} each give $${6 * (i + 1)} in extra sales.`,
          `多卖六杯，每杯 ${i + 1} 美元，收入增加 ${6 * (i + 1)} 美元。`,
        ),
        math(tex`\Delta n=3\times 2=6`, tex`\Delta R=${i + 1}\times 6=${6 * (i + 1)}`),
      ]);
    case 'many-knobs':
      return axis(t('Step size', '步长'), 12, 1, (i) => {
        const rate = i / 10,
          a = 2 - 4 * rate,
          b = 1 - 2 * rate,
          val = square(a) + square(b);
        return [
          f(rate),
          bars([old, now], [5, val], 10),
          t(
            `At ${vector([a, b])} the height is ${f(val)}. At step size 0.5 we land at the minimum.`,
            `走到 ${vector([a, b])} 时高度为 ${f(val)}。步长为 0.5 时恰好到达最低点。`,
          ),
          math(
            tex`(2,1)-${rate}(4,2)=(${num(a)},${num(b)})`,
            tex`(${num(a)})^2+(${num(b)})^2=${num(val)}`,
          ),
        ];
      });
    case 'vectors':
      return axis(t('First sweetness', '第一杯的甜度'), 6, 2, (i) => [
        i,
        flow(['u', 'v', 'u + v'], [vector([i, 3]), '[4, 1]', vector([i + 4, 4])]),
        t(
          'The second coordinate stays at four. All the movement is along the first axis.',
          '第二项保持四不变，所有变化都发生在第一条轴上。',
        ),
        math(tex`(${i},3)+(4,1)=(${i}+4,3+1)`, tex`=(${i + 4},4)`),
      ]);
    case 'dot-product':
      return axis(t('Sweet weight', '甜度权重'), 4, 4, (i) => {
        const a = i + 1,
          b = 5 - i;
        return [
          a,
          bars([t('Lemonade', '柠檬水'), t('Cola', '可乐')], [2 * a + 3 * b, 4 * a + b], 21),
          t(
            `Weights ${vector([a, b])} always sum to six. A unit moved to sweetness comes out of sourness.`,
            `权重 ${vector([a, b])} 之和始终为六。甜度多一格，酸度就少一格。`,
          ),
          math(
            tex`2\cdot ${a}+3\cdot ${b}=${2 * a + 3 * b}`,
            tex`4\cdot ${a}+1\cdot ${b}=${4 * a + b}`,
          ),
        ];
      });
    case 'matrices':
      return axis(t('Drink column', '饮料列'), 1, 0, (i) => {
        const v = i ? [4, 1] : [2, 3],
          n = v[0]! + 4 * v[1]!;
        return [
          i ? t('Cola', '可乐') : t('Lemonade', '柠檬水'),
          flow([t('Row', '行'), t('Column', '列'), score], ['[1, 4]', vector(v), n]),
          `1 × ${v[0]} + 4 × ${v[1]} = ${n}`,
          math(
            tex`[1,4]\begin{bmatrix}${v[0]}\\${v[1]}\end{bmatrix}`,
            tex`=1\cdot ${v[0]}+4\cdot ${v[1]}=${n}`,
          ),
        ];
      });
    case 'exp-log':
      return axis(t('Decimal places', '小数位数'), 5, 1, (i) => {
        const exp = Number(Math.exp(2).toFixed(i));
        return [
          i,
          flow(['x', 'exp(x)', 'ln'], [2, exp, f(Math.log(exp), 6)]),
          t(
            `Round exp(2) to ${i} decimal places before taking the natural log. Watch the last few digits.`,
            `把 exp(2) 保留 ${i} 位小数再取自然对数。注意最后几位。`,
          ),
          math(tex`e^2\approx ${exp}`, tex`\ln(${exp})\approx ${num(Math.log(exp))}`),
        ];
      });
    case 'probability':
      return axis(t('Draws', '抽取次数'), 5, 0, (i) => {
        const n = [10, 20, 50, 100, 500, 1000][i]!,
          random = seeded(137);
        const red = range(n).filter(() => random() < 0.5).length;
        return [
          n,
          shares([t('Chance', '概率'), t('Observed', '观测比例')], [0.5, red / n]),
          t(
            `${red} of ${n} draws were red. This simulation reuses a fixed random sequence so each longer run includes the shorter one.`,
            `${n} 次里有 ${red} 次红球。模拟固定了随机序列，较长的一轮包含前面较短的一轮。`,
          ),
          math(
            tex`\hat p=\frac{${red}}{${n}}=${num(red / n)}`,
            tex`\hat p-0.5=${num(red / n - 0.5)}`,
          ),
        ];
      });
    case 'fit-a-line':
      return axis(t('Intercept', '截距'), 20, 10, (i) => [
        i,
        slope(0, 30, 0, 80, 20, (x) => 2 * x + i),
        t(
          `20° gives ${40 + i} cups. A one-degree increase always adds two cups here.`,
          `20 度时预测 ${40 + i} 杯。在这里，升一度总是多两杯。`,
        ),
        math(tex`y(20)=2\cdot 20+${i}=${40 + i}`, tex`y(21)-y(20)=${42 + i}-${40 + i}=2`),
      ]);
    case 'loss':
      return axis(t('First miss', '第一次误差'), 8, 6, (i) => {
        const e = i - 4,
          terms = [e * e, 16];
        return [
          e,
          bars(['e₁²', 'e₂²', t('Mean', '平均')], [terms[0]!, 16, (e * e + 16) / 2], 16),
          t(
            `The second miss stays at 4. The mean squared error is (${e * e} + 16) ÷ 2 = ${(e * e + 16) / 2}.`,
            `第二次误差固定为 4。均方误差是 (${e * e} + 16) ÷ 2 = ${(e * e + 16) / 2}。`,
          ),
          math(
            tex`(${e})^2=${e * e},\quad 4^2=16`,
            tex`L=\frac{${e * e}+16}{2}=${(e * e + 16) / 2}`,
          ),
        ];
      });
    case 'gradient-descent':
      return axis(t('Learning rate', '学习率'), 6, 2, (i) => {
        const a = i * 0.0005,
          w = -a * oneWeight.slope(0);
        return [
          f(a, 4),
          slope(-0.5, 8.5, 0, 14000, w, oneWeight.loss),
          t(
            `Starting at 0, one update lands at ${f(w, 4)}. The new mean squared error is ${f(oneWeight.loss(w), 2)}. The lowest point is near w = 3.016.`,
            `从 0 走一步到 ${f(w, 4)}，新均方误差为 ${f(oneWeight.loss(w), 2)}。最低点约在 w = 3.016。`,
          ),
          math(
            tex`w=0-${a}(-2714)=${num(w)}`,
            tex`L(${num(w)})\approx ${num(oneWeight.loss(w), 4)}`,
          ),
        ];
      });
    case 'yes-or-no':
      return axis(score, 10, 5, (i) => {
        const s = i - 5,
          p = sigmoid(s);
        return [
          s,
          shares([yes, no], [p, 1 - p]),
          t(
            `Loss for a return is ${f(-Math.log(p))}. Loss for no return is ${f(-Math.log1p(-p))}.`,
            `顾客回来时损失 ${f(-Math.log(p))}，没回来时损失 ${f(-Math.log1p(-p))}。`,
          ),
          math(
            tex`p=\frac{1}{1+e^{${-s}}}\approx ${num(p)}`,
            pair(
              tex`-\ln p\approx ${num(-Math.log(p), 4)}`,
              tex`-\ln(1-p)\approx ${num(-Math.log1p(-p), 4)}`,
            ),
          ),
        ];
      });
    case 'softmax':
      return axis(t('Add to every score', '每项都加'), 8, 4, (i) => {
        const a = i - 4,
          s = [a + 2, a + 1, a];
        return [
          a,
          shares(labels(s), softmax(s)),
          t(
            `Scores ${vector(s)} stay one unit apart. Watch the labels change while all three bars keep their heights.`,
            `分数 ${vector(s)} 相邻差值始终是一。标签变了，三根柱子的高度各自保持不变。`,
          ),
          math(
            tex`p_1=\frac{e^{${s[0]}}}{e^{${s[0]}}+e^{${s[1]}}+e^{${s[2]}}}`,
            tex`=\frac{e^2}{e^2+e+1}\approx ${num(softmax(s)[0]!)}`,
          ),
        ];
      });
    case 'overfitting':
      return axis(t('Degree', '次数'), 5, 0, (i) => {
        const { train, test } = bendyFit(i + 1);
        return [
          i + 1,
          bars([t('Training', '训练'), t('Fresh', '新数据')], [train, test], 12),
          t(
            `Mean absolute miss in cups. Known days ${f(train, 2)}, fresh days ${f(test, 2)}. Compare degree 1 with 6.`,
            `平均差多少杯？训练日 ${f(train, 2)}，新日期 ${f(test, 2)}。比较一次和六次曲线。`,
          ),
          math(
            tex`\mathrm{MAE}_{\rm train}=\frac{\sum_{i=1}^{7}|\hat y_i-y_i|}{7}\approx ${num(train, 4)}`,
            tex`\mathrm{MAE}_{\rm test}=\frac{\sum_{i=1}^{6}|\hat y_i-y_i|}{6}\approx ${num(test, 4)}`,
          ),
        ];
      });
    case 'neuron':
      return axis(t('Weekend', '周末'), 1, 0, (i) => [
        i ? yes : no,
        flow(['3 × 28', '10s + 1', pred], [84, 10 * i + 1, 85 + 10 * i]),
        t(
          `Set the weekend flag to ${i}. The ten-cup term contributes ${10 * i}. The final +1 is always there.`,
          `周末标记设为 ${i}，周末项贡献 ${10 * i} 杯。最后加的一杯始终在。`,
        ),
        math(tex`10s+1=10\cdot ${i}+1=${10 * i + 1}`, tex`3\cdot 28+${10 * i + 1}=${85 + 10 * i}`),
      ]);
    case 'activation':
      return axis('x', 12, 6, (i) => {
        const x = i / 2;
        return [
          x,
          slope(0, 6, -1, 2.5, x, fruit),
          t(
            `At ${x}, the two ramps together give ${f(fruit(x))}. Look for the bends at 1 and 3.`,
            `输入 ${x} 时，两段斜坡合计得到 ${f(fruit(x))}。留意 1 和 3 处的折点。`,
          ),
          math(
            tex`\max(0,${x}-1)=${Math.max(0, x - 1)}`,
            tex`${Math.max(0, x - 1)}-2\max(0,${x}-3)=${fruit(x)}`,
          ),
        ];
      });
    case 'layers':
      return axis(t('Switches', '开关'), 3, 1, (i) => {
        const x = i >> 1,
          y = i % 2,
          h1 = Math.max(0, x - y),
          h2 = Math.max(0, y - x);
        const expected = xorNet(x, y).out;
        return [
          vector([x, y]),
          flow(['h₁', 'h₂', 'h₁ + h₂'], [h1, h2, h1 + h2]),
          t(
            `The two difference detectors add to ${h1 + h2}. The lesson uses different hidden units and gives the same output, ${expected}.`,
            `两个差值检测器相加得 ${h1 + h2}。正文的隐藏单元构造不同，输出同样是 ${expected}。`,
          ),
          math(
            tex`h_1=\max(0,${x}-${y})=${h1}`,
            tex`h_2=\max(0,${y}-${x})=${h2},\quad h_1+h_2=${expected}`,
          ),
        ];
      });
    case 'backprop':
      return axis('w₂', 8, 4, (i) => {
        const w2 = 3 + i / 4;
        const g = backprop(2, 3, w2, 20);
        return [
          w2,
          flow([pred, t('Miss', '误差'), t('Loss', '损失')], [g.out, g.out - 20, g.loss]),
          t(
            `With w₁ fixed at 3, the slopes are ∂L/∂w₁ = ${f(g.dW1)} and ∂L/∂w₂ = ${f(g.dW2)}. A negative slope reverses the update direction.`,
            `固定 w₁ = 3，此点的斜率为 ∂L/∂w₁ = ${f(g.dW1)}，∂L/∂w₂ = ${f(g.dW2)}。斜率变负，更新方向随之反转。`,
          ),
          math(
            pair(tex`\hat y=2\cdot 3\cdot ${w2}=${g.out}`, tex`L=(${g.out}-20)^2=${g.loss}`),
            tex`\nabla_w L=${g.dOut}\,(${2 * w2},6)=(${g.dW1},${g.dW2})`,
          ),
        ];
      });
    case 'training-loop':
      return axis(t('Updates', '更新次数'), 10, 1, (i) => {
        const samples = dots('xor'),
          n = i * 20;
        const train = (h: number) => {
          let net = makeNet(h);
          for (let k = 0; k < n; k++) net = trainStep(net, samples, 0.3);
          const hits = samples.filter(
            (d) => Number(runNet(net, d.x, d.y).out >= 0.5) === d.side,
          ).length;
          return { hits, loss: f(netLoss(net, samples)) };
        };
        const a = train(1),
          b = train(8);
        return [
          n,
          bars([t('1 unit', '1 个单元'), t('8 units', '8 个单元')], [a.hits, b.hits], 120),
          t(
            `After ${n} updates, the bars count correct predictions on 120 training points. Loss is ${a.loss} with one unit and ${b.loss} with eight. Both use learning rate 0.3, data seed 7 and weight seed 3. Two runs can get the same count with different confidence.`,
            `更新 ${n} 次后，柱高表示 120 个训练点中答对的个数。用一个单元时损失为 ${a.loss}，用八个时为 ${b.loss}。学习率同为 0.3，数据种子为 7，权重种子为 3。答对的个数相同，给正确答案的概率也可能不同。`,
          ),
          math(
            tex`\mathrm{accuracy}_1(${n})=\frac{${a.hits}}{120}\approx ${num(a.hits / 120, 4)}`,
            tex`\mathrm{accuracy}_8(${n})=\frac{${b.hits}}{120}\approx ${num(b.hits / 120, 4)}`,
          ),
        ];
      });
    case 'images':
      return axis(t('First column', '起始列'), 3, 1, (i) => {
        const a = range(3).map(() => [0, 0, 0, 1, 1, 1].slice(i, i + 3)),
          b = range(3).map(() => [-1, 0, 1]);
        const v = convolve(a, b)[0]![0]!;
        return [
          i,
          { type: 'grid', a, b, accent: i, value: String(v) },
          t(
            `Right column minus left, summed over three rows, gives ${v}. The centre column is multiplied by zero.`,
            `右列减左列，再把三行相加，结果是 ${v}。中间列乘以零。`,
          ),
          math(
            tex`(-1)\cdot ${a[0]![0]}+0\cdot ${a[0]![1]}+1\cdot ${a[0]![2]}=${v / 3}`,
            tex`3\cdot ${v / 3}=${v}`,
          ),
        ];
      });
    case 'sequences':
      return axis(t('First 1 at position', '1 所在位置'), 3, 0, (i) => {
        const xs = range(4).map((j) => Number(i === j)),
          ys = fade(xs, 0.5);
        return [
          i + 1,
          bars(
            xs.map((x, j) => `x${j + 1} = ${x}`),
            ys,
          ),
          t(
            `The bars show memory after each input. Final memory is ${f(ys[3]!)} after ${3 - i} halvings.`,
            `柱高表示每步的记忆。减半 ${3 - i} 次后，最后剩下 ${f(ys[3]!)}。`,
          ),
          math(tex`h_{${i + 1}}=1,\quad h_4=1\cdot(0.5)^{${3 - i}}=${ys[3]}`),
        ];
      });
    case 'next-word':
      return axis(t('Extra “the mat” pairs', '新增 the mat 次数'), 5, 2, (i) => {
        const counts = followers(sentence + ' the mat'.repeat(i)).get('the')!;
        const c = counts.get('cat')!,
          m = counts.get('mat')!;
        return [
          i,
          shares(['cat', 'mat'], [c / (c + m), m / (c + m)]),
          t(
            `After “the”, mat appears ${m} times out of ${c + m}. Its share is ${prob(m / (c + m))}.`,
            `在 the 之后，${c + m} 次里有 ${m} 次是 mat，占 ${prob(m / (c + m))}。`,
          ),
          math(
            tex`P(\mathrm{mat}\mid\mathrm{the})=\frac{${m}}{${c}+${m}}`,
            tex`=\frac{${m}}{${m + c}}\approx ${num(m / (c + m), 4)}`,
          ),
        ];
      });
    case 'tokens':
      return axis(t('Merges', '合并次数'), 3, 2, (i) => {
        const input = ['low', 'lower', 'lowest'];
        let pieces = input.map((w) => w.split(''));
        for (let j = 0; j < i; j++) pieces = mergePair(pieces, pairCounts(pieces)[0]![0]);
        return [
          i,
          bars(
            input,
            pieces.map((p) => p.length),
            6,
          ),
          pieces.map((w) => w.join('·')).join('   /   ') +
            t(
              ' · Bars count remaining pieces. In a tie we choose the first pair seen.',
              '。柱高为剩余块数。平局时选最先遇到的词对。',
            ),
          trace(
            `pieces = ${JSON.stringify(pieces)}\nprint([len(p) for p in pieces])\n# [${pieces.map((p) => p.length).join(', ')}]`,
          ),
        ];
      });
    case 'embeddings':
      return axis(t('Scale dog', '缩放 dog'), 4, 1, (i) => {
        const k = (i + 1) / 2;
        return [
          k,
          bars(['cat · dog', 'dog · car', 'cat · car'], [18 * k, 14 * k, 9], 45),
          t(
            `dog is now ${vector([4 * k, 2 * k])}. The dot products with dog scale by ${k}. The angle of its vector stays fixed.`,
            `dog 现在是 ${vector([4 * k, 2 * k])}。包含 dog 的点积都变成原来的 ${k} 倍。向量方向不变。`,
          ),
          math(
            tex`v'=${k}(4,2)=(${4 * k},${2 * k})`,
            tex`u\cdot v'=4\cdot ${4 * k}+1\cdot ${2 * k}=${18 * k}`,
          ),
        ];
      });
    case 'attention':
      return axis(t('Score for cat', 'cat 的分数'), 8, 4, (i) => {
        const scores = [i - 4, 0, 0],
          w = softmax(scores),
          o = mix(w, [
            [1, 0],
            [0, 1],
            [1, 1],
          ]);
        return [
          i - 4,
          shares(['cat', 'sat', 'because'], w),
          t(
            `Scores ${vector(scores)} mix the same three values into ${vector(o)}. Raising the first score shifts the result towards [1, 0].`,
            `分数 ${vector(scores)} 把相同的三个值混成 ${vector(o)}。提高第一项分数，输出就向 [1, 0] 靠拢。`,
          ),
          math(
            tex`w_1=\frac{e^{${i - 4}}}{e^{${i - 4}}+2}\approx ${num(w[0]!)}`,
            pair(tex`o=(w_1+w_3,w_2+w_3)`, tex`\approx(${num(o[0]!, 4)},${num(o[1]!, 4)})`),
          ),
        ];
      });
    case 'qkv':
      return axis(t('Second entry of key 2', '第二个键的第二项'), 6, 4, (i) => {
        const k = i / 2;
        const a = attend(1, {
          ...qkv,
          Wk: [
            [1, 1],
            [0, k - 1],
          ],
        });
        return [
          k,
          shares(['K₁', 'K₂'], a.weights),
          t(
            `Q = [1, 2], K₂ = [1, ${k}]. Scores ${vector(a.scores)} produce output ${vector(a.out)}. Keep both values fixed. When the two keys match, the weights tie.`,
            `Q = [1, 2]，K₂ = [1, ${k}]。分数 ${vector(a.scores)} 得到输出 ${vector(a.out)}。保持两个值不变。键相同时，权重相等。`,
          ),
          math(
            pair(
              tex`s_2=1+2\cdot ${k}=${a.scores[1]}`,
              tex`w_2=\frac{1}{1+e^{(3-${a.scores[1]})/\sqrt 2}}${k === 1 ? '=' : tex`\approx`}${num(a.weights[1]!, 5)}`,
            ),
            tex`o=(2-w_2,3w_2)${k === 1 ? '=' : tex`\approx`}(${num(a.out[0]!, 3)},${num(a.out[1]!, 3)})`,
          ),
        ];
      });
    case 'no-peeking':
      return axis(t('Causal mask', '因果掩码'), 1, 1, (i) => {
        const w = softmax(i ? [0, 0, -Infinity, -Infinity] : [0, 0, 0, 0]);
        return [
          i ? t('On', '开') : t('Off', '关'),
          shares(['the', 'cat', 'sat', 'down'], w),
          t(
            `With equal raw scores, the cat row gives sat ${prob(w[2]!)}. That word is the target. Any direct share leaks its value.`,
            `原始分数相等时，cat 这一行给 sat 的权重是 ${prob(w[2]!)}。sat 正是目标词，直接读到它的值就会泄露答案。`,
          ),
          math(
            i ? tex`w_{\rm sat}=\frac{0}{1+1+0+0}=0` : tex`w_{\rm sat}=\frac{1}{1+1+1+1}=0.25`,
            tex`w=(${w.join(',')})`,
          ),
        ];
      });
    case 'transformer-block':
      return axis(t('Row update', '行更新'), 8, 4, (i) => {
        const h = i - 4;
        return [
          h,
          slots(['1', '2', '3', '4'], [1 + h, 2, 0, 1], 0),
          t(
            `Try a single residual addition. [1, 2, 0, 1] + [${h}, 0, 0, 0] gives the four entries above. The row width stays at four.`,
            `单看一次残差相加。[1, 2, 0, 1] + [${h}, 0, 0, 0] 得到上面的四项。行宽保持为四。`,
          ),
          math(tex`y_1=1+(${h})=${1 + h}`, tex`y=(${1 + h},2,0,1)`),
        ];
      });
    case 'sampling':
      return axis(t('Temperature', '温度'), 7, 3, (i) => {
        const T = (i + 1) / 4,
          p = softmax([2, 1, 0], T);
        return [
          T,
          shares(['2', '1', '0'], p),
          t(
            `Scores stay at 2, 1 and 0. The last choice gets ${f(p[2]! * 100, 3)}%. Its chance divided by the first is ${f(p[2]! / p[0]!, 5)}.`,
            `分数固定为 2、1、0。末项概率约为 ${f(p[2]! * 100, 3)}%，它和首项的概率之比是 ${f(p[2]! / p[0]!, 5)}。`,
          ),
          math(
            tex`\frac{p_3}{p_1}=e^{(0-2)/${T}}\approx ${num(p[2]! / p[0]!, 6)}`,
            tex`p_3=\frac{1}{e^{2/${T}}+e^{1/${T}}+1}\approx ${num(p[2]!, 6)}`,
          ),
        ];
      });
    case 'train-tiny-gpt':
      return axis(t('Updates', '更新次数'), lossLog.length - 1, 1, (i) => {
        const loss = lossLog[i]!;
        return [
          updatesAt(i, lossLog.length),
          bars([start, t('Selected', '选中'), end], [lossLog[0]!, loss, lossLog.at(-1)!], 8),
          t(
            `Held-out loss at this checkpoint is ${loss}. Lower is better. These are recorded measurements. Moving the slider does no training.`,
            `此检查点的留出损失为 ${loss}，越小越好。这里读取的是记录值，移动滑块不会启动训练。`,
          ),
          math(
            tex`L_{${updatesAt(i, lossLog.length)}}=${loss}`,
            tex`L_1-L_{${updatesAt(i, lossLog.length)}}=${lossLog[0]}-${loss}=${num(lossLog[0]! - loss)}`,
          ),
        ];
      });
    case 'chat-assistant':
      return axis(t('Visible turns', '可见轮数'), 2, 0, (i) => {
        const values = ['2 + 2?', '4', '× 3?'].map((v, j) => (j <= i ? v : '—'));
        return [
          i + 1,
          slots([t('User', '用户'), t('Assistant', '助手'), t('User', '用户')], values, i),
          [
            t(
              'A question could begin a quiz. The role label identifies the speaker.',
              '一道题也可以是一份试卷的开头。角色标签标明说话者。',
            ),
            t('Here the assistant has supplied 4 as its answer.', '这里助手给出的回答是 4。'),
            t(
              'The next request depends on the preceding 4. In this scripted example the continuation is 12.',
              '新请求依赖前面的 4。在这个预写例子中，接下来的答案是 12。',
            ),
          ][i]!,
          {
            kind: 'dialogue',
            code: t(
              `User       2 + 2?` +
                (i >= 1 ? '\nAssistant  4' : '') +
                (i === 2 ? '\nUser       × 3?\nAssistant  4 × 3 = 12' : ''),
              '用户  2 + 2？' +
                (i >= 1 ? '\n助手  4' : '') +
                (i === 2 ? '\n用户  × 3？\n助手  4 × 3 = 12' : ''),
            ),
          },
        ];
      });
    case 'using-llms':
      return axis(t('Question', '问题'), 3, 0, (i) => {
        const r = retrieveShop(i);
        const q = [
          t('Saturday', '周六'),
          t('Price', '价格'),
          t('Sugar', '糖'),
          t('Delivery', '外送'),
        ][i]!;
        return [
          q,
          bars(
            [t('Hours', '时间'), t('Prices', '价格'), t('Ingredients', '成分')],
            r.rows.map((p) => p.score),
            16,
          ),
          r.hasEvidence
            ? [
                t('The hours page says weekends until 22:00.', '时间页写明周末到 22:00。'),
                t('The price list says tea costs $4.', '价格页给出的茶价是 $4。'),
                t('The ingredients say the tea has no sugar.', '成分页写明茶里没有糖。'),
              ][i]!
            : t(
                'The price list wins but never states a delivery charge. A high match can leave the question unanswered.',
                '价目表排名第一，却没写外送费。即使匹配分数高，问题也可能没有答案。',
              ),
          math(
            tex`q=(${r.q.join(',')}),\quad d=(${r.best!.v.join(',')})`,
            tex`q\cdot d=${r.best!.terms.join('+')}=${r.best!.score}`,
          ),
        ];
      });
    case 'limits':
      return axis(t('Days included', '计入天数'), 4, 4, (i) => {
        const a = cupCounts.slice(0, i + 1),
          sum = a.reduce((x, y) => x + y, 0);
        return [
          a.length,
          slots(
            range(5).map((k) => k + 1),
            cupCounts,
            ...range(i + 1),
          ),
          t(
            `The highlighted days total ${sum}. Divide by ${a.length} to get a mean of ${f(sum / a.length)} cups. A quoted mean needs a clear time window.`,
            `高亮日期合计 ${sum} 杯，除以 ${a.length} 天，平均 ${f(sum / a.length)} 杯。引用平均数要说清时间范围。`,
          ),
          math(
            tex`\bar x=\frac{${a.join('+')}}{${a.length}}=\frac{${sum}}{${a.length}}${Number.isInteger((sum * 100) / a.length) ? '=' : tex`\approx`}${num(sum / a.length, 4)}`,
          ),
        ];
      });
    default:
      throw Error('Missing lesson experiment ' + id);
  }
}
