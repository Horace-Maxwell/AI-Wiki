import { texRounded as num, texProbability as chance } from './tex-number';
import { updatesAt } from './score-tokens';
import { kvBytes, newPool, updatePages, pageStats } from './kv-lab';
import { runningTotals } from './lesson-code';
import { temperatures, sales } from './lesson-drinks';
import { dot, add, stepSlope, bowl } from './lesson-math';
import { guess } from './one-knob';
import { oneWeight, softmax, relu, sigmoid, backprop, xorNet, fade, bendyFit } from './lesson-nets';
import { lossLog, pairCounts, mergePair, mix, followers, attend } from './lesson-llm';
import type { Locale } from './types';

export type WorkPicture =
  | { type: 'slots'; labels: string[]; values: string[]; active: number[] }
  | { type: 'flow'; values: string[]; names: string[]; back?: boolean }
  | { type: 'bars'; labels: string[]; values: number[]; limit: number; percent?: boolean }
  | {
      type: 'curve';
      f: (n: number) => number;
      low: number;
      high: number;
      min: number;
      max: number;
      x: number;
      slope?: number;
      secant?: number;
      shift?: number;
    }
  | { type: 'grid'; a: number[][]; b: number[][]; accent: number; value: string }
  | { type: 'shape'; a: number; b: number; c: number; d: number }
  | { type: 'bag'; red: number; blue: number; green: number; without: boolean }
  | { type: 'layers'; values: string[]; names: string[]; weights?: number[]; back?: boolean }
  | { type: 'fork'; h1: number; h2: number; x: number; y: number; out: number }
  | { type: 'steps'; values: string[]; active: number };
export interface Worked {
  text: string;
  label: string;
  answer: string;
  picture: WorkPicture;
  min: number;
  max: number;
  step: number;
  start: number;
  x: number;
  value: string;
  proof: string;
  tex?: { rule: string; value: string };
  hint: string;
}
// Plain proofs remain available for announcements, Python examples and exports.
// Keep each TeX pair beside its calculation, using only fixed labels and computed values.
const math = (proof: string, rule: string, value: string) => ({ proof, tex: { rule, value } });
const vec = (xs: readonly (number | string)[]) =>
  '[' + xs.map((v) => (typeof v === 'number' ? num(v, 3) : v)).join(',') + ']';
const col = (xs: readonly (number | string)[]) =>
  String.raw`\begin{bmatrix}${xs.join(String.raw`\\`)}\end{bmatrix}`;
const clean = (n: number, d = 3) => String(+n.toFixed(d)).replace('-', '−');
const seq = (v: readonly number[]) => '[' + v.map((a) => clean(a)).join(', ') + ']';
const range = (n: number) => Array.from({ length: n }, (_, k) => k);
const choose = (zh: boolean) => (a: string, b: string) => (zh ? b : a);

const sum = (v: readonly number[]) => v.reduce((s, x) => s + x, 0);
const format = (values: readonly (string | number)[]) =>
  values.map((a) => (typeof a === 'string' ? a : clean(a)));

/** Each scene is a worked companion. Sliders never change the question or its
 * grading key. Displayed formulas and diagrams derive from this one result. */
export function workFor(key: string, locale: Locale, requested?: number): Worked {
  const zh = locale === 'zh',
    t = choose(zh),
    second = key.endsWith('-2'),
    lesson = key.slice(0, -2);
  const input = (name: string, initial: number, min: number, max: number, step = 1) => {
    const x =
      requested !== undefined &&
      Number.isFinite(requested) &&
      requested >= min &&
      requested <= max &&
      Math.abs(Math.round((requested - min) / step) - (requested - min) / step) < 1e-6
        ? requested
        : initial;
    return { x, min, max, step, start: initial, label: name };
  };
  const slots = (
    labels: (string | number)[],
    values: (string | number)[],
    active: number[],
  ): WorkPicture => ({ type: 'slots', labels: format(labels), values: format(values), active });
  const flow = (values: (string | number)[], names: string[], back = false): WorkPicture => ({
    type: 'flow',
    values: format(values),
    names,
    back,
  });
  const bars = (
    labels: string[],
    values: number[],
    limit: number,
    percent = false,
  ): WorkPicture => ({ type: 'bars', labels, values, limit, percent });
  const result = (
    pos: ReturnType<typeof input>,
    hint: string,
    text: string,
    picture: WorkPicture,
    proof: string | ReturnType<typeof math>,
    answer: string,
    value = clean(pos.x, 5),
  ): Worked => ({
    ...pos,
    hint,
    text,
    picture,
    ...(typeof proof === 'string' ? { proof } : proof),
    answer,
    value,
  });
  const guessWord = t('Guess', '预测'),
    loss = t('Loss', '损失'),
    score = t('Score', '分数'),
    out = t('Output', '输出');
  switch (lesson) {
    case 'train-gpt': {
      const a = input(t('Training updates', '更新次数'), second ? 20 : 40, 0, 40, 5);
      const [, red, blue, held, train] = compareRun[a.x / 5]!;
      return result(
        a,
        second
          ? t('Which set did you consult to choose the step?', '挑选步数时，你看过哪份数据？')
          : t(
              'Change one word. Hold the weights and the remaining words fixed.',
              '只换一个词。保持其余词和权重不变。',
            ),
        second
          ? t('Training and validation loss', '训练和验证损失')
          : t('Probability of “away”', '接下来是 away 的概率'),
        second
          ? bars([t('Training', '训练'), t('Validation', '验证')], [train, held], 2.5)
          : bars(['red', 'blue'], [red, blue], 1, true),
        math(
          second
            ? t(
                `Step ${a.x} · Validation loss ≈ ${clean(held)}`,
                `第 ${a.x} 步 · 验证损失 ≈ ${clean(held)}`,
              )
            : `P(away | red ball rolls) − P(away | blue ball rolls) ≈ ${clean(red - blue)}`,
          second
            ? String.raw`L_{\rm val}(${a.x})\approx ${num(held, 4)}`
            : String.raw`\Delta p=p_{\rm red}-p_{\rm blue}`,
          second
            ? String.raw`L_{\rm train}(${a.x})\approx ${num(train, 4)}`
            : String.raw`${num(red, 4)}-${num(blue, 4)}\approx ${num(red - blue, 4)}`,
        ),
        second
          ? t(
              'A recorded run with the original English corpus, seed 17 and learning rate 0.03. Validation loss rose between steps 20 and 40. Keep independent test data for a final check.',
              '这里回放默认英文语料的训练记录，种子为 17，学习率为 0.03。第 20 步到第 40 步之间，验证损失反而上升。最终评估还需独立测试数据。',
            )
          : t(
              'Both prompts end in “ball rolls”. This recorded comparison uses the original English corpus, seed 17 and rate 0.03. The difference tells us the prediction depends on the earlier word.',
              '两个开头都以 ball rolls 结尾。这里回放默认英文语料的对照记录，种子为 17，学习率为 0.03。两次概率的差异说明预测受前面那个词影响。',
            ),
      );
    }
    case 'kv-cache': {
      if (!second) {
        const a = input(t('Starting tokens', '初始词元数'), 512, 128, 2048, 128);
        const data = [kvBytes(a.x, 2), kvBytes(2 * a.x, 1)].map((n) => n / 1024 ** 2);
        return result(
          a,
          t('Pair each token with every KV head in its layer.', '让每个词元和本层所有键值头配对。'),
          t('Tensor payload in MiB', '缓存张量大小（MiB）'),
          bars([a.x + ' × 2', 2 * a.x + ' × 1'], data, 8),
          math(
            `2 × ${a.x} × 2 × 8 × 64 × 2 B = ${data[0]} MiB`,
            String.raw`B=2LTH_{\rm KV}d_h b`,
            String.raw`\frac{2\cdot8\cdot ${a.x}\cdot 2\cdot64\cdot2}{2^{20}}=${data[0]}\,\mathrm{MiB}`,
          ),
          t(
            'Count keys and values in eight layers, width 64, two bytes per number. The second bar doubles tokens and halves KV heads. Both omit padding and metadata.',
            '计算八层里的键和值，每头宽度 64，每个数 2 字节。第二根柱子把词元数翻倍，键值头数减半。两者均未计填充和元数据。',
          ),
        );
      }
      const a = input(t('Shared tokens', '共享词元数'), 6, 4, 8);
      const fork = updatePages(newPool(4, a.x), 0, 'fork'),
        changed = updatePages(fork, 1);
      const data = pageStats(changed);
      return result(
        a,
        t(
          'How much space is left in the shared page? Who else can see a write?',
          '共享尾页还剩几个位置？谁还能看到写入内容？',
        ),
        t('B appends one token', 'B 追加一个词元'),
        slots(
          ['A', 'B'],
          changed.map.map((m) => m.join(' → ')),
          [1],
        ),
        math(
          t(
            `Page IDs above · ${data.pages} physical pages · ${data.slots} stored tokens`,
            `上图为页号 · ${data.pages} 个物理页 · 存储 ${data.slots} 个词元`,
          ),
          String.raw`N_{\rm pages}=\left\lceil\frac{${a.x}}4\right\rceil+1=${data.pages}`,
          String.raw`N_{\rm stored}=${a.x}+${a.x % 4}+1=${data.slots}`,
        ),
        changed.event === 'copy'
          ? t(
              'Each page holds four tokens. The last page was shared and partly occupied. Copy its prefix before writing. The full pages stay shared.',
              '每页四个词元。共享尾页还有空位，写入前先复制已有内容。满页继续共享。',
            )
          : t(
              'Each shared page is full. B allocates a new page and leaves the old ones shared.',
              '每个共享页都已写满。B 分配新页，原有的页仍能共享。',
            ),
      );
    }
    case 'what-ai-does': {
      const knob = t('Knob', '旋钮'),
        temp = t('Heat', '气温');
      const a = input(knob, second ? 3 : 2, 0, 6, 0.5),
        v = guess(a.x, 20);
      return result(
        a,
        t(
          'Which number can you turn without changing yesterday’s weather?',
          '不改变昨天的天气，哪个数还能调？',
        ),
        t('One recorded day', '回看一天的记录'),
        flow(['20 °C', '× ' + a.x, v], [temp, knob, guessWord]),
        math(`20 × ${a.x} = ${v}`, String.raw`\hat y=xw`, String.raw`20\cdot ${a.x}=${v}`),
        t(
          `The shop sold 62. The miss is ${Math.abs(v - 62)} cups. Turn the knob and watch the record stay fixed.`,
          `当天卖了 62 杯，差 ${Math.abs(v - 62)} 杯。转动旋钮，销售记录保持不变。`,
        ),
      );
    }
    case 'first-code': {
      const a = input(t('Quotation marks', '引号'), second ? 0 : 1, 0, 1),
        op = second ? '7 * 8' : '2 + 3';
      const s = a.x ? '"' + op + '"' : op,
        v = a.x ? op : String(second ? 56 : 5);
      return result(
        a,
        t('Circle the quotation marks before doing any arithmetic.', '做算术前先圈出引号。'),
        t('What reaches the screen?', '屏幕上出现什么？'),
        flow([s, a.x ? 'str' : 'int', v], [t('Inside', '括号内'), t('Type', '类型'), out]),
        `print(${s}) → ${v}`,
        a.x
          ? t(
              'Python prints the characters between the quotes. Remove the quotes to evaluate the expression.',
              'Python 会打印引号之间的字符。去掉引号才会计算表达式。',
            )
          : t(
              'Python evaluates the expression, then prints the number. Try adding quotes.',
              'Python 先算出表达式的值，再打印数字。试着加上引号。',
            ),
        a.x ? t('On', '有') : t('Off', '无'),
      );
    }
    case 'variables': {
      const a = input(t('Starting value', '起始值'), second ? 7 : 2, 0, 10),
        v = second ? a.x : a.x * 5,
        name = second ? 'days' : 'a';
      return result(
        a,
        t('Read the right side of an assignment first.', '赋值时先读等号右边。'),
        t('Follow a name', '追踪变量名'),
        flow([a.x, second ? '=' : '× 5', v], [t('Value', '数值'), t('Update', '更新'), name]),
        second
          ? `days = ${a.x}   →   print(days)   →   ${v}`
          : `a = ${a.x}   →   a = a * 5   →   ${v}`,
        second
          ? t(
              'The name on the left now refers to the number on the right.',
              '左边这个名字现在指向右边的数。',
            )
          : t(
              'The second line uses the old value, multiplies it by five and updates the name.',
              '第二行先取原值，乘 5 后再更新这个名字。',
            ),
      );
    }
    case 'lists': {
      const a = input(t('List index', '下标'), second ? 5 : 2, 0, 5),
        v = sales[a.x];
      return result(
        a,
        t(
          'Label the first position 0. Where does the fifth label land?',
          '第一处标 0。第五处标几？',
        ),
        t('Five sales records', '五条销售记录'),
        slots(range(6), [...sales, '×'], [a.x]),
        `sold[${a.x}] → ${v ?? 'IndexError'}`,
        v === undefined
          ? t(
              'Index 5 would be the sixth position. This list ends at 4.',
              '下标 5 指向第六个位置。这张表的最后一个下标是 4。',
            )
          : t(
              `The index ${a.x} points to item ${a.x + 1}. There are five valid indices.`,
              `下标 ${a.x} 指向第 ${a.x + 1} 项。表里有五个有效下标。`,
            ),
      );
    }
    case 'decisions': {
      if (second) {
        const a = input(t('Operator', '运算符'), 0, 0, 1);
        return result(
          a,
          t(
            'Trace the line starting with if. Does it ask a question or set a value?',
            '看看 if 开头这一行。它要做判断，还是给变量赋值？',
          ),
          t('One character changes the program', '多一个等号，结果就变了'),
          slots(
            ['temperature', t('Line', '条件行'), t('Result', '结果')],
            [25, a.x ? '== 25' : '= 25', a.x ? 'True' : 'SyntaxError'],
            [1, 2],
          ),
          a.x ? 'if temperature == 25:  →  True' : 'if temperature = 25:  →  SyntaxError',
          t(
            'With a complete body below the line, Python can run the == comparison. A single = tries to use assignment syntax where this condition needs an expression.',
            '假设下面有完整的缩进代码块，Python 可以执行 == 比较。单个 = 是普通赋值的写法，不能放在这里当条件表达式。',
          ),
          a.x ? '==' : '=',
        );
      }
      const a = input(t('Temperature', '气温'), 25, 22, 28);
      return result(
        a,
        t('Choose a value exactly on the boundary.', '选一个刚好落在界线上的数。'),
        t('Compare with 25', '与 25 比较'),
        slots(
          ['>', '==', '>='],
          [
            a.x > 25 ? 'True' : 'False',
            a.x === 25 ? 'True' : 'False',
            a.x >= 25 ? 'True' : 'False',
          ],
          second ? [1] : [0],
        ),
        `${a.x} > 25 → ${a.x > 25 ? 'True' : 'False'}    ·    ${a.x} == 25 → ${a.x === 25 ? 'True' : 'False'}`,
        t(
          'One = assigns a value. Use == to test equality. A strict > leaves the boundary out.',
          '一个等号用来赋值。用 == 判断相等。严格大于会排除边界。',
        ),
      );
    }
    case 'loops': {
      const a = input(t('Iterations', '循环次数'), 5, 1, 5),
        ids = range(a.x),
        rs = runningTotals(temperatures, sales, 3, second).slice(0, a.x);
      return result(
        a,
        t(
          'Write the index and the value that survives each turn.',
          '把每一轮的下标和留下的值写下来。',
        ),
        second
          ? t('Reset before every addition', '每次加法前清零')
          : t('Where does range stop?', 'range 在哪里停？'),
        slots(ids, second ? rs.map((r) => r.total) : ids.map((i) => temperatures[i]!), [a.x - 1]),
        second
          ? `total = 0 + ${rs.at(-1)!.miss} = ${rs.at(-1)!.total}`
          : `list(range(${a.x})) → ${seq(ids)}`,
        second
          ? t(
              `The misses so far add to ${sum(rs.map((r) => r.miss))}. Resetting inside keeps only the latest one.`,
              `这些差距合计 ${sum(rs.map((r) => r.miss))}。在循环里清零，只保留最后一次差距。`,
            )
          : t(
              'The upper labels are positions. Each one selects the temperature below it.',
              '上方标的是下标。每个下标都能取出下面对应的气温。',
            ),
      );
    }
    case 'functions': {
      if (!second) {
        const a = input(t('Inside double', 'double 内部'), 0, 0, 1);
        return result(
          a,
          t(
            'The console and the caller can receive different things. Which does the next + 1 use?',
            '屏幕和调用处拿到的东西可能不同。接下来的 + 1 用的是哪一个？',
          ),
          t('Two destinations for 10', '10 去了哪儿？'),
          slots(
            [t('Screen', '屏幕'), t('Caller', '调用处'), '+ 1'],
            a.x ? ['—', '10', '11'] : ['10', 'None', 'TypeError'],
            [1, 2],
          ),
          a.x ? 'return 5 * 2  →  10 + 1 = 11' : 'print(5 * 2)  →  None + 1  →  TypeError',
          t(
            'Call double(5) + 1. A function that only prints 10 reaches its end and returns None. The caller needs a number for the addition. Try replacing print with return.',
            '计算 double(5) + 1。函数若只打印 10，执行到结尾会返回 None。加法需要一个数。试试把 print 换成 return。',
          ),
          a.x ? 'return' : 'print',
        );
      }
      const a = input(t('Function input', '函数输入'), 5, 0, 9);
      return result(
        a,
        t(
          'What value is available to the caller after the function ends?',
          '函数结束后，调用它的代码拿到了什么？',
        ),
        t('Back to the caller', '回到调用处'),
        flow([a.x, 2 * a.x, 2 * a.x + 1], ['x', 'return', '+ 1']),
        `double(${a.x}) + 1 = ${2 * a.x} + 1 = ${2 * a.x + 1}`,
        t(
          'The function returns a number. Replace return with just print and the function will return None, which cannot be added to 1.',
          '函数返回一个数字。如果改成只用 print，函数会返回 None，它无法和 1 相加。',
        ),
      );
    }
    case 'counting-words': {
      const a = input(
          second ? t('First position', '起点下标') : t('Lookup', '查找'),
          second ? 1 : 2,
          0,
          2,
        ),
        words = ['the', 'cat', 'dog'],
        word = words[a.x]!;
      return result(
        a,
        t(
          'Which key or position are you trying to read? Does it exist?',
          '要读的是哪个键或下标？它存在吗？',
        ),
        second ? t('Neighbor pairs', '相邻词对') : t('Look up a key', '按键查值'),
        second
          ? slots([0, 1, 2, 3], [...words, '×'], [a.x, a.x + 1])
          : slots(words, [3, 2, '×'], [a.x]),
        second
          ? `${word} → ${words[a.x + 1] ?? 'IndexError'}`
          : `counts["${word}"] → ${['3', '2', 'KeyError'][a.x]}`,
        second
          ? t(
              'For three words there are two pairs. Starting at index 2 would require a fourth word.',
              '三个词只有两对。从下标 2 开始就需要第四个词。',
            )
          : t(
              'Only the and cat are stored. With counts.get("dog", 0), you supply the default 0 explicitly.',
              '只存了 the 和 cat。写 counts.get("dog", 0) 可以明确指定缺省值 0。',
            ),
        second ? String(a.x) : word,
      );
    }
    case 'errors': {
      const a = input(t('Divisor', '除数'), second ? 4 : 0, 0, 6);
      return result(
        a,
        t(
          'First check whether Python stopped. Then compare the output with a calculation by hand.',
          '先看程序有没有停下，再用手算核对输出。',
        ),
        t('Check a reported average', '核查平均值'),
        flow(
          [302, '÷ ' + a.x, a.x ? clean(302 / a.x, 2) : '!'],
          [t('Sum', '总和'), t('Divide', '相除'), out],
        ),
        `302 / ${a.x} → ${a.x ? clean(302 / a.x) : 'ZeroDivisionError'}`,
        !a.x
          ? t(
              'The final traceback line names the exception. Follow the file and line information to the division.',
              '报错的最后一行给出异常名。顺着文件和行号找到除法。',
            )
          : t(
              'There were five days. The correct mean is 302 / 5 = 60.4. Running successfully cannot check your choice of divisor.',
              '共有五天。正确均值是 302 / 5 = 60.4。程序能运行，无法说明除数选对了。',
            ),
      );
    }
    case 'numpy': {
      const a = input(
        second ? t('Columns', '列数') : t('Multiplier', '倍数'),
        second ? 5 : 3,
        1,
        second ? 6 : 4,
      );
      return result(
        a,
        t(
          'Count the elements before and after. Do the values change?',
          '比较前后元素个数。数值本身变了吗？',
        ),
        second ? t('Shape of an array', '数组形状') : t('Multiply or repeat?', '相乘还是重复？'),
        second
          ? slots(
              range(a.x),
              range(a.x).map(() => 2),
              range(a.x),
            )
          : slots(['× ' + a.x, '× ' + a.x], [a.x * 10, a.x * 15], [0, 1]),
        second
          ? math(
              `shape = (2, ${a.x})   →   2 × ${a.x} = ${2 * a.x}`,
              String.raw`\operatorname{shape}(X)=(2,${a.x})`,
              String.raw`2\times ${a.x}=${2 * a.x}`,
            )
          : `[10, 15] * ${a.x} → ${seq(range(a.x).flatMap(() => [10, 15]))}`,
        second
          ? t(
              'Each displayed column holds two elements. The first shape entry counts rows.',
              '图中每列都有两个元素。形状的第一个数字是行数。',
            )
          : t(
              `The Python list repeats. NumPy keeps two positions and scales their entries to ${seq([10 * a.x, 15 * a.x])}.`,
              `Python 列表会重复。NumPy 保留两个位置，数值变为 ${seq([10 * a.x, 15 * a.x])}。`,
            ),
      );
    }

    case 'functions-graphs':
    case 'slope':
    case 'derivatives': {
      const derivative = lesson === 'derivatives',
        squared = derivative || (lesson === 'functions-graphs' && second);
      const varyStep = derivative && second;
      const a = input(
        varyStep ? t('Step exponent k', '步长指数 k') : 'x',
        varyStep ? 2 : lesson === 'slope' ? 4 : 3,
        varyStep ? 0 : 0,
        4,
      );
      const x = varyStep ? 3 : a.x,
        h = varyStep ? 10 ** -a.x : 1;
      const f = squared
        ? (n: number) => n * n
        : lesson === 'slope'
          ? (n: number) => (second ? 2 * n + 10 : 3 * n)
          : (n: number) => 2 * n + 1;
      const m = squared ? 2 * x : lesson === 'slope' ? (second ? 2 : 3) : 2;
      const slopeName = t('Slope', '斜率');
      const name = derivative
        ? t('Tangent and secant', '切线与割线')
        : squared
          ? t('Equal steps, different rises', '等步长，不等高')
          : lesson === 'slope'
            ? t('Rise over run', '高度差除以水平距离')
            : t('An input finds its point', '从输入找到图上的点');
      return result(
        a,
        derivative
          ? t(
              'Compare two nearby points and divide the rise by their separation.',
              '取相邻的两点，用高度变化除以两点的横向间隔。',
            )
          : t(
              'Move one unit to the right. How far up does the point go?',
              '向右走一个单位，点会上升多少？',
            ),
        name,
        {
          type: 'curve',
          f,
          low: 0,
          high: 5,
          min: 0,
          max: squared ? 26 : 21,
          x,
          slope: derivative ? m : undefined,
          secant: derivative ? h : undefined,
          shift: lesson === 'slope' && second ? -10 : undefined,
        },
        math(
          derivative
            ? `h = ${clean(h, 4)}   ·   Δy / h ≈ ${clean(stepSlope(f, x, h), 5)}   ·   f′(${x}) = ${m}`
            : `f(${x}) = ${f(x)}    ·    Δy = ${f(x + 1)} − ${f(x)} = ${f(x + 1) - f(x)}`,
          derivative ? String.raw`f'(${x})=2\cdot ${x}=${m}` : String.raw`f(${x})=${f(x)}`,
          derivative
            ? String.raw`\frac{${num(f(x + h) - f(x), 8)}}{${num(h, 4)}}\approx ${num(stepSlope(f, x, h), 5)}`
            : String.raw`\Delta y=${f(x + 1)}-${f(x)}=${f(x + 1) - f(x)}`,
        ),
        derivative
          ? t(
              `The forward difference for x² is 2x + h. It approaches the exact slope ${m} as h shrinks. The purple tangent meets the dashed green secant at the selected point. With a tiny h they look like one line.`,
              `平方函数的前向差商是 2x + h。缩小 h，差商就趋近精确斜率 ${m}。紫色切线与绿色虚线表示的割线交于选中点。步长很小时两条线几乎重合。`,
            )
          : squared
            ? t(
                'At x = 0, 1, 2 the next rises are 1, 3, 5. The increase changes with x.',
                '从 x = 0、1、2 分别向右走一步，高度依次增加 1、3、5。增量跟着 x 变。',
              )
            : t(
                `${slopeName} = ${m}. The constant added to the line sets its height at x = 0. A vertical shift keeps every rise the same.`,
                `${slopeName} = ${m}。常数决定直线在 x = 0 时的高度。上下平移不会改变每一步的高度差。`,
              ),
        varyStep ? 'h = ' + clean(h, 4) : String(x),
      );
    }
    case 'chain-rule': {
      const a = input(second ? 'x' : t('Price ($)', '单价（美元）'), second ? 2 : 6, 1, 9);
      const rate = second ? 6 * a.x : a.x;
      return result(
        a,
        t(
          'Multiply the changes one link at a time. Which units cancel?',
          '逐段乘变化率，哪些单位会约掉？',
        ),
        t('Two linked rates', '两段变化率'),
        flow(
          [3, rate, rate * 3],
          second
            ? ['du/dx', 'dy/du', 'dy/dx']
            : [t('Cups / °C', '杯 / °C'), t('$ / cup', '美元 / 杯'), t('$ / °C', '美元 / °C')],
        ),
        math(
          second
            ? `u = 3 × ${a.x} = ${3 * a.x}    ·    3 × 2u = ${rate * 3}`
            : `3 × $${a.x} = $${3 * a.x} / °C`,
          second
            ? String.raw`u=3\cdot ${a.x}=${3 * a.x}`
            : String.raw`\frac{dR}{dT}=\frac{dR}{dN}\frac{dN}{dT}`,
          second
            ? String.raw`\dfrac{dy}{dx}=2u\cdot3=${rate * 3}`
            : String.raw`${a.x}\cdot3=${3 * a.x}\,\mathrm{USD}/{}^\circ\mathrm C`,
        ),
        second
          ? t(
              'The outer square sees u. Its slope is twice u, which must still be multiplied by the inner rate 3.',
              '外层平方接收 u，斜率是 2u。还要乘上内层的变化率 3。',
            )
          : t(
              'The cup units cancel, leaving dollars per degree. Doubling the price doubles the total rate.',
              '约掉杯数后留下的是每升一度增加的收入。价格翻倍，收入的变化率也翻倍。',
            ),
      );
    }
    case 'many-knobs': {
      const a = input(
        second ? t('Step size', '步长') : 'a',
        second ? 0.1 : 2,
        0,
        second ? 1.2 : 4,
        second ? 0.1 : 0.5,
      );
      const [u, v] = second ? bowl.down(2, 1, a.x) : [a.x, 1];
      return result(
        a,
        t(
          'Mark the one variable you changed. Then mark which ones stayed fixed.',
          '先标出改动的量，再圈出没动的量。',
        ),
        t('One slice through the bowl', '切开一个碗形曲面'),
        second
          ? bars([t('Start', '起点'), t('New', '新位置')], [5, bowl.height(u, v)], 10)
          : {
              type: 'curve',
              f: (n) => bowl.height(n, 1),
              min: 0,
              max: 18,
              low: 0,
              high: 4,
              x: u,
              slope: 2 * u,
            },
        math(
          second
            ? `[2, 1] − ${a.x} × [4, 2] = ${seq([u, v])}`
            : `b = 1   ·   a² + 1 = ${clean(bowl.height(u, 1))}   ·   ∂L/∂a = ${2 * u}`,
          second ? String.raw`\nabla L=(4,2)` : String.raw`L(${u},1)=${num(bowl.height(u, 1))}`,
          second
            ? String.raw`\binom{2}{1}-${a.x}\binom{4}{2}=\binom{${num(u)}}{${num(v)}}`
            : String.raw`\frac{\partial L}{\partial a}=2a=${2 * u}`,
        ),
        second
          ? t(
              `Height changes from 5 to ${clean(bowl.height(u, v))}. A step of 0.5 reaches the bottom here. A step larger than 1 ends higher than the start.`,
              `高度从 5 变到 ${clean(bowl.height(u, v))}。这里取 0.5 正好到底，步长超过 1 会比出发时更高。`,
            )
          : t(
              'The purple tangent measures a change along a with b fixed at 1. Changing both would follow another direction.',
              '紫色切线表示 b 固定为 1 时沿 a 的斜率。同时改两个数会沿着另一个方向走。',
            ),
      );
    }
    case 'vectors':
    case 'dot-product': {
      const isDot = lesson === 'dot-product';
      const a = input(
        isDot ? t('Scale', '倍数') : second ? t('Swap slots', '互换位置') : 'x',
        isDot && second ? 2 : isDot ? 1 : second ? 0 : 2,
        isDot ? -2 : 0,
        isDot ? 4 : second ? 1 : 6,
      );
      const u: [number, number] = isDot
        ? [a.x * 2, a.x * 3]
        : second
          ? a.x
            ? [3, 2]
            : [2, 3]
          : [a.x, 3];
      const v: [number, number] = isDot ? [5, 1] : [4, 1];
      const products = [u[0] * v[0], u[1] * v[1]];
      const ans = add(u, v);
      return result(
        a,
        isDot
          ? t(
              'Multiply matching entries first. How many numbers should remain at the end?',
              '先把对应位置相乘。最后该剩几个数？',
            )
          : t(
              'Treat the first slot as horizontal and the second as vertical.',
              '把第一项看作水平方向，第二项看作竖直方向。',
            ),
        isDot
          ? t('Two products, one score', '两个乘积，一个分数')
          : t('Match the coordinates', '按坐标对应'),
        isDot
          ? flow(
              [seq(u), seq(products), dot(u, v)],
              [t('Vector', '向量'), t('Products', '乘积'), score],
            )
          : slots(['x', 'y'], u, [0, 1]),
        math(
          isDot
            ? `${seq(u)} · [5, 1] = ${products[0]} + (${products[1]}) = ${dot(u, v)}`
            : second
              ? `x = ${u[0]}   ·   y = ${u[1]}`
              : `${seq(u)} + [4, 1] = ${seq(ans)}`,
          isDot
            ? String.raw`${vec(u)}\cdot ${vec(v)}`
            : second
              ? String.raw`\vec u=${vec(u)}`
              : String.raw`${vec(u)}+${vec(v)}`,
          isDot
            ? String.raw`=${products[0]}+(${products[1]})=${dot(u, v)}`
            : second
              ? String.raw`x=${u[0]},\quad y=${u[1]}`
              : String.raw`=${vec(ans)}`,
        ),
        isDot
          ? t(
              'Scaling one vector scales each product and therefore the sum. Try zero or a negative factor.',
              '缩放一个向量会把每一项乘积和总和一起缩放。试试零或负数。',
            )
          : second
            ? t(
                'The two arrows end at different points even though their lengths match.',
                '两支箭头的长度一样，终点却不同。',
              )
            : t(
                `Move ${u[0]} + 4 horizontally and 3 + 1 vertically. This is vector addition. Python lists joined with + would concatenate.`,
                `横向走 ${u[0]} + 4，竖向走 3 + 1。这里做向量加法。Python 列表直接相加会拼接。`,
              ),
      );
    }
    case 'matrices': {
      const a = input(t('Rows in B', 'B 的行数'), second ? 2 : 3, 1, 5),
        cols = second ? 2 : 4,
        ok = a.x === 3;
      return result(
        a,
        t(
          'Compare the length of a row of A with the height of a column of B.',
          '比较 A 的一行有多长和 B 的一列有多高。',
        ),
        t('Check the inside dimensions', '先对齐内侧维度'),
        { type: 'shape', a: 2, b: 3, c: a.x, d: cols },
        math(
          `(2 × 3) @ (${a.x} × ${cols})   →   ${ok ? '(2 × ' + cols + ')' : '3 ≠ ' + a.x}`,
          String.raw`A_{2\times3}\,B_{${a.x}\times${cols}}`,
          ok ? String.raw`(AB)_{2\times${cols}}` : String.raw`3\ne ${a.x}`,
        ),
        ok
          ? t(
              `Each entry needs three products. There are 2 rows to choose in A and ${cols} columns to choose in B.`,
              `每个结果要算三项乘积。A 有 2 行可选，B 有 ${cols} 列可选。`,
            )
          : t(
              'The two lists have different lengths. Set the number of rows in B to 3 to make every product possible.',
              '两个列表长度不同。把 B 的行数改成 3，每一项就都能配对了。',
            ),
      );
    }
    case 'exp-log': {
      const a = input(
        second ? 'p' : 'x',
        second ? 0.5 : 2,
        second ? 0 : -2,
        second ? 2 : 3,
        second ? 0.1 : 0.25,
      );
      const v = second ? (a.x > 0 ? Math.log(a.x) : null) : Math.exp(a.x);
      return result(
        a,
        t(
          'Which operation undoes raising e to a power? What inputs can it accept?',
          '用什么运算撤销 e 的乘方？它接受哪些输入？',
        ),
        t('Reverse an exponential', '把指数运算倒过来'),
        {
          type: 'curve',
          f: second ? Math.log : Math.exp,
          low: second ? 0 : -2,
          high: second ? 2 : 3,
          min: second ? -3 : 0,
          max: second ? 1 : 21,
          x: a.x,
        },
        math(
          second
            ? `log(${a.x})   ${v === null ? t('is undefined', '无定义') : '≈ ' + clean(v)}`
            : `exp(${clean(a.x)}) ≈ ${clean(v!)}   ·   log(exp(${clean(a.x)})) = ${clean(a.x)}`,
          second
            ? v === null
              ? String.raw`0\notin\operatorname{dom}(\ln)`
              : String.raw`\ln(${a.x})\approx ${num(v)}`
            : String.raw`e^{${num(a.x)}}\approx ${num(v!)}`,
          second
            ? String.raw`\operatorname{dom}(\ln)=(0,\infty)`
            : String.raw`\ln(e^{${num(a.x)}})=${num(a.x)}`,
        ),
        second
          ? t(
              'The natural log is negative between 0 and 1. It has no real value at zero.',
              '自然对数在 0 和 1 之间取负值。在 0 处没有实数值。',
            )
          : t(
              'The rounded number gives an approximate inverse. Keep the extra digits until the final step.',
              '对舍入后的数取对数，只能近似还原。尽量在最后一步再舍入。',
            ),
      );
    }
    case 'probability': {
      const a = input(t('Blue balls', '蓝球个数'), 3, 0, 7),
        b = a.x,
        r = 5,
        g = 2;
      return result(
        a,
        t(
          'Which balls can still be drawn? Check what went back into the bag.',
          '现在还能抽到哪些球？看看哪些已经放回袋里。',
        ),
        second
          ? t('Replace and mix again', '放回后重新混匀')
          : t('Given a non-red draw', '已知摸出的球不是红色'),
        { type: 'bag', red: r, blue: b, green: g, without: !second },
        math(
          second
            ? `P(${t('red', '红')}) = 5 / ${r + b + g} ≈ ${clean(r / (r + b + g))}`
            : `P(${t('blue | non-red', '蓝 | 非红')}) = ${b} / ${b + g} ≈ ${clean(b / (b + g))}`,
          second ? String.raw`P(R)=\frac{r}{r+b+g}` : String.raw`P(B\mid R^c)=\frac{b}{b+g}`,
          second
            ? String.raw`=\frac{5}{${r + b + g}}\approx ${num(r / (r + b + g))}`
            : String.raw`=\frac{${b}}{${b + g}}\approx ${num(b / (b + g))}`,
        ),
        second
          ? t(
              'The previous draws leave the mix unchanged. Changing the number of blue balls changes the bag itself.',
              '前面的抽取没改变袋里的组成。调节蓝球个数才会改变组成。',
            )
          : t(
              `Cross out the five red balls. Among the ${b + g} that could match the clue, ${b} are blue.`,
              `划掉五个红球。符合线索的有 ${b + g} 个，其中 ${b} 个是蓝球。`,
            ),
      );
    }

    case 'fit-a-line': {
      const a = input(
          second ? t('Temperature', '气温') : 'b',
          second ? 60 : 10,
          second ? 5 : -10,
          second ? 60 : 20,
          second ? 5 : 1,
        ),
        b = second ? 10 : a.x,
        x = second ? a.x : 20;
      return result(
        a,
        t(
          'Where did the line get evidence? Compare the temperature with the range of the observations.',
          '直线的根据来自哪里？和记录里的温度范围比一比。',
        ),
        t('A line beyond the data', '把线延伸到样本以外'),
        {
          type: 'curve',
          f: (n) => 2 * n + b,
          x,
          low: 0,
          high: 60,
          min: -10,
          max: 145,
          shift: second ? undefined : -b,
        },
        math(
          `2 × ${x} + (${b}) = ${2 * x + b}`,
          String.raw`\hat y=2x+b`,
          String.raw`2\cdot ${x}+(${b})=${2 * x + b}`,
        ),
        second
          ? t(
              'Sales were recorded between 10 and 30 °C. You can evaluate the formula at 60 °C, but these data cannot establish its accuracy there.',
              '记录只覆盖 10 到 30 度。公式能代入 60 度，这些记录无法证明此时预测准确。',
            )
          : t(
              'Changing the intercept b moves every predicted value by the same amount. The reference line has b = 0.',
              '修改截距 b，所有预测值会改变同样的量。参照线的 b 为 0。',
            ),
      );
    }
    case 'loss': {
      const a = input(
        second ? 'w' : t('Last error', '最后一个误差'),
        second ? 3 : 9,
        second ? 2.8 : 0,
        second ? 3.2 : 12,
        second ? 0.1 : 1,
      );
      const errors = second ? temperatures.map((v, i) => a.x * v - sales[i]!) : [1, 1, 1, a.x];
      const sq = errors.map((e) => e ** 2),
        m = sum(sq) / sq.length;
      return result(
        a,
        t(
          'When do you square the misses? Check the order of operations.',
          '什么时候做平方？先核对运算次序。',
        ),
        t('The cost of one large miss', '一次大误差的代价'),
        bars(
          errors.map((e) => clean(e)),
          sq,
          Math.max(...sq, 9),
        ),
        math(
          `(${sq.map((s) => clean(s)).join(' + ')}) / ${sq.length} = ${clean(m)}`,
          String.raw`L=\frac{1}{${sq.length}}\sum_{i=1}^{${sq.length}}e_i^2`,
          String.raw`=\dfrac{${num(sum(sq))}}{${sq.length}}=${num(m, 5)}`,
        ),
        second
          ? t(
              'Each bar is a squared miss. At w = 3 they add to 14 over five days.',
              '每根柱子是一次误差的平方。w 为 3 时五根柱子之和为 14。',
            )
          : t(
              `Here A scores ${clean(m)}. Model B stays at 9 because all four errors are 3. A lower score wins.`,
              `现在 A 得 ${clean(m)}。B 的四项误差都是 3，得分始终是 9。分数越低越好。`,
            ),
      );
    }
    case 'gradient-descent': {
      const a = input(t('Learning rate', '学习率'), second ? 0.001 : 0.003, 0, 0.003, 0.0001),
        xs = [2];
      if (second) {
        const down = 2 - a.x * oneWeight.slope(2),
          up = 2 + a.x * oneWeight.slope(2),
          at = 2714 / 900;
        return result(
          a,
          t(
            'The slope at 2 is negative. Does moving right raise or lower this loss at first?',
            '在 2 处斜率为负。向右挪一点，损失会怎么变？',
          ),
          t('Subtract or add the slope?', '减斜率，还是加斜率？'),
          bars(
            [t('Subtract', '减'), t('Start', '起点'), t('Add', '加')],
            [down, 2, up].map((n) => Math.abs(n - at)),
            4,
          ),
          math(
            `w − ηL′ = ${clean(down)}   ·   w + ηL′ = ${clean(up)}`,
            String.raw`w-\eta L'(w)=${num(down, 5)}`,
            String.raw`w+\eta L'(w)=${num(up, 5)}`,
          ),
          t(
            'Bar height is the distance to the minimum at w ≈ 3.016. Starting at 2 with slope −914, subtracting a small positive multiple moves right. Make the learning rate too large and you can overshoot.',
            '柱高是到最低点 w ≈ 3.016 的距离。从 2 出发，斜率为 −914。减去斜率乘一个小正数会向右走，学习率太大会走过头。',
          ),
          clean(a.x, 4),
        );
      }
      for (let i = 0; i < 3; i++) {
        const w = xs.at(-1)!;
        xs.push(w - a.x * oneWeight.slope(w));
      }
      const ratio = Math.abs(1 - a.x * 900);
      return result(
        a,
        t(
          'Try one step on paper. Which side of the minimum do you land on?',
          '先手算一步。落在最低点的哪一侧？',
        ),
        t('Three steps from w = 2', '从 w = 2 走三步'),
        slots([0, 1, 2, 3], xs, [1, 2, 3]),
        math(
          `w′ = 2 − ${clean(a.x, 4)} × (−914) = ${clean(xs[1]!)}`,
          String.raw`w'=w-\eta L'(w)`,
          String.raw`2-${num(a.x, 4)}(-914)=${num(xs[1]!, 5)}`,
        ),
        t(
          `The bottom is at 2714 / 900 ≈ 3.016. Each step multiplies the distance to it by ${clean(ratio)}. A factor below 1 draws you closer, above 1 drives you away.`,
          `最低点在 2714 / 900 ≈ 3.016。每走一步，到它的距离就乘 ${clean(ratio)}。系数小于 1 会靠近，大于 1 会远离。`,
        ),
        clean(a.x, 4),
      );
    }
    case 'yes-or-no': {
      const a = input(
        second ? t('Chance of yes', '预测“会来”的概率') : score,
        second ? 0.1 : 0,
        second ? 0.1 : -5,
        second ? 0.9 : 5,
        second ? 0.1 : 0.5,
      );
      const p = second ? a.x : sigmoid(a.x);
      return result(
        a,
        t(
          'Suppose the answer is yes. Which probability enters the loss?',
          '假设顾客回来了。该把哪个概率送进损失函数？',
        ),
        t('Two outcomes, one guess', '两种结果，一次预测'),
        bars([t('Yes', '会来'), t('No', '不来')], [p, 1 - p], 1, true),
        math(
          `p ≈ ${clean(p)}   ·   −log(p) ≈ ${clean(-Math.log(p))}`,
          second ? String.raw`p=${num(p, 5)}` : String.raw`p=\sigma(${a.x})\approx ${num(p, 5)}`,
          String.raw`L=-\ln p\approx ${num(-Math.log(p), 5)}`,
        ),
        t(
          'At score zero both outcomes get 50%. A small probability on the observed outcome makes the loss large.',
          '得分为零，两种结果各占 50%。实际结果分到的概率越小，损失越大。',
        ),
      );
    }
    case 'softmax':
    case 'sampling': {
      const scale = lesson === 'sampling',
        a = input(
          scale ? t('Temperature', '温度') : t('Add to all scores', '所有分数都加上'),
          scale ? (second ? 0.2 : 1) : second ? 0 : 10,
          scale ? 0.1 : -10,
          scale ? 2 : 10,
          scale ? 0.1 : 1,
        );
      const scores = [2, 1, 0].map((s) => (scale ? s / a.x : s + a.x)),
        probs = softmax(scores);
      return result(
        a,
        scale
          ? t(
              'Compare the gap between two logits before and after division.',
              '比较除法前后两个分数的差距。',
            )
          : t(
              'Factor the common exponential out of the top and bottom.',
              '把分子分母都有的指数因子提出来。',
            ),
        scale
          ? t('One set of scores, different draws', '相同分数，不同抽样')
          : t('Shift all the scores', '把分数一起平移'),
        bars(format(scores), probs, 1, true),
        math(
          `softmax(${seq(scores)}) ≈ ${seq(probs)}`,
          scale
            ? String.raw`p_i=\frac{e^{s_i/T}}{\sum_j e^{s_j/T}}`
            : String.raw`p_i=\frac{e^{s_i+c}}{\sum_j e^{s_j+c}}`,
          String.raw`\mathbf p\approx ${col(probs.map((p) => chance(p)))}`,
        ),
        scale
          ? second
            ? t(
                'Suppose the first choice is factually wrong. A lower temperature makes that error more likely in this example.',
                '假设第一项的说法有误。在这个例子里，温度越低，这个错误反而越容易被选中。',
              )
            : t(
                'The starting scores are 2, 1, 0. Raising temperature reduces their gaps after division and softens the distribution. Very small probabilities use powers of ten.',
                '原始分数是 2、1、0。温度越高，除完的差距越小，分布越平缓。极小概率用科学记数法显示。',
              )
          : t(
              'Adding the same number multiplies every exponential by the same factor. It cancels in the fraction. At score zero the numerator is 1.',
              '同时加上相同的数，每个指数项都乘上相同因子，分子分母能约掉它。得分为零时分子是 1。',
            ),
      );
    }
    case 'overfitting': {
      const a = input(t('Polynomial degree', '多项式次数'), second ? 1 : 6, 1, 6),
        s = bendyFit(a.x);
      return result(
        a,
        t('Which days were used to pick the curve?', '哪些日子参与了选曲线？'),
        t('Mean absolute error in cups', '平均绝对误差（杯）'),
        bars([t('7 known', '已知 7 天'), t('6 new', '新 6 天')], [s.train, s.test], 10),
        math(
          t(
            `Known ≈ ${clean(s.train, 2)}    ·    New ≈ ${clean(s.test, 2)}`,
            `已知 ≈ ${clean(s.train, 2)}    ·    新数据 ≈ ${clean(s.test, 2)}`,
          ),
          String.raw`\mathrm{MAE}_{7}\approx ${num(s.train, 2)}`,
          String.raw`\mathrm{MAE}_{6}\approx ${num(s.test, 2)}`,
        ),
        second
          ? t(
              'Choosing a curve by the orange bar makes those six days validation data. Set aside fresh days for the final test.',
              '如果看橙色柱子选曲线，这六天就参与了验证。最后测试需要另留新数据。',
            )
          : t(
              'Compare degrees 1 and 6. The curve that touches all seven known dots misses the new ones by more on average.',
              '比较 1 次和 6 次曲线。穿过全部七个已知点的曲线，在新数据上平均误差更大。',
            ),
      );
    }
    case 'neuron': {
      if (second) {
        const a = input(t('Bias', '偏置'), 1, -5, 5);
        return result(
          a,
          t('Which term has no input attached to it?', '哪一项没有乘输入？'),
          t('Move the intercept', '调节截距'),
          {
            type: 'curve',
            f: (x) => 3 * x + 10 + a.x,
            low: 0,
            high: 25,
            min: 0,
            max: 95,
            x: 20,
            shift: -a.x,
          },
          math(
            `[3, 10] · [20, 1] + (${clean(a.x)}) = ${70 + a.x}`,
            String.raw`z=\mathbf w^\top\mathbf x+b`,
            String.raw`70+(${a.x})=${70 + a.x}`,
          ),
          t(
            'The first input varies along the horizontal axis. Hold the second at 1. The dashed line uses zero bias. A bias changes every score by the same amount.',
            '横轴是第一个输入，第二个输入固定为 1。虚线的偏置为 0。改变偏置，所有分数都平移相同的量。',
          ),
        );
      }
      const a = input(t('Weekend indicator', '周末标记'), 1, 0, 1);
      const scoreValue = dot([20, a.x], [3, 10]) + 1;
      return result(
        a,
        t(
          'Pair each input with one weight. How often does the bias enter?',
          '每个输入配一个权重。偏置要加几次？',
        ),
        t('One linear unit', '一个线性单元'),
        flow([60, 10 * a.x, scoreValue], ['20 × 3', `${a.x} × 10`, t('Sum + 1', '求和 + 1')]),
        math(
          `20 × 3 + ${a.x} × 10 + 1 = ${scoreValue}`,
          String.raw`z=3x_1+10x_2+1`,
          String.raw`60+10\cdot${a.x}+1=${scoreValue}`,
        ),
        t(
          'The weekday and weekend differ by ten cups. Add the bias once. A later activation can change this score.',
          '工作日和周末的预测相差十杯。偏置只加一次。后续激活函数还能改变分数。',
        ),
      );
    }
    case 'activation': {
      const a = input('x', second ? -1 : -5, -6, 6, 0.5);
      const f = (n: number) => (second ? 3 * relu(2 * n + 1) + 4 : relu(n));
      return result(
        a,
        t(
          'What happens just to either side of the input that makes the ReLU argument zero?',
          '找出让 ReLU 括号内等于零的输入。再看看两侧。',
        ),
        t('Find the bend', '找到转折处'),
        { type: 'curve', f, low: -6, high: 6, min: second ? 0 : -2, max: second ? 45 : 7, x: a.x },
        math(
          second
            ? `3 × ReLU(2x + 1) + 4 = ${clean(f(a.x))}`
            : `max(0, ${clean(a.x)}) = ${clean(relu(a.x))}`,
          second ? String.raw`f(x)=3\max(0,2x+1)+4` : String.raw`f(x)=\max(0,x)`,
          String.raw`f(${a.x})=${num(f(a.x))}`,
        ),
        second
          ? t(
              'Removing ReLU gives the straight line 6x + 7. Here the left arm is flat until x reaches −0.5.',
              '拿掉 ReLU 就得到直线 6x + 7。这里左边一直是平的，直到 x 达到 −0.5。',
            )
          : t(
              'ReLU passes positive numbers through. Every negative input lands at zero.',
              '正输入原样通过 ReLU，负输入都得到零。',
            ),
      );
    }
    case 'layers': {
      const a = input(t('Input pair', '输入对'), second ? 2 : 3, 0, 3),
        left = Math.floor(a.x / 2),
        right = a.x % 2,
        { h1, h2, out: v } = xorNet(left, right);
      return result(
        a,
        t(
          'Evaluate the two hidden units separately. Only the second one subtracts 1 before ReLU.',
          '分别算两个隐藏单元。只有第二个在激活前减 1。',
        ),
        second
          ? t('Inside a hidden layer', '隐藏层里有什么？')
          : t('An XOR network', '一个异或网络'),
        { type: 'fork', x: left, y: right, h1, h2, out: v },
        math(
          second
            ? `[a, b] = [${left}, ${right}]  →  [h₁, h₂] = [${h1}, ${h2}]  →  ${v}`
            : `out = ${h1} − 2 × ${h2} = ${v}`,
          second
            ? String.raw`${vec([left, right])}\longrightarrow ${vec([h1, h2])}`
            : String.raw`y=h_1-2h_2`,
          String.raw`y=${h1}-2\cdot${h2}=${v}`,
        ),
        t(
          'h₁ = ReLU(a + b). h₂ = ReLU(a + b − 1). These two intermediate numbers are computed inside the network. The training labels only specify the final result here.',
          'h₁ = ReLU(a + b)，h₂ = ReLU(a + b − 1)。两个中间量由网络算出来，这里的训练标签只指定最终结果。',
        ),
        seq([left, right]),
      );
    }
    case 'backprop': {
      if (second) {
        const a = input(t('Store h', '保存 h'), 0, 0, 1);
        return result(
          a,
          t(
            'Cover the number h on the forward path. What would you have to calculate again?',
            '把前向路径里的 h 挡住。你得重新算什么？',
          ),
          t('Save a value or repeat a multiply', '保留数值，还是再乘一次？'),
          flow(
            [a.x ? '6' : '3 × 2', '6 × 8', 48],
            [
              a.x ? t('Read h', '读取 h') : t('Rebuild h', '重算 h'),
              t('Multiply', '相乘'),
              '∂L/∂w₂',
            ],
          ),
          math(
            a.x
              ? t('Read h = 6   →   6 × 8 = 48', '读取 h = 6   →   6 × 8 = 48')
              : t('Rebuild h = 3 × 2   →   6 × 8 = 48', '重算 h = 3 × 2   →   6 × 8 = 48'),
            a.x ? 'h=6' : String.raw`h=3\cdot2=6`,
            String.raw`\frac{\partial L}{\partial w_2}=8h=48`,
          ),
          t(
            'With w₁ = 3, x = 2 and w₂ = 4, the prediction is 24. The loss (24 − 20)² sends back 8. Either way you need h to multiply by 8. Rebuilding h costs one extra multiplication.',
            '取 w₁ = 3、x = 2、w₂ = 4，预测为 24。损失 (24 − 20)² 传回斜率 8。两种做法都要用 h 乘 8，重算 h 多一次乘法。',
          ),
          a.x ? t('Yes', '是') : t('No', '否'),
        );
      }
      const a = input('w₁', 3, 1, 4, 0.25),
        b = backprop(2, a.x, 4, 20);
      return result(
        a,
        t(
          'Hold h fixed. If w₂ rises by 1, how much does the prediction rise?',
          '先固定 h。w₂ 增加 1，预测值会增加多少？',
        ),
        t('Walk back a single link', '沿一条边倒着走'),
        {
          type: 'layers',
          values: format([b.h, b.out, b.loss]),
          names: ['h', 'out', loss],
          back: true,
          weights: [b.dH, b.dOut, 1],
        },
        math(
          `∂L/∂w₂ = 2(${b.out} − 20) × ${b.h} = ${b.dW2}`,
          String.raw`\frac{\partial L}{\partial w_2}=2(\hat y-y)h`,
          String.raw`=2(${b.out}-20)\cdot ${b.h}=${b.dW2}`,
        ),
        t(
          `h = 2 × ${a.x}. Then out = 4h. The loss is (out − 20)². Orange numbers give the slope of loss at each node. Save h or recompute it before multiplying.`,
          `h = 2 × ${a.x}，out = 4h，损失为 (out − 20)²。橙色数字是损失对各节点的斜率。乘之前可读取保存的 h，也能重算。`,
        ),
      );
    }
    case 'training-loop': {
      if (second) {
        const a = input(t('NumPy seed', 'NumPy 种子'), 2, 1, 7);
        const weight = firstDraws[a.x - 1]!;
        return result(
          a,
          t(
            'Separate the random starting point from what training does next.',
            '把随机起点和之后的训练分开看。',
          ),
          t('First three normal draws', '前三次正态抽样'),
          slots([0, 1, 2], weight, [0, 1, 2]),
          `default_rng(${a.x}).normal(size=3)`,
          t(
            'These are recorded NumPy draws rounded to three decimals. Change the seed and switch back. For repeatability also fix the environment and calls.',
            '这是 NumPy 抽样记录，保留三位小数。换个种子再换回来。复现时还要固定运行环境和调用过程。',
          ),
        );
      }
      const a = input(t('Step', '步骤'), 1, 1, 4),
        b = backprop(2, 3, 4, 20);
      return result(
        a,
        t('What do you need before you can measure an error?', '要算误差，得先知道什么？'),
        t('One update in slow motion', '慢看一次更新'),
        {
          type: 'steps',
          values: [guessWord, loss, t('Slopes', '斜率'), t('Update', '更新')],
          active: a.x - 1,
        },
        math(
          [
            `2 × 3 × 4 = ${b.out}`,
            `(24 − 20)² = ${b.loss}`,
            `∂L/∂w₂ = 8 × 6 = ${b.dW2}`,
            `w₂′ = 4 − 0.01 × 48 = ${4 - 0.01 * b.dW2}`,
          ][a.x - 1]!,
          [
            String.raw`\hat y=w_2w_1x`,
            String.raw`L=(\hat y-y)^2`,
            String.raw`\dfrac{\partial L}{\partial w_2}=2(\hat y-y)h`,
            String.raw`w'_2=w_2-\eta\frac{\partial L}{\partial w_2}`,
          ][a.x - 1]!,
          [
            String.raw`4\cdot3\cdot2=${b.out}`,
            String.raw`(24-20)^2=${b.loss}`,
            String.raw`8\cdot6=${b.dW2}`,
            String.raw`4-0.01\cdot48=${4 - 0.01 * b.dW2}`,
          ][a.x - 1]!,
        ),
        t(
          'Follow the second weight through one training step. The gradient uses the prediction made before the update.',
          '跟着第二个权重走一轮。梯度计算使用更新之前的预测。',
        ),
      );
    }
    case 'images': {
      const a = input(t('Window column', '窗口起始列'), second ? 1 : 3, 0, 3);
      const image = range(3).map(() => range(6).map((i) => (i < 3 ? 0 : 1))),
        patch = image.map((r) => r.slice(a.x, a.x + 3));
      const kernel = range(3).map(() => [-1, 0, 1]);
      const v = patch.reduce((s, row) => s + row[2]! - row[0]!, 0);
      return result(
        a,
        t(
          'Move the window. Did the filter weights move with it?',
          '移动窗口时，权重是不是跟着走？',
        ),
        t('One filter across a row', '用一个卷积核扫一行'),
        { type: 'grid', a: patch, b: kernel, accent: a.x, value: String(v) },
        math(
          `3 × (${patch[0]![2]} − ${patch[0]![0]}) = ${v}`,
          String.raw`s=\sum_{r,c} K_{rc}X_{rc}`,
          String.raw`3(${patch[0]![2]}-${patch[0]![0]})=${v}`,
        ),
        t(
          'In this 6 × 6 image each row is 000111. The same nine weights give 16 values at stride 1 with no padding. Try column 3 to get a solid white patch.',
          '这幅 6 × 6 图的每行都是 000111。步长为 1，不填充，同样的九个权重给出 16 个值。移到第 3 列（从 0 数）看看全白区域。',
        ),
      );
    }
    case 'sequences': {
      if (second) {
        const a = input(t('Number of later steps', '后续步数'), 10, 1, 20);
        const steps = [0, 1, 2, 5, 10, 20].filter((n) => n < a.x).concat(a.x);
        const signal = 0.5 ** a.x;
        return result(
          a,
          t(
            'How many times does the first signal get multiplied on the way to the end?',
            '最初的信号传到最后要连乘几次？',
          ),
          t('One pulse, then silence', '一个脉冲，随后全是零'),
          bars(
            format(steps),
            steps.map((k) => 0.5 ** k),
            1,
            true,
          ),
          math(
            `0.5 ^ ${a.x} ≈ ${clean(signal, 8)}`,
            String.raw`h_{1+k}=h_1\left(\tfrac12\right)^k`,
            String.raw`2^{-${a.x}}\approx ${num(signal, 8)}`,
          ),
          t(
            'Bar labels count later steps. With no new input the state halves at each step. A change in the first state also has this diminishing effect on the last. Other recurrent weights can preserve or amplify a signal.',
            '柱子下方是又走了几步。后续输入为零，状态每步减半。最初状态的变动对最后状态的影响也按这个比例减弱。换别的循环权重，信号也可能保留或放大。',
          ),
        );
      }
      const a = input(t('Old-state multiplier', '旧状态乘数'), 0.5, 0, 1.2, 0.1);
      const v = fade([1, 0, 0, 0, 0], a.x);
      return result(
        a,
        t(
          'After the initial 1, every later input is zero. Follow only the old state.',
          '开头的 1 以后输入全是零。只跟踪旧状态。',
        ),
        t('When does a signal fade?', '什么时候信号会衰减？'),
        bars(['1', '2', '3', '4', '5'], v, Math.max(1, ...v)),
        math(
          `h₃ = ${a.x} × ${a.x} = ${clean(v[2]!)}`,
          String.raw`h_3=\alpha^2 h_1`,
          String.raw`${a.x}^2=${num(v[2]!, 4)}`,
        ),
        t(
          'This toy recurrence keeps one number. Below 1 the signal shrinks, at 1 it persists, above 1 it grows. Real hidden states can mix many such directions.',
          '这个简化递推只存一个数。系数小于 1 时信号减弱，等于 1 时保留，大于 1 时增强。实际隐藏状态可以混合许多方向。',
        ),
      );
    }

    case 'next-word': {
      if (second) {
        const a = input(t('Draws', '抽取次数'), 3, 1, 7);
        const row = followers('the cat sat on the mat the cat ran');
        const drawn = ['the'];
        const draws = [0.3, 0.2, 0.6, 0.7, 0.9, 0.13, 0.94];
        for (let i = 0; i < a.x; i++) {
          const next = row.get(drawn.at(-1)!)!;
          let r = draws[i]! * sum([...next.values()]);
          for (const [token, count] of next) {
            r -= count;
            if (r < 0) {
              drawn.push(token);
              break;
            }
          }
        }
        const previous = drawn.at(-2)!,
          last = drawn.at(-1)!,
          options = row.get(previous)!;
        return result(
          a,
          t(
            'Which word becomes the next input as soon as the model makes a choice?',
            '模型刚选出的词，下一步会用在哪里？',
          ),
          t('Feed the choice back in', '把刚抽出的词送回去'),
          slots(range(drawn.length), drawn, [a.x - 1, a.x]),
          math(
            `P(${last} | ${previous}) = ${options.get(last)} / ${sum([...options.values()])}`,
            String.raw`P(\mathrm{${last}}\mid\mathrm{${previous}})`,
            String.raw`=\dfrac{${options.get(last)}}{${sum([...options.values()])}}`,
          ),
          t(
            'We replay fixed draws from the pair counts in “the cat sat on the mat the cat ran”. Each sampled word selects the next row. A GPT can use much more of the text each time.',
            '这里用固定的随机数，按 the cat sat on the mat the cat ran 中的词对频数逐个抽取。每个新词都决定查表的下一行。GPT 每次可以利用更长的上文。',
          ),
        );
      }
      const a = input(t('Extra “the mat” pairs', '再加几对 the mat'), 0, 0, 4);
      const corpus = 'the cat sat on the mat the cat ran' + ' the mat'.repeat(a.x);
      const row = followers(corpus).get('the')!,
        n = sum([...row.values()]),
        hits = row.get('mat')!;
      return result(
        a,
        t('Only count positions immediately after “the”.', '只数紧跟在 the 后面的位置。'),
        t('A tiny next-word table', '一张小小的下词表'),
        bars(['cat', 'mat'], [row.get('cat')! / n, hits / n], 1, true),
        math(
          `P(mat | the) = ${hits}/${n} ≈ ${clean(hits / n)}`,
          String.raw`P(\mathrm{mat}\mid\mathrm{the})`,
          String.raw`=\frac{${hits}}{${n}}\approx ${num(hits / n, 4)}`,
        ),
        t(
          'This model counts adjacent pairs. After choosing a word it can use that word’s row for the next draw. A Transformer can use a longer history.',
          '这个模型数相邻词对。抽出一个词后，就能用它的那一行接着抽。Transformer 能用上更长的历史。',
        ),
      );
    }
    case 'tokens': {
      if (second) {
        const a = input(t('Chunk size', '每块字符数'), 3, 1, 5);
        const symbols = 'strawberry'.split(''),
          parts = range(Math.ceil(symbols.length / a.x)).map((k) =>
            symbols.slice(k * a.x, (k + 1) * a.x).join(''),
          );
        const counts = parts.map((w) => w.split('r').length - 1);
        return result(
          a,
          t('Does one piece always equal one letter?', '一个片段总是对应一个字母吗？'),
          t('Count characters inside pieces', '数清每块里的字母'),
          slots(
            parts,
            counts,
            range(parts.length).filter((i) => counts[i]),
          ),
          `${parts.join(' | ')}  →  ${sum(counts)} × r`,
          t(
            'This is an invented split into fixed-size chunks. The count of r stays at three. A learned tokenizer can split the same word differently.',
            '这里按固定长度分块演示。r 的总数始终是三个。学出来的分词器可能有不同切法。',
          ),
        );
      }
      const a = input(t('Merges completed', '已合并次数'), 0, 0, 2);
      let words = ['cat', 'cats', 'car'].map((w) => [...w]);
      for (let n = 0; n < a.x; n++) words = mergePair(words, pairCounts(words)[0]![0]);
      const all = pairCounts(words),
        top = all[0]!;
      return result(
        a,
        t(
          'Count only neighbors inside each word. Recount after each merge.',
          '只数同一个词里相邻的片段。每次合并后重新计数。',
        ),
        t('Learn merges on cat, cats, car', '在 cat、cats、car 上学合并'),
        bars(
          all.map(([key]) => key),
          all.map(([, n]) => n),
          3,
        ),
        words.map((row) => row.join('·')).join('   /   '),
        top[1] < 2
          ? t(
              'No pair repeats. The classroom rule stops here.',
              '没有重复的词对了。本例在这里停止。',
            )
          : t(
              `The most frequent pair is “${top[0]}”, seen ${top[1]} times. See which pairs remain after joining it.`,
              `最多的是“${top[0]}”，出现 ${top[1]} 次。合并后再看看还剩哪些组合。`,
            ),
      );
    }
    case 'embeddings': {
      if (second) {
        const a = input(t('Second coordinate of larger', 'larger 的第二个坐标'), 2, 0, 6);
        const start = [4, 1],
          other = [4, a.x],
          third = [0, 6];
        return result(
          a,
          t(
            'Try “a ___ room” and “a ___ fee”. Which words can occupy both gaps?',
            '试试 a ___ room 和 a ___ fee。哪些词能填进这两个空？',
          ),
          t('Shared contexts, different meanings', '语境相似，词义不同'),
          slots(['smaller', 'larger', 'slept'], [seq(start), seq(other), seq(third)], [0, 1]),
          math(
            `‖smaller − larger‖₂ = √((4 − 4)² + (1 − ${a.x})²) = ${Math.abs(1 - a.x)}`,
            String.raw`d=\lVert u-v\rVert_2`,
            String.raw`\sqrt{0^2+(1-${a.x})^2}=${num(Math.abs(1 - a.x))}`,
          ),
          t(
            'These are invented vectors. Opposites can appear in the same contexts during training. Short distance here only says the two rows are close. It cannot tell you whether their meanings agree.',
            '这里用假设的向量。训练时，反义词也可能常常出现在相似的语境里。这里距离短只表示两行靠近，不能据此判断词义是否相同。',
          ),
        );
      }
      const a = input(t('Row ID', '行号'), 1, 0, 2);
      const words = ['cat', 'dog', 'car'],
        rows: [[number, number], [number, number], [number, number]] = [
          [4, 1],
          [4, 2],
          [1, 5],
        ],
        v = rows[a.x]!;
      return result(
        a,
        t(
          'Use the ID to find the row. Which numbers live inside the row?',
          '先用 ID 找到对应的一行。里面放了什么数？',
        ),
        t('Look up one row', '取出一行向量'),
        slots(words, rows.map(seq), [a.x]),
        math(
          `cat · ${words[a.x]} = [4, 1] · ${seq(v)} = ${dot(rows[0], v)}`,
          String.raw`\mathbf e_{\rm cat}^\top \mathbf e_{\rm ${words[a.x]}}`,
          String.raw`${vec(rows[0])}\cdot${vec(v)}=${dot(rows[0], v)}`,
        ),
        second
          ? t(
              'These rows are hand-picked. In learned tables even opposites can share contexts, as in “a ___ room”. Similar contexts can lead to nearby vectors.',
              '这里的数是手选的。学习时，反义词也可能出现在类似的语境，如“更___的房间”。相近的语境可能让向量靠近。',
            )
          : t(
              'The ID picks a row. Training from scratch can start with random entries and update them with gradients. These are hand-picked for arithmetic.',
              'ID 决定取哪一行。从零训练时，可以从随机值开始，用梯度更新。本例的数是为方便手算而选的。',
            ),
      );
    }
    case 'attention': {
      if (second) {
        const a = input(t('First value', '第一个值'), 0, 0, 3, 0.25);
        const parts = [0.8 * a.x, 0.15 * 4, 0.05 * 10];
        return result(
          a,
          t('A large coefficient multiplies what number?', '大权重究竟乘了多大的数？'),
          t('Fixed weights, changing values', '权重不变，值在变'),
          bars(['0.80 × ' + a.x, '0.15 × 4', '0.05 × 10'], parts, 2.4),
          math(
            `0.8 × ${a.x} + 0.15 × 4 + 0.05 × 10 = ${clean(sum(parts))}`,
            String.raw`o=\sum_i a_i v_i`,
            String.raw`0.8\cdot ${a.x}+0.6+0.5=${num(sum(parts), 4)}`,
          ),
          t(
            'Each bar is a term in one head’s weighted sum. At value 0 the largest weight contributes zero. Later projections and layers can change how this mixture affects a prediction.',
            '每根柱子都是单个头加权和中的一项。值为 0 时，最大的权重贡献也是 0。后续投影和网络层还会改变混合结果对预测的作用。',
          ),
        );
      }
      const a = input(t('Score for cat', 'cat 的分数'), 2, -2, 5, 0.5);
      const weights = softmax([a.x, 1, 0]),
        v = mix(weights, [
          [1, 0],
          [0, 1],
          [1, 1],
        ]);
      return result(
        a,
        t(
          'Look at the numbers used to mix the three value rows. What do they sum to?',
          '看看混合三行值的系数。它们加起来是多少？',
        ),
        t('One weighted mixture', '一次加权混合'),
        bars(['cat', 'sat', 'because'], weights, 1, true),
        math(
          `V = [1, 0], [0, 1], [1, 1]   →   ${seq(v)}`,
          String.raw`o=a^\top\! \begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}`,
          String.raw`o\approx ${vec(v)}`,
        ),
        t(
          'Softmax on three finite scores gives positive weights summing to one before rounding. The mixture describes one head at one step. Later layers can change the prediction.',
          '三个有限分数经 softmax 得到的权重都为正，舍入前之和为 1。图中只描述一个头的一步混合，后面的层还能改变预测。',
        ),
      );
    }
    case 'qkv': {
      if (!second) {
        const a = input(t('Second entry of key 2', '键 2 的第二个分量'), 2, 0, 3, 0.25);
        const scores = [3, 1 + 2 * a.x],
          weights = softmax(scores.map((n) => n / Math.sqrt(2))),
          out = mix(weights, [
            [2, 0],
            [1, 3],
          ]);
        return result(
          a,
          t(
            'Which row changes the match without changing the value being offered?',
            '改动哪一行可以改变匹配程度，同时保留提供的值？',
          ),
          t('One query compares two keys', '一个查询比较两个键'),
          bars(['[1, 1]', '[1, ' + a.x + ']'], weights, 1, true),
          math(
            `Q · K → ${seq(scores)}    ·    ${t('Mixture', '混合结果')} ≈ ${seq(out)}`,
            String.raw`qK^\top=${vec(scores)}`,
            String.raw`a^\top V\approx ${vec(out)}`,
          ),
          t(
            'Match Q = [1, 2] to the two keys below the bars. Divide by √2 and apply softmax. Those weights mix the same two values [2, 0] and [1, 3] each time.',
            '用 Q = [1, 2] 匹配柱子下方两个键。点积除以 √2，再做 softmax。每次用所得权重混合相同的两个值 [2, 0] 和 [1, 3]。',
          ),
        );
      }
      const a = input(t('Divide by √2', '除以 √2'), 1, 0, 1);
      const att = attend(1, undefined, !!a.x);
      return result(
        a,
        t(
          'A query asks for a match. Which vectors get compared and which ones get blended?',
          '查询要找匹配项。哪些向量参与比较？哪些向量参与混合？',
        ),
        t('One query, two keys', '一个查询，两个键'),
        bars(['the', 'cat'], att.weights, 1, true),
        math(
          `Q · K → ${seq(att.scores)}   ·   softmax(${seq(att.scaled)}) ≈ ${seq(att.weights)}`,
          String.raw`s=${a.x ? String.raw`\dfrac{${vec(att.scores)}}{\sqrt{2}}` : vec(att.scores)}`,
          String.raw`\operatorname{softmax}(s)\approx ${vec(att.weights)}`,
        ),
        t(
          'The query [1, 2] meets keys [1, 1] and [1, 2]. Scaling the two scores before softmax makes the result less extreme. The weights mix the values.',
          '查询 [1, 2] 与两个键 [1, 1]、[1, 2] 匹配。先缩放两个分数再做 softmax，分布就没那么极端。权重随后用于混合值。',
        ),
        a.x ? t('On', '开') : t('Off', '关'),
      );
    }
    case 'no-peeking': {
      if (!second) {
        const a = input(t('Fill future scores with', '把未来分数设为'), 1, 0, 1);
        const weights = softmax([2, 1, ...Array(2).fill(a.x ? -Infinity : 0)]);
        return result(
          a,
          t(
            'Does exp(0) vanish? Add up the two future weights.',
            'exp(0) 是零吗？把后两个位置的权重加起来。',
          ),
          t('What leaks past the mask?', '掩码漏掉了多少？'),
          bars(['the', 'cat', 'sat', 'down'], weights, 1, true),
          math(
            t('Future weight', '未来位置总权重') +
              ' ≈ ' +
              clean(100 * sum(weights.slice(2)), 2) +
              '%',
            String.raw`e^{${a.x ? String.raw`-\infty` : 0}}=${a.x ? 0 : 1}`,
            String.raw`a_3+a_4\approx ${num(100 * sum(weights.slice(2)), 2)}\%`,
          ),
          t(
            'We are reading cat. A future score of zero still adds exp(0) = 1 to the denominator. The limit of exp(s) as s falls toward −∞ is zero.',
            '读到 cat 时，未来分数填 0 仍会给分母贡献 exp(0) = 1。让 s 趋向 −∞，exp(s) 才趋向 0。',
          ),
          a.x ? '−∞' : '0',
        );
      }
      const a = input(t('Reading word', '读到第几个词'), second ? 3 : 2, 1, 4);
      const scores = [2, 1, 1, 0].map((s, i) => (i < a.x ? s : -Infinity));
      const weights = softmax(scores);
      return result(
        a,
        t(
          'Check the exponential of the number you put in a hidden slot.',
          '先算一算，遮住的位置填的数取指数后是多少？',
        ),
        t('Hide only future positions', '只遮住未来位置'),
        bars(['the', 'cat', 'sat', 'down'], weights, 1, true),
        math(
          '[' + scores.map((q) => (q === -Infinity ? '−∞' : q)).join(', ') + '] → ' + seq(weights),
          String.raw`s=${vec(scores.map((v) => (v === -Infinity ? String.raw`-\infty` : v)))}`,
          String.raw`a\approx ${col(weights.map((x) => chance(x)))}`,
        ),
        t(
          'Hold the raw scores [2, 1, 1, 0] fixed to isolate the mask. The current word can see itself. Future slots have zero weight because exp(−∞) = 0.',
          '为单看掩码的作用，这里固定分数 [2, 1, 1, 0]。当前词能看见自己。未来位置权重为零，因为 exp(−∞) = 0。',
        ),
      );
    }
    case 'transformer-block': {
      if (!second) {
        const a = input(t('Source row', '来源行'), 1, 1, 3);
        const x = [1, 2, 4],
          weights = [0.2, 0.3, 0.5],
          values = x.map((v, i) => (i === a.x - 1 ? v + 1 : v)),
          mix = dot([values[0]!, values[1]!], [0.2, 0.3]) + 0.5 * values[2]!;
        return result(
          a,
          t(
            'Which operation can carry a change from one row into another?',
            '哪个操作能把一行的变化传到别行？',
          ),
          t('Mix rows, then transform one row', '先混合多行，再做行内变换'),
          flow(
            [clean(values[a.x - 1]!), clean(mix), clean(relu(mix - 3))],
            [t('Edited value', '改动后的值'), t('Attention', '注意力'), t('MLP', '前馈')],
          ),
          math(
            `${seq(weights)} · ${seq(values)} = ${clean(mix)}   →   ReLU(${clean(mix)} − 3) = ${clean(relu(mix - 3))}`,
            String.raw`o=a^\top v=${num(mix)}`,
            String.raw`\max(0,${num(mix)}-3)=${num(relu(mix - 3))}`,
          ),
          t(
            'Start with values [1, 2, 4] and add 1 to one. One output row mixes all three with fixed weights. The toy feed-forward function works on that row alone. This isolates two operations and omits normalization and residuals.',
            '从 [1, 2, 4] 出发，只给一个值加 1。一个输出行按固定权重混合三行。简化前馈函数只处理该行。为单看这两个操作，这里略去归一化和残差。',
          ),
        );
      }
      const a = input(t('Block count', '块数'), second ? 12 : 1, 1, 12);
      return result(
        a,
        t(
          'Separate mixing across rows from processing the numbers within a row.',
          '把跨行混合和行内运算分开。',
        ),
        t('Follow the outer shape', '跟踪外部形状'),
        flow(
          ['6 × 4', '6 × 4', '6 × 4'],
          [t('In', '输入'), t('Attention', '注意力'), t('MLP out', '前馈输出')],
        ),
        math(
          `6 × 4  →  ${a.x} × [${t('block', '块')}]  →  6 × 4`,
          String.raw`X_0\in\mathbb R^{6\times4}`,
          String.raw`X_{${a.x}}\in\mathbb R^{6\times4}`,
        ),
        t(
          'Each of these blocks mixes rows with attention, then applies one feed-forward network separately to every row. Internal widths may expand. Each block returns to width 4 for the residual sum.',
          '这里每个块先用注意力混合行，再对每一行分别应用同一前馈网络。内部宽度可以增大。为了做残差相加，块的输出宽度回到 4。',
        ),
      );
    }
    case 'train-tiny-gpt': {
      const a = input(t('Updates completed', '已完成的更新次数'), second ? 14 : 1, 0, 14),
        v = lossLog[a.x]!;
      return result(
        a,
        t(
          'Which quantity is averaged before you take the exponential?',
          '取指数之前，先对什么量求了平均？',
        ),
        t('Held-out loss by log entry', '各次记录的留出损失'),
        {
          type: 'curve',
          low: 0,
          high: 14,
          min: 3,
          max: 8,
          f: (n) =>
            lossLog[Math.min(14, Math.floor(n))]! * (1 - (n % 1)) +
            lossLog[Math.min(14, Math.ceil(n))]! * (n % 1),
          x: a.x,
        },
        math(
          `exp(−${v}) ≈ ${clean(Math.exp(-v), 5)} ≈ 1 / ${clean(Math.exp(v), 1)}`,
          String.raw`p_{\rm geom}=e^{-${v}}`,
          String.raw`\approx ${num(Math.exp(-v), 5)}\approx\dfrac{1}{${num(Math.exp(v), 1)}}`,
        ),
        t(
          'Each dot is a log entry. The first follows update 1, then 1,001, 2,001 and so on through 13,001. The last follows update 14,000. Exponentiating the mean loss gives perplexity. Its reciprocal is the geometric mean probability of the observed tokens.',
          '每个点是一条记录。第一条在更新 1 次后写入，随后是 1,001、2,001 次，依此类推到 13,001 次，最后一条是 14,000 次。平均损失取指数得到困惑度。它的倒数是模型为实际出现的词元分配的概率的几何平均数。',
        ),
        String(updatesAt(a.x, lossLog.length)),
      );
    }
    case 'chat-assistant': {
      const a = input(t('Messages supplied', '传入消息数'), second ? 3 : 1, 1, 3);
      const names = [t('User', '用户'), t('Assistant', '助手'), t('User', '用户')],
        msg = ['2 + 2?', '4', '× 3?'];
      return result(
        a,
        t(
          'Read only the text the application supplies. What might naturally follow it?',
          '只看应用传来的文本。后面可能自然接什么？',
        ),
        t('Build a chat prompt', '拼出一段对话输入'),
        slots(names, msg, range(a.x)),
        msg.slice(0, a.x).join('   →   '),
        second
          ? t(
              'The app combines role markers and turns into a prompt. At three messages, the earlier 4 tells the model what “multiply that” refers to.',
              '应用把角色标记和消息拼成提示词。传三条消息时，前面的 4 说明“再乘”指什么。',
            )
          : t(
              'A bare question could begin a worksheet. A role marker and chat training can make an answer a more likely continuation.',
              '单独一道问题也可以是练习册的开头。角色标记和对话训练可以让回答变得更可能。',
            ),
      );
    }
    case 'using-llms':
    case 'limits': {
      if (lesson === 'limits' && !second) {
        const a = input(t('Score for 312', '312 的分数'), 4, 0, 6, 0.5);
        const p = softmax([2, a.x]);
        return result(
          a,
          t(
            'The shop sold 32, 43, 62, 74 and 91 cups. Add those numbers before looking at the model.',
            '销量是 32、43、62、74、91 杯。先自己相加，再看模型。',
          ),
          t('Could the likely answer be wrong?', '高概率答案也会错吗？'),
          bars(['302', '312'], p, 1, true),
          math(
            `P(312) = exp(${a.x}) / (exp(2) + exp(${a.x})) ≈ ${clean(p[1]!)}`,
            String.raw`P(312)=\frac{e^{${a.x}}}{e^2+e^{${a.x}}}`,
            String.raw`\approx ${num(p[1]!, 4)}`,
          ),
          t(
            'In this invented two-answer model each total is one token. The correct total stays at 302 even when the score for 312 rises. A score measures a preference in this context. Check the arithmetic separately.',
            '这里假设只有两个备选答案，每个合计数各占一个词元。312 的分数再高，正确合计仍是 302。分数反映模型在此处的偏好，计算还得单独核对。',
          ),
        );
      }
      if (lesson === 'using-llms' && !second) {
        const a = input(t('Price coordinate', '价格坐标'), 3, 0, 4);
        const scores = [0, 5 * a.x + 1, a.x + 5];
        return result(
          a,
          t(
            'Which note scores highest? Does it actually contain the answer?',
            '哪条笔记得分最高？里面真有答案吗？',
          ),
          t('Three notes and a query', '三条笔记和一个查询'),
          bars([t('Hours', '时间'), t('Price', '价格'), t('Recipe', '配料')], scores, 21),
          math(
            `[0, ${a.x}, 1]  →  ${seq(scores)}`,
            String.raw`q=${vec([0, a.x, 1])}`,
            String.raw`Dq^\top=${col(scores)}`,
          ),
          t(
            'Our note rows are [5,0,0], [0,5,1] and [0,1,5]. The app ranks dot products and puts selected text in the prompt. A price for tea says nothing about delivery charges.',
            '三行分别是 [5,0,0]、[0,5,1]、[0,1,5]。应用按点积排名，再把选中的文字放进提示词。茶价无法说明配送费。',
          ),
        );
      }
      const a = input(t('Days included', '计入天数'), lesson === 'limits' ? 4 : 5, 1, 5),
        values = sales.slice(0, a.x),
        s = sum(values);
      return result(
        a,
        t(
          'Check the inputs independently. Which step performs the arithmetic?',
          '单独核对输入。哪一步真正做了运算？',
        ),
        lesson === 'limits'
          ? t('Audit a confident total', '核对一个笃定的合计')
          : t('A call to a calculator', '调用计算器'),
        slots(
          range(5).map((i) => i + 1),
          [...sales],
          range(a.x),
        ),
        math(
          values.join(' + ') + ' = ' + s,
          String.raw`S_{${a.x}}=\sum_{i=1}^{${a.x}}x_i`,
          String.raw`${values.join('+')}=${s}`,
        ),
        lesson === 'limits'
          ? t(
              `A confident reply claims the five days total 302. With ${a.x} of the five entries the sum is ${s}. Check the source and all five entries. Tone cannot validate them.`,
              `有条回答很肯定地说五天合计 302。这里取 ${a.x} 天得到 ${s}。得核对原始资料和五条记录，语气无法验证它们。`,
            )
          : t(
              'The model requests a sum. The external program adds the supplied values. Leaving a day out still produces a valid sum for the shorter list.',
              '模型请求求和，外部程序负责把传入的数加起来。少传一天，计算仍能完成，算出的却是较短列表的和。',
            ),
      );
    }
    default:
      throw Error('Unknown review question ' + key);
  }
}
// NumPy 1.26.4. Three standard normal draws for each default_rng(seed).
const firstDraws = [
  [0.345584, 0.821618, 0.330437],
  [0.189053, -0.522748, -0.413064],
  [2.040919, -2.555665, 0.418099],
  [-0.651791, -0.174717, 1.663724],
  [-0.801931, -1.324359, -0.248362],
  [1.053116, 1.776491, -2.553292],
  [0.00123, 0.298746, -0.274138],
];
// Fixed English corpus, seed 17. See tests/recall.test.ts for the independent replay.
export const compareRun = [
  [0, 0.121356867, 0.127180504, 2.393274808, 2.40062283],
  [5, 0.276197948, 0.236290139, 1.361544311, 1.238192242],
  [10, 0.42812675, 0.221360002, 0.984615308, 0.810268377],
  [15, 0.580962771, 0.163538041, 0.806204036, 0.596660149],
  [20, 0.743509219, 0.08394099, 0.748338692, 0.487597151],
  [25, 0.86196963, 0.051247346, 0.776864986, 0.431353206],
  [30, 0.917953554, 0.02613643, 0.845209494, 0.404380846],
  [35, 0.947537781, 0.013104063, 0.90549809, 0.389525572],
  [40, 0.962590944, 0.010769614, 0.962581099, 0.381433504],
] as const;
