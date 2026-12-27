import type { Sign } from './notation';
import type { Locale } from './types';

type Pair = [number, number];
type Mark =
  | {
      type: 'box';
      bar: boolean;
      x: number;
      y: number;
      w: number;
      h: number;
      focus: boolean;
      outline: boolean;
    }
  | { type: 'point'; x: number; y: number; size: number; focus: boolean }
  | { type: 'line'; path: string; weight: number; focus: boolean; dash: boolean }
  | { type: 'label'; x: number; y: number; value: string; focus: boolean };
export type Sketch = { height: number; marks: Mark[]; caption: string };
const sequence = (n: number) => Array.from({ length: n }, (_, i) => i);
const asText = (n: string | number) => String(n).replaceAll('-', '−');

/** Every panel has its own small example. A fixed x range of 0..240
 * keeps both cases on the same scale. Positions are independent of text.
 * The caption carries the comparison when the picture cannot be seen. */
export function drawNotation(key: Sign, lang: Locale, alternate: boolean): Sketch {
  const t = (en: string, zh: string) => (lang === 'zh' ? zh : en);
  const b = alternate;
  const marks: Mark[] = [];
  const done = (height: number, caption: string) => ({ height, marks, caption });
  const box = (x: number, y: number, w: number, h: number, focus = false, outline = false) =>
    marks.push({ type: 'box', x, y, w, h, focus, outline, bar: false });
  const label = (x: number, y: number, n: string | number, focus = false) =>
    marks.push({ type: 'label', x, y, value: asText(n), focus });
  const point = (x: number, y: number, focus = false, size = 4) =>
    marks.push({ type: 'point', x, y, focus, size });
  const path = (points: Pair[], focus = false, weight = 1.5, dash = false) =>
    marks.push({
      type: 'line',
      path: points.map(([x, y], i) => (i ? 'L' : 'M') + x.toFixed(2) + ' ' + y.toFixed(2)).join(''),
      focus,
      weight,
      dash,
    });
  const line = (
    x: number,
    y: number,
    u: number,
    v: number,
    focus = false,
    weight = 1.5,
    dash = false,
  ) =>
    path(
      [
        [x, y],
        [u, v],
      ],
      focus,
      weight,
      dash,
    );
  const arrow = (x: number, y: number, u: number, v: number) => {
    line(x, y, u, v, true, 2);
    const a = Math.atan2(v - y, u - x);
    const wing = (d: number): Pair => [u - 7 * Math.cos(a + d), v - 7 * Math.sin(a + d)];
    path([wing(0.56), [u, v], wing(-0.56)], true, 2);
  };
  const cell = (x: number, y: number, n: string | number, focus = false, w = 34) => {
    box(x - w / 2, y - 15, w, 30, focus);
    label(x, y, n, focus);
  };
  const tile = (values: (string | number)[], active: number[], y = 25) => {
    const dx = Math.min(56, 222 / values.length);
    values.forEach((n, i) =>
      cell(120 + (i - (values.length - 1) / 2) * dx, y, n, active.includes(i), dx - 7),
    );
  };
  const result = (from: string | number, to: string | number, caption: string) => {
    cell(48, 26, from, false, 80);
    arrow(98, 26, 140, 26);
    cell(192, 26, to, true, 80);
    return done(52, caption);
  };
  const barPair = (
    values: Pair,
    max: number,
    names: [string, string],
    caption: string,
    percent = false,
  ) => {
    values.forEach((v, i) => {
      const y = 21 + i * 38;
      label(23, y, names[i]);
      marks.push({
        type: 'box',
        x: 50,
        y: y - 10,
        w: 126,
        h: 20,
        focus: false,
        outline: true,
        bar: true,
      });
      if (v > 0)
        marks.push({
          type: 'box',
          x: 50,
          y: y - 10,
          w: (126 * v) / max,
          h: 20,
          focus: key !== 'exponential' || i === Number(b),
          outline: false,
          bar: true,
        });
      label(206, y, percent ? Math.round(v * 100) + '%' : Number(v.toFixed(3)), true);
    });
    return done(80, caption);
  };
  const beforeAfter = (
    a: (number | string)[],
    c: (number | string)[],
    which: number,
    next: number,
    caption: string,
  ) => {
    tile(a, [which], 19);
    tile(c, [next], 85);
    const x = (i: number) => 120 + (i - (a.length - 1) / 2) * Math.min(56, 222 / a.length);
    arrow(x(which), 38, x(next), 65);
    return done(104, caption);
  };
  switch (key) {
    case 'transpose': {
      const n = b ? 9 : 2;
      [1, n, 3, 4].forEach((v, i) => {
        cell(37 + 39 * (i % 2), 25 + 36 * Math.floor(i / 2), v, i === 1);
        cell(164 + 39 * Math.floor(i / 2), 25 + 36 * (i % 2), v, i === 1);
      });
      arrow(100, 25, 140, 61);
      return done(
        86,
        t(
          `${n} moves from row 1, column 2 to row 2, column 1.`,
          `${n} 从第一行第二列移到了第二行第一列。`,
        ),
      );
    }
    case 'matrix':
    case 'times':
    case 'root':
    case 'integral': {
      const n =
        key === 'matrix'
          ? b
            ? 2
            : 3
          : key === 'times'
            ? b
              ? 5
              : 4
            : key === 'root'
              ? b
                ? 6
                : 3
              : b
                ? 4
                : 2;
      const h = key === 'matrix' ? (b ? 3 : 2) : key === 'root' ? n : 3;
      const u = key === 'matrix' ? 36 : key === 'root' ? 18 : 31;
      const x = 122 - (u * n) / 2;
      const y = 28;
      label(122, 12, n, true);
      label(x - 15, y + (h * u) / 2, h);
      for (const j of sequence(h))
        for (const i of sequence(n)) {
          const xx = x + i * u,
            yy = y + j * u;
          box(xx + 1, yy + 1, u - 2, u - 2, i === n - 1);
          if (key === 'matrix') label(xx + u / 2, yy + u / 2, 1 + i + j * n, i === n - 1);
        }
      return done(
        y + u * h + 5,
        key === 'matrix'
          ? t(
              `${h} rows, ${n} columns. All six entries are still here.`,
              `${h} 行 ${n} 列，六个数一个都没少。`,
            )
          : key === 'root'
            ? t(
                `A side of ${n} gives ${n * n} unit squares.`,
                `每边 ${n} 格，一共有 ${n * n} 个单位方格。`,
              )
            : t(
                `${h} rows of ${n} make ${n * h} unit squares.`,
                `每行 ${n} 格，${h} 行共 ${n * h} 格。`,
              ),
      );
    }
    case 'softmax': {
      const weight = Math.exp(b ? Math.log(3) : 0);
      const share = weight / (weight + 1);
      return barPair(
        [1 - share, share],
        1,
        ['1', '2'],
        b
          ? t('Three of the four parts go to the second entry.', '四份里，第二项分到三份。')
          : t('Equal scores split the whole in half.', '分数相等，各占一半。'),
        true,
      );
    }
    case 'given':
    case 'probability':
    case 'expectation':
    case 'fraction':
    case 'choose': {
      const win =
        key === 'given'
          ? 2
          : key === 'probability'
            ? b
              ? 3
              : 1
            : key === 'expectation' || key === 'choose'
              ? b
                ? 2
                : 1
              : 0;
      if (key === 'fraction') {
        const size = b ? 2 : 4;
        for (const j of sequence(12 / size)) {
          const w = (216 * size) / 12;
          box(12 + j * w + 1, 12, w - 2, 32, j === 0, true);
          for (const k of sequence(size)) point(12 + j * w + 9 + k * 18, 28, j === 0, 4.5);
          label(12 + (j + 0.5) * w, 59, size, j === 0);
        }
        return done(
          75,
          t(
            `Split 12 dots into ${12 / size} groups. Each gets ${size}.`,
            `12 个点分成 ${12 / size} 组，每组 ${size} 个。`,
          ),
        );
      }
      if (key === 'choose') {
        const pairs = b ? ['AB', 'AC', 'AD', 'BC', 'BD', 'CD'] : ['A', 'B', 'C', 'D'];
        pairs.forEach((s, i) =>
          cell(60 + 60 * (i % 3), 20 + 37 * Math.floor(i / 3), s, i === 0, 52),
        );
        return done(
          77,
          t(
            `There are ${pairs.length} ways to choose ${win} from four.`,
            `四选${win}，一共有 ${pairs.length} 种选法。`,
          ),
        );
      }
      for (let i = 0; i < 4; i++) {
        const x = 39 + 54 * i;
        const off = key === 'given' && b && i === 3;
        box(x - 22, 5, 44, 54, i < win, off);
        label(
          x,
          32,
          key === 'given'
            ? i < 2
              ? 'R'
              : 'B'
            : key === 'probability'
              ? i < win
                ? '♥'
                : '♣'
              : i < win
                ? 4
                : 0,
          i < win,
        );
        if (key === 'given' && i < 3) label(x + 11, 17, '⋆', true);
        if (off) line(x - 20, 57, x + 20, 7, true, 2.5);
      }
      const caption =
        key === 'given'
          ? b
            ? t(
                'Exclude the unstarred card. Two of three are red.',
                '去掉没星号的牌，剩下三张里有两张红牌。',
              )
            : t(
                'Two red cards among all four. B marks a black card.',
                '四张中有两张红牌。B 是黑牌。',
              )
          : key === 'probability'
            ? t(
                `${win} of the four equally likely cards show a heart.`,
                `四张等可能抽到的牌里，${win} 张是红桃。`,
              )
            : t(
                `${win * 4} points over four equally likely outcomes. Average payout ${win}.`,
                `四种等可能的结果合计 ${win * 4} 分，平均 ${win} 分。`,
              );
      return done(66, caption);
    }
    case 'partial':
    case 'gradient':
    case 'argmax':
    case 'argmin':
    case 'tanh':
    case 'sine':
    case 'cosine': {
      if (key === 'sine' || key === 'cosine') {
        const a = b ? Math.PI / 2 : 0,
          cx = 106,
          cy = 72,
          radius = 51;
        const x = cx + radius * Math.cos(a),
          y = cy - radius * Math.sin(a);
        path(
          sequence(65).map(
            (i) =>
              [
                cx + radius * Math.cos((i * Math.PI) / 32),
                cy - radius * Math.sin((i * Math.PI) / 32),
              ] as Pair,
          ),
        );
        line(36, cy, 179, cy);
        line(cx, 136, cx, 9);
        line(cx, cy, x, y, true, 2, true);
        label(193, cy, 'x');
        label(126, 12, 'y');
        const sin = key === 'sine';
        const val = +(sin ? Math.sin(a) : Math.cos(a)).toFixed(4);
        line(cx, cy, sin ? cx : x, sin ? y : cy, true, 5);
        point(x, y, true, 5);
        label(184, 27, `${sin ? 'y' : 'x'}=${val}`, true);
        return done(
          143,
          t(
            `The ${sin ? 'height' : 'horizontal coordinate'} is ${val}.`,
            `${sin ? '纵' : '横'}坐标是 ${val}。`,
          ),
        );
      }
      if (key === 'tanh') {
        const x = b ? -1 : 1;
        line(10, 62, 229, 62);
        line(120, 7, 120, 117);
        for (const y of [1, -1]) {
          line(37, 62 - y * 47, 228, 62 - y * 47, false, 1, true);
          label(18, 62 - y * 47, y);
        }
        path(
          sequence(97).map(
            (i) => [38 + i * 1.94, 62 - 47 * Math.tanh((38 + i * 1.94 - 120) / 31)] as Pair,
          ),
          true,
          2.5,
        );
        point(120 + 31 * x, 62 - 47 * Math.tanh(x), true, 5);
        line(120 + 31 * x, 62 - 47 * Math.tanh(x), 120 + 31 * x, 62, true, 1.5, true);
        label(120 + 31 * x, 62 + x * 14, x, true);
        return done(
          124,
          t(
            `At x = ${asText(x)}, tanh is about ${asText(Math.tanh(x).toFixed(3))}.`,
            `当 x = ${asText(x)}，双曲正切值约为 ${asText(Math.tanh(x).toFixed(3))}。`,
          ),
        );
      }
      if (key === 'argmax' || key === 'argmin') {
        const x = b ? 5 : 2,
          top = key === 'argmax';
        const curve = (u: number) => (top ? 19 + 3.2 * (u - x) ** 2 : 102 - 3.2 * (u - x) ** 2);
        path(
          sequence(85).map((i) => [15 + (30 * i) / 12, curve(i / 12)] as Pair),
          true,
          2.5,
        );
        line(15, curve(x), 225, curve(x));
        line(15 + 30 * x, curve(x), 15 + 30 * x, 116, true, 1.6, true);
        point(15 + 30 * x, curve(x), true, 5);
        [0, 2, 5, 7].forEach((v) => label(15 + 30 * v, 127, v, v === x));
        label(15 + 30 * x + (b ? -24 : 24), curve(x) + (top ? 18 : -18), '0');
        return done(
          142,
          t(
            `The ${top ? 'highest' : 'lowest'} point has value 0 at x = ${x}.`,
            `${top ? '最高' : '最低'}点的值是 0，取得它的 x 是 ${x}。`,
          ),
        );
      }
      const delta = key === 'partial',
        yOnly = delta && b;
      const x = delta ? 1 : b ? 2 : 1;
      const grad = yOnly ? 3 : 2 * x;
      const f = (v: number) => (yOnly ? 1 + 3 * v : v * v + 3);
      const xPos = (u: number) => 19 + 65 * u,
        yPos = (v: number) => 116 - 8.3 * v;
      line(19, 7, 19, 116);
      line(19, 116, 226, 116);
      path(
        sequence(61).map((i) => [xPos(i / 20), yPos(f(i / 20))] as Pair),
        false,
        2.2,
      );
      const u = x - 0.87,
        v = x + 0.87;
      line(xPos(u), yPos(f(x) - grad * (x - u)), xPos(v), yPos(f(x) + grad * (v - x)), true, 3.5);
      line(xPos(x), yPos(f(x)), xPos(x), 116, true, 1.35, true);
      point(xPos(x), yPos(f(x)), true, 5);
      label(xPos(x), 130, `${yOnly ? 'y' : 'x'}=${x}`, true);
      label(59, 20, `${t('slope', '斜率')} ${grad}`, true);
      return done(
        144,
        yOnly
          ? t('Fix x at 1. The slope in y is always 3.', '固定 x = 1，沿 y 方向的斜率恒为 3。')
          : t(
              `Fix y at 1. At x = ${x} the slope in x is ${grad}.`,
              `固定 y = 1，在 x = ${x} 处，沿 x 方向的斜率是 ${grad}。`,
            ),
      );
    }
    case 'norm': {
      const corner: Pair = [198, 121],
        origin: Pair = [117, 121],
        end: Pair = [198, 13];
      line(...origin, ...corner, !b, b ? 1.4 : 3, b);
      line(...corner, ...end, !b, b ? 1.4 : 3, b);
      line(...origin, ...end, b, b ? 3 : 1.4, !b);
      label(157, 134, 3, !b);
      label(215, 68, 4, !b);
      label(139, 65, 5, b);
      label(49, 66, b ? '5' : '3 + 4', true);
      return done(
        148,
        b
          ? t('The straight path has length 5.', '直线距离为 5。')
          : t('Across 3 and up 4 gives a path of length 7.', '向右走 3，再向上走 4，路程为 7。'),
      );
    }
    case 'sum':
    case 'product':
    case 'power': {
      const product = key !== 'sum',
        pow = key === 'power',
        n = (key === 'product' ? 3 : 2) + Number(b);
      const parts = sequence(n).map((i) => (pow ? 3 : i + 1));
      const answer = parts.reduce((a, x) => (product ? a * x : a + x));
      for (let i = 0; i < n; i++) {
        const x = 120 + (i - (n - 1) / 2) * 52;
        cell(x, 21, parts[i]!, i + 1 === n, 32);
        if (i) label(x - 26, 21, product ? '×' : '+');
      }
      return done(
        43,
        t(
          `${n} ${product ? 'factors' : 'terms'} give ${answer}.`,
          `${n} ${product ? '个因数相乘' : '项相加'}得到 ${answer}。`,
        ),
      );
    }
    case 'array':
    case 'maximum':
    case 'minimum':
    case 'index':
    case 'pairwise':
    case 'dot':
    case 'logarithm':
    case 'timescale': {
      if (key === 'array')
        return barPair(
          [2, b ? 3 : 1],
          3,
          ['A', 'B'],
          b ? t('B leads by 1.', 'B 领先 1 分。') : t('A leads by 1.', 'A 领先 1 分。'),
        );
      if (key === 'timescale') {
        const values: Pair = b ? [14, 50] : [8, 14];
        return barPair(
          values,
          50,
          ['2', '4'],
          t(
            'Inputs 2 and 4 share the same cost scale in both cases.',
            '输入为 2 和 4。两组都用同一把尺子比较代价。',
          ),
        );
      }
      if (key === 'dot' || key === 'pairwise') {
        if (key === 'dot' && !b)
          return result('2 × 3', 6, t('One multiplication gives 6.', '只需相乘一次，得到 6。'));
        const left = key === 'dot' ? [2, 1] : [2, 3],
          right = key === 'dot' ? [3, 4] : [4, b ? 0 : 5];
        const parts = left.map((v, i) => v * right[i]!);
        left.forEach((v, i) => {
          const y = 22 + 38 * i;
          cell(33, y, v);
          label(66, y, '×');
          cell(98, y, right[i]!, i === 1);
          arrow(124, y, 160, y);
          cell(191, y, parts[i]!, true, 48);
        });
        return done(
          81,
          key === 'dot'
            ? t('Add the products. The dot product is 10.', '把两项乘积相加，点积为 10。')
            : t(
                `Keep both results in place. The second is ${parts[1]}.`,
                `保留两个结果的位置。第二项是 ${parts[1]}。`,
              ),
        );
      }
      if (key === 'logarithm') {
        const arr = b ? [1, 2, 4, 8] : [1, 2, 4];
        arr.forEach((n, i) => {
          cell(27 + 62 * i, 22, n, i === arr.length - 1);
          if (i) arrow(47 + 62 * (i - 1), 22, 68 + 62 * (i - 1), 22);
        });
        return done(
          44,
          t(
            `${arr.length - 1} doublings take 1 to ${arr.at(-1)}.`,
            `从 1 开始，翻倍 ${arr.length - 1} 次得到 ${arr.at(-1)}。`,
          ),
        );
      }
      const max = key === 'maximum',
        idx = key === 'index';
      const values = idx ? [4, 7, 9] : [3, 7, b ? (max ? 9 : 1) : 4];
      const chosen = idx
        ? Number(b)
        : values.indexOf(max ? Math.max(...values) : Math.min(...values));
      tile(values, [chosen], 40);
      values.forEach((_, i) => label(64 + 56 * i, 11, i + 1, i === chosen));
      return done(
        61,
        t(
          `Position ${chosen + 1} holds ${values[chosen]}.`,
          `第 ${chosen + 1} 个位置上是 ${values[chosen]}。`,
        ),
      );
    }
    case 'intersection':
    case 'union':
    case 'subset':
    case 'belongs': {
      const left = key === 'subset' ? (b ? [1, 2] : [2]) : [1, 2];
      const right = key === 'subset' ? [1, 2] : key === 'belongs' ? [1, 2, 3] : [b ? 4 : 2, 3];
      let a = left;
      if (key === 'belongs') a = b ? [4] : [2];
      const result =
        key === 'union' ? [...new Set([...a, ...right])] : a.filter((n) => right.includes(n));
      const included = result.length === a.length;
      [a, right].forEach((row, i) => {
        for (const n of [1, 2, 3, 4])
          if (row.includes(n)) cell(45 + (n - 1) * 50, 21 + i * 39, n, result.includes(n));
      });
      // Empty intersections get a visible empty set. A single missing
      // member leaves a gap immediately below its original position.
      if (!result.length) {
        if (key === 'belongs') {
          box(178, 45, 34, 30, true, true);
          line(181, 72, 209, 48, true, 1.6);
        } else {
          label(120, 98, '∅', true);
        }
      }
      const members = result.sort().join(', ') || '∅';
      return done(
        !result.length && key === 'intersection' ? 112 : 81,
        key === 'subset'
          ? t('Every item in the top row has a match below.', '上排每个数都能在下排找到。')
          : key === 'belongs'
            ? included
              ? t('2 has a match.', '下排有 2。')
              : t('4 has no match.', '下排没有 4。')
            : key === 'union'
              ? t(`The union contains ${members}.`, `至少出现一次的数是 ${members}。`)
              : t(
                  members === '∅'
                    ? 'The rows have no number in common.'
                    : `Both rows contain ${members}.`,
                  members === '∅' ? '两排没有相同的数。' : `两排都有 ${members}。`,
                ),
      );
    }
    case 'variance':
    case 'abs':
    case 'hat':
    case 'floor':
    case 'ceil':
    case 'less':
    case 'more':
    case 'unequal': {
      const variance = key === 'variance',
        absolute = key === 'abs',
        hat = key === 'hat';
      const round = key === 'ceil' || key === 'floor';
      const base = round || absolute ? 0 : hat ? 5 : variance ? 2 : 3;
      const value = variance
        ? b
          ? 4
          : 3
        : absolute
          ? b
            ? -3
            : 3
          : hat
            ? b
              ? 6
              : 3
            : round
              ? b
                ? -2.7
                : 2.7
              : key === 'less'
                ? b
                  ? 3
                  : 2
                : key === 'more'
                  ? b
                    ? 3
                    : 4
                  : b
                    ? 4
                    : 2;
      const origin = round || absolute ? -4 : 0;
      const scale = (v: number) =>
        20 + (v - origin) * (round || absolute ? 25 : hat ? 100 / 3 : variance ? 50 : 100 / 3);
      const range = round || absolute ? 9 : variance ? 5 : 7;
      line(20, 40, 220, 40);
      for (const i of sequence(range)) {
        const v = i + origin,
          x = scale(v);
        line(x, 35, x, 45);
        if (!round || i % 2 === 0) label(x, 59, v, v === base);
      }
      if (round) {
        const dest = key === 'ceil' ? Math.ceil(value) : Math.floor(value);
        point(scale(value), 40, true);
        point(scale(dest), 40, false, 3);
        const x = scale(dest);
        label(x, 12, dest, true);
        line(x, 23, x, 31, true, 1.7);
        return done(
          74,
          t(
            `${asText(value)} rounds ${key === 'ceil' ? 'up' : 'down'} to ${asText(dest)}.`,
            `${asText(value)} 向${key === 'ceil' ? '上' : '下'}取整得到 ${asText(dest)}。`,
          ),
        );
      }
      if (variance) {
        const low = 4 - value;
        for (const x of [low, value]) point(scale(x), 40, true);
        line(scale(low), 23, scale(value), 23, true, 2);
        point(scale(2), 23, false, 3);
        return done(
          74,
          t(
            `Both values sit ${value - 2} from 2. Squaring gives ${(value - 2) ** 2}.`,
            `两边离均值 2 都有 ${value - 2} 个单位，平方后是 ${(value - 2) ** 2}。`,
          ),
        );
      }
      if (value !== base) arrow(scale(base), 25, scale(value), 25);
      point(scale(value), 40, true);
      return done(
        74,
        absolute
          ? t('The distance to zero is 3 on either side.', '不管在哪一侧，到零的距离都是 3。')
          : hat
            ? t(
                `The prediction is ${Math.abs(value - base)} ${value > base ? 'above' : 'below'} 5.`,
                `预测值比 5 ${value > base ? '高' : '低'} ${Math.abs(value - base)}。`,
              )
            : value === base
              ? t('The dot sits on the boundary.', '这个点正好落在边界上。')
              : t(
                  `${value} is ${value < base ? 'left' : 'right'} of 3.`,
                  `${value} 在 3 的${value < base ? '左' : '右'}侧。`,
                ),
      );
    }
    case 'brackets':
      return beforeAfter(
        [2, 5, 7],
        b ? [5, 2, 7] : [2, 5, 7],
        0,
        b ? 1 : 0,
        t(`2 is in position ${b ? 2 : 1}.`, `2 在第 ${b ? 2 : 1} 位。`),
      );
    case 'limit': {
      const x = b ? 5 : 2;
      arrow(17, 32, 95, 32);
      arrow(223, 32, 145, 32);
      cell(120, 32, x, true);
      label(32, 12, x - 0.1);
      label(208, 12, x + 0.1);
      return done(
        53,
        t(
          `As x approaches ${x} from either side, x + 1 approaches ${x + 1}.`,
          `让 x 从两侧靠近 ${x}，x + 1 就会靠近 ${x + 1}。`,
        ),
      );
    }
    case 'arrow': {
      const n = b ? 3 : 2;
      [n, 2 * n, 4 * n].forEach((x, i) => {
        cell(42 + i * 78, 24, x, i === 2);
        if (i) arrow(66 + (i - 1) * 78, 24, 97 + (i - 1) * 78, 24);
      });
      return done(48, t(`Twice ${2 * n} is ${4 * n}.`, `${2 * n} 翻倍是 ${4 * n}。`));
    }
    case 'exponential':
      return barPair(
        [1, Math.E],
        3,
        ['0', '1'],
        b
          ? t(
              'From x = 0 to x = 1 the output grows by a factor of e.',
              '从 0 到 1，输出乘了一个 e。',
            )
          : t('The reference value at zero is 1.', '零点处的参考值为 1。'),
      );
    case 'update':
      return result(b ? 3 : 5, b ? 1 : 3, t('Each step subtracts two.', '每次减去 2。'));
    case 'labelled':
      return result(3, b ? 7 : 5, t(`Add ${b ? 4 : 2} to the input.`, `输入加 ${b ? 4 : 2}。`));
    case 'unify':
      return result(
        'X',
        b ? 'b' : 'a',
        t('Use the same term in every slot named X.', '所有 X 都换成同一个项。'),
      );
    case 'repeated':
      return result(
        b ? 2 : 0,
        b ? 'aa' : 'ε',
        b
          ? t('Two steps each contribute one a.', '走两步，每步写一个 a。')
          : t('Zero steps give the empty path.', '零步对应空路径。'),
      );
    case 'identified':
      return result(b ? 7 : 4, '1', t('Divide by 3 and read the remainder.', '除以 3，看余数。'));
    case 'equality':
      return result(
        b ? '5 + 2' : '3 + 4',
        7,
        t('The two expressions give the same total.', '两种写法的总和都是 7。'),
      );
    case 'implication':
      return result(
        b ? 'x > 5' : 'x > 3',
        'x > 1',
        t('A guarantee in one direction.', '从左边可以推出右边。'),
      );
    case 'equivalent':
      cell(48, 26, 'x > 1', false, 80);
      cell(192, 26, b ? '−2x < −2' : '2x > 2', true, 85);
      arrow(98, 20, 140, 20);
      arrow(140, 32, 98, 32);
      return done(52, t('Each side gives the same set of solutions.', '两边的解集完全相同。'));
    case 'exists':
    case 'forall': {
      const n = key === 'forall' ? (b ? [0, 1, 2] : [1, 2]) : [2, 3];
      tile(n, key === 'forall' ? n.map((_, i) => i) : [Number(b)], 22);
      return done(
        45,
        key === 'forall'
          ? t('Each highlighted number passes the test.', '标出的数都符合条件。')
          : t(`${b ? 3 : 2} works, so the claim holds.`, `${b ? 3 : 2} 符合条件，命题成立。`),
      );
    }
    case 'negate':
    case 'both':
    case 'either': {
      const yes = t('T', '真'),
        no = t('F', '假');
      const value = !b;
      const a = key === 'both' ? yes : no;
      const c = key === 'negate' ? '¬' : key === 'both' ? '∧' : '∨';
      if (key === 'negate')
        return result(
          (b ? '¬¬' : '¬') + no,
          value ? yes : no,
          value
            ? t('Negating false gives true.', '否定假命题，得到真命题。')
            : t('Two negations restore false.', '连续否定两次，结果仍是假。'),
        );
      return result(
        a + ' ' + c + ' ' + (value ? yes : no),
        value ? yes : no,
        key === 'both'
          ? value
            ? t('Both conditions hold for 2.', '代入 2，两项都成立。')
            : t('The second condition fails for 2.', '代入 2，第二项不成立。')
          : value
            ? t('Only the second condition holds for 2.', '代入 2，只有第二项成立。')
            : t('Both conditions fail for 2.', '代入 2，两项都不成立。'),
      );
    }
    case 'conjunction':
      tile(b ? ['C₁', 'C₂', 'C₃'] : ['C₁', 'C₂'], b ? [0, 1, 2] : [0, 1]);
      return done(48, t('Every box must pass.', '每一项都必须成立。'));
    case 'independent': {
      // X and Y are independent fair bits. In B a third, independent bit
      // splits the population into two groups with the same proportions.
      const groups = b ? 2 : 1;
      for (const g of sequence(groups)) {
        const x0 = b ? 63 + 114 * g : 120;
        label(x0, 12, b ? 'Z = ' + g : t('All', '全体'), true);
        for (const r of [0, 1])
          for (const c of [0, 1]) {
            cell(x0 + (c - 0.5) * 46, 40 + r * 35, `${r},${c}`, c === 1, 41);
          }
      }
      return done(
        97,
        b
          ? t(
              'A third independent coin Z defines two groups. Each has four equally likely (X,Y) pairs.',
              '再独立抛一次硬币得 Z。按 Z 分组，每组里四种 (X,Y) 组合仍然等可能。',
            )
          : t(
              'Two fair coins. In either row X, half of the equally likely pairs have Y = 1.',
              '两枚公平硬币。每一行固定 X，等可能的组合中恰好一半的 Y 为 1。',
            ),
      );
    }
    case 'real':
      tile(b ? [2, -1, 4] : [2, -1], b ? [2] : [1]);
      return done(
        49,
        t(`${b ? 3 : 2} coordinates describe the point.`, `用 ${b ? 3 : 2} 个坐标描述这个点。`),
      );
    case 'approx':
      return result(
        '1/3',
        b ? '0.3333' : '0.33',
        t(`Rounded to ${b ? 4 : 2} decimal places.`, `保留 ${b ? 4 : 2} 位小数。`),
      );
  }
}
