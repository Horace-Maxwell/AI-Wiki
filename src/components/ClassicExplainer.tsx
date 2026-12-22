import { useMemo, useState } from 'react';
import {
  alike,
  closest,
  far,
  fitLine,
  fitMargin,
  gini,
  growTree,
  layouts,
  leaves,
  makeMarks,
  marginAt,
  nearest,
  principal,
  recentre,
  score,
  spread,
  walk,
  type Layout,
  type Likeness,
  type Mark,
  type Spot,
} from '../lib/classic-ml';
import { seeded, sigmoid } from '../lib/lesson-nets';
import { show, showFine } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

type Method = 'line' | 'near' | 'tree' | 'margin';
type Tool = 'ask' | 'blue' | 'orange' | 'erase';
const SIDE = 480;
const CELLS = 48;
const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const groupInk = ['var(--blue)', 'var(--rust)', 'var(--green)', 'var(--purple)', 'var(--muted)'];
const X = (v: number) => Number((((v + 1) * SIDE) / 2).toFixed(1));
const Y = (v: number) => Number((((1 - v) * SIDE) / 2).toFixed(1));
const n2 = (v: number) => showFine(v, 2);
const par = (v: number) => (n2(v).startsWith('−') ? `(${n2(v)})` : n2(v));
/** Four decimals, because it may be multiplied by a hundred. */
const close4 = (v: number) => (v < 0 ? `(${showFine(v, 4)})` : showFine(v, 4));
const pct = (a: number, b: number) => (b ? `${Math.round((a / b) * 100)}%` : '–');
const grid = Array.from({ length: CELLS * CELLS }, (_, i): Spot => [
  -1 + ((i % CELLS) + 0.5) * (2 / CELLS),
  1 - (Math.floor(i / CELLS) + 0.5) * (2 / CELLS),
]);

const copy = {
  en: {
    data: 'Dots',
    layouts: {
      groups: 'Two groups',
      moons: 'Two moons',
      ring: 'Ring',
      corners: 'Opposite corners',
    } as Record<Layout, string>,
    clear: 'Clear all',
    more: 'New dots',
    tool: 'Press the square to',
    tools: {
      ask: 'Ask about a spot',
      blue: 'Add blue',
      orange: 'Add orange',
      erase: 'Erase',
    } as Record<Tool, string>,
    method: 'Method',
    methods: {
      line: 'Logistic regression',
      near: 'Nearest neighbours',
      tree: 'Decision tree',
      margin: 'Support vector machine',
    } as Record<Method, string>,
    says: {
      line: 'Finds one straight line. The further a spot is from the line, the surer the answer.',
      near: 'Learns nothing in advance. To answer, it finds the closest training dots and lets them vote.',
      tree: 'Asks yes-or-no questions about one number at a time. Each question cuts a region in two, straight across or straight down.',
      margin:
        'Looks for the border with the widest strip beside it, kept as empty as possible. Only the dots on or inside that strip, or on the wrong side, hold the border in place.',
    } as Record<Method, string>,
    plane: 'Dots, the colour each region gets, and the spot being asked about',
    legend:
      'Filled dots are for training. Hollow dots are held back: the method never sees them, so they show how it does on something new. The cross is the spot being asked about.',
    strip: 'Thin lines mark the edges of the strip. Ringed dots hold the border in place.',
    k: 'Neighbours that vote',
    depth: 'Most questions in a row',
    border: 'Border',
    borders: { line: 'Straight', curve: 'Curved' } as Record<Likeness, string>,
    strict: 'Strictness C',
    strictNote:
      'High C: few dots may lie inside the strip, so it gets narrow. Low C: a wider strip, with more exceptions allowed.',
    need: 'Add training dots of both colours first.',
    train: 'Training dots right',
    test: 'Held-back dots right',
    gap: 'Much better on the training dots than on the held-back ones: it may have memorised details that do not carry over. This is overfitting.',
    poor: 'It gets many training dots wrong too: this method, with these settings, is too simple for this pattern. This is underfitting.',
    table: 'Held-back dots in detail',
    said: ['Said blue', 'Said orange'],
    were: ['Really blue', 'Really orange'],
    precision: (a: number, b: number, v: string) =>
      `Precision for blue: of ${b} called blue, ${a} really are: ${v}`,
    recall: (a: number, b: number, v: string) =>
      `Recall for blue: of ${b} blue dots, ${a} were found: ${v}`,
    why: 'Why this answer?',
    across: 'Across',
    up: 'Up',
    here: (side: string) => `At this spot the answer is ${side}.`,
    blue: 'blue',
    orange: 'orange',
    lineSum: 'Weight × across + weight × up + bias:',
    lineBend: 'The sigmoid turns that into the chance of blue:',
    vote: (b: number, o: number) => `Closest training dots: ${b} blue, ${o} orange.`,
    tie: 'A tie counts as orange here.',
    distance: 'distance',
    question: (axis: number, cut: string) => `Is ${axis ? 'up' : 'across'} at most ${cut}?`,
    yes: 'yes',
    no: 'no',
    box: (b: number, o: number, m: string) => `${b} blue, ${o} orange (impurity ${m})`,
    last: 'The last box decides by majority.',
    boxes: (n: number) =>
      `This tree cuts the square into ${n} region${n > 1 ? 's' : ''}. At each step it picks the question that leaves the two sides least mixed. Impurity measures the mix: 0 is one colour only, 0.5 is half and half.`,
    marginSum: 'Add the pulls of all ringed dots and the bias:',
    pulls: (b: string, o: string, bias: string, sum: string) =>
      `blue ${b} + orange ${o} + bias ${bias} = ${sum}`,
    marginSign: 'Above 0 is blue, below 0 is orange. The edges of the strip are at 1 and −1.',
    holding: (n: number, all: number) =>
      `${n} of ${all} training dots hold the border. Remove any other dot and the border stays where it is.`,
    strongest: 'Strongest pulls here',
    likeness: {
      line: 'A dot’s pull here is its strength × (across × across + up × up), taken between that dot and this spot. Above 0 it pulls towards blue, below 0 towards orange, so with a straight border a dot can even pull towards the other colour.',
      curve:
        'A dot’s pull here is its strength × a closeness that is 1 at the dot itself and fades to 0 with distance. It always pulls towards its own colour. This is what lets the border curve (the kernel trick).',
    } as Record<Likeness, string>,
    bare: 'Take the colours away',
    bareText:
      'Often nobody has labelled the data. These two methods use the same dots as above, held-back ones included, without knowing their colours.',
    task: 'Task',
    tasks: ['Find groups (k-means)', 'Find the main direction (PCA)'],
    groups: 'Groups',
    step: [
      '1. Give each dot to its nearest centre',
      '2. Move each centre to the middle of its dots',
    ],
    run: 'Repeat until nothing moves',
    restart: 'New starting centres',
    rounds: (n: number) => `${n} rounds done`,
    total: 'Total squared distance to the centres',
    settled: 'Nothing moves any more.',
    kmeansNote:
      'Each step lowers the total or leaves it unchanged, so it must stop. But where it stops depends on the starting centres, and you choose the number of groups.',
    plane2: 'The same dots without their colours',
    pcaNote: (a: string, b: string) =>
      `The long line is the direction in which the dots are most spread out: it carries ${a} of the spread, and the short one ${b}. Sliding every dot onto the long line turns two numbers per dot into one and loses as little spread as possible.`,
    slide: 'Slide the dots onto the long line',
    few: 'Add at least 5 dots first.',
  },
  zh: {
    data: '数据点',
    layouts: { groups: '两群', moons: '两个月牙', ring: '圆环', corners: '对角' } as Record<
      Layout,
      string
    >,
    clear: '全部清空',
    more: '换一批点',
    tool: '点方块时',
    tools: { ask: '询问一个位置', blue: '添加蓝点', orange: '添加橙点', erase: '擦除' } as Record<
      Tool,
      string
    >,
    method: '方法',
    methods: { line: '逻辑回归', near: 'K 近邻', tree: '决策树', margin: '支持向量机' } as Record<
      Method,
      string
    >,
    says: {
      line: '找一条直线。离直线越远，回答就越有把握。',
      near: '事先什么也不学。要回答时，找出最近的几个训练点，让它们投票。',
      tree: '每次只拿一个数来问“是或否”。每个问题把一块区域横着或竖着切成两半。',
      margin:
        '找两侧空白带最宽的那条边界，并尽量不让点落进带子里。只有落在空白带边上、带子里面或站错边的点，才会影响边界的位置。',
    } as Record<Method, string>,
    plane: '数据点、每块区域被判成的颜色，以及正在询问的位置',
    legend:
      '实心点用来训练。空心点是留出来的：方法从没见过它们，所以能看出它面对新数据时表现如何。十字是正在询问的位置。',
    strip: '细线是空白带的两条边。带圈的点决定了边界的位置。',
    k: '几个邻居投票',
    depth: '最多连问几个问题',
    border: '边界',
    borders: { line: '直的', curve: '弯的' } as Record<Likeness, string>,
    strict: '严格程度 C',
    strictNote: 'C 大：尽量不让点落进空白带，所以带子较窄。C 小：允许更多例外，带子较宽。',
    need: '请先添加两种颜色的训练点。',
    train: '训练点答对',
    test: '留出的点答对',
    gap: '训练点的成绩比留出的点好很多：它可能把一些不通用的细节也背了下来。这就是过拟合。',
    poor: '连训练点也错了不少：在当前设置下，这个方法对这种图案来说太简单了。这就是欠拟合。',
    table: '留出的点：详细结果',
    said: ['判成蓝', '判成橙'],
    were: ['其实是蓝', '其实是橙'],
    precision: (a: number, b: number, v: string) =>
      `蓝色的精确率：判成蓝的 ${b} 个里，真是蓝的有 ${a} 个，${v}`,
    recall: (a: number, b: number, v: string) =>
      `蓝色的召回率：${b} 个蓝点里，找出了 ${a} 个，${v}`,
    why: '为什么这样回答？',
    across: '横向',
    up: '纵向',
    here: (side: string) => `这个位置的回答是${side}。`,
    blue: '蓝色',
    orange: '橙色',
    lineSum: '权重 × 横向 + 权重 × 纵向 + 偏置：',
    lineBend: 'Sigmoid 把它变成“是蓝色”的概率：',
    vote: (b: number, o: number) => `最近的训练点：蓝 ${b} 个，橙 ${o} 个。`,
    tie: '这里规定，平票算橙色。',
    distance: '距离',
    question: (axis: number, cut: string) => `${axis ? '纵向' : '横向'}不超过 ${cut} 吗？`,
    yes: '是',
    no: '否',
    box: (b: number, o: number, m: string) => `蓝 ${b} 个，橙 ${o} 个（不纯度 ${m}）`,
    last: '最后一格里哪种颜色多，就回答哪种。',
    boxes: (n: number) =>
      `这棵树把方块切成 ${n} 块。每一步都挑一个问题，让切开后的两边尽量不混杂。不纯度衡量混杂的程度：只有一种颜色是 0，各占一半是 0.5。`,
    marginSum: '把所有带圈的点的拉力和偏置加起来：',
    pulls: (b: string, o: string, bias: string, sum: string) =>
      `蓝 ${b} + 橙 ${o} + 偏置 ${bias} = ${sum}`,
    marginSign: '大于 0 判蓝，小于 0 判橙。空白带的两条边分别是 1 和 −1。',
    holding: (n: number, all: number) =>
      `${all} 个训练点里，有 ${n} 个决定了边界。去掉其他任何一个点，边界都不动。`,
    strongest: '这里拉力最大的点',
    likeness: {
      line: '一个点在这里的拉力 = 它的强度 ×（横向 × 横向 + 纵向 × 纵向），用那个点和这个位置的坐标来算。大于 0 拉向蓝色，小于 0 拉向橙色，所以边界是直线时，一个点也可能拉向另一种颜色。',
      curve:
        '一个点在这里的拉力 = 它的强度 × 接近程度。接近程度在那个点上是 1，离得越远越接近 0。它总是拉向自己的颜色。边界因此可以弯曲，这就是核技巧。',
    } as Record<Likeness, string>,
    bare: '把颜色拿掉',
    bareText:
      '很多时候，数据根本没人标过。下面两种方法用的还是上面那些点，包括留出的点，但不知道它们的颜色。',
    task: '任务',
    tasks: ['分组（K 均值）', '找主方向（PCA）'],
    groups: '分几组',
    step: ['1. 每个点归给最近的中心', '2. 每个中心移到自己那些点的正中间'],
    run: '重复，直到不再移动',
    restart: '换一组起始中心',
    rounds: (n: number) => `已完成 ${n} 轮`,
    total: '各点到中心的距离平方和',
    settled: '已经不再移动了。',
    kmeansNote:
      '每一步都只会让总和变小或不变，所以一定会停下来。但停在哪里取决于起始中心，分几组也要由人来定。',
    plane2: '同样的点，去掉了颜色',
    pcaNote: (a: string, b: string) =>
      `长线是这些点散得最开的方向，占全部离散程度的 ${a}，短线占 ${b}。把每个点滑到长线上，两个数就变成一个数，而且损失的离散程度最少。`,
    slide: '把点滑到长线上',
    few: '请先添加至少 5 个点。',
  },
};

/** Segments where a field crosses a level, one grid square at a time. */
function contour(f: (at: Spot) => number, level: number) {
  const size = 60;
  const at = (i: number) => -1 + (2 * i) / size;
  const values = Array.from({ length: size + 1 }, (_, r) =>
    Array.from({ length: size + 1 }, (_, c) => f([at(c), at(r)]) - level),
  );
  let path = '';
  for (let r = 0; r < size; r++)
    for (let c = 0; c < size; c++) {
      const corner = [
        [c, r],
        [c + 1, r],
        [c + 1, r + 1],
        [c, r + 1],
      ] as const;
      const cuts = corner.flatMap(([x, y], i) => {
        const [x2, y2] = corner[(i + 1) % 4]!;
        const a = values[y]![x]!;
        const b = values[y2]![x2]!;
        if (a > 0 === b > 0) return [];
        const t = a / (a - b);
        return [`${X(at(x + t * (x2 - x)))} ${Y(at(y + t * (y2 - y)))}`];
      });
      for (let i = 0; i + 1 < cuts.length; i += 2) path += `M${cuts[i]}L${cuts[i + 1]}`;
    }
  return path;
}

const startCentres = (marks: readonly Mark[], k: number, seed: number): Spot[] => {
  const random = seeded(seed);
  const pool = [...marks];
  return Array.from({ length: Math.min(k, pool.length) }, () => {
    const m = pool.splice(Math.floor(random() * pool.length), 1)[0]!;
    return [m.x, m.y];
  });
};

export default function ClassicExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [layout, setLayout] = useState<Layout>('groups');
  const [seed, setSeed] = useState(1);
  const [marks, setMarks] = useState(() => makeMarks('groups'));
  const [tool, setTool] = useState<Tool>('ask');
  const [method, setMethod] = useState<Method>('line');
  const [k, setK] = useState(5);
  const [depth, setDepth] = useState(3);
  const [border, setBorder] = useState<Likeness>('line');
  const [strict, setStrict] = useState(1);
  const [at, setAt] = useState<Spot>([0.1, 0.25]);

  const train = useMemo(() => marks.filter((m) => !m.test), [marks]);
  const test = useMemo(() => marks.filter((m) => m.test), [marks]);
  const ready = train.some((m) => m.side) && train.some((m) => !m.side);
  const model = useMemo(() => {
    if (!ready) return undefined;
    if (method === 'line') return { method, ...fitLine(train) } as const;
    if (method === 'tree') return { method, tree: growTree(train, depth) } as const;
    if (method === 'margin') return { method, margin: fitMargin(train, border, strict) } as const;
    return { method } as const;
  }, [ready, train, method, depth, border, strict]);
  /** Share of blue between 0 and 1; more than a half means blue. */
  const blueness = useMemo(() => {
    return (spot: Spot) => {
      if (!model) return 0.5;
      if (model.method === 'line')
        return sigmoid(model.w[0] * spot[0] + model.w[1] * spot[1] + model.b);
      if (model.method === 'tree') {
        const leaf = walk(model.tree, spot).at(-1)!;
        return leaf.blue / leaf.count;
      }
      if (model.method === 'margin') return sigmoid(2 * marginAt(model.margin, spot));
      const near = nearest(train, spot, k);
      return near.filter((m) => m.side).length / near.length;
    };
  }, [model, train, k]);
  const guess = (spot: Spot): 0 | 1 => (blueness(spot) > 0.5 ? 1 : 0);
  const field = useMemo(() => grid.map(blueness), [blueness]);
  const edges = useMemo(
    () =>
      model?.method === 'margin'
        ? [-1, 1].map((level) => contour((s) => marginAt(model.margin, s), level))
        : [],
    [model],
  );
  const done = score(train, guess);
  const held = score(test, guess);
  const trainRate = done.right / done.count;
  const testRate = held.count ? held.right / held.count : undefined;
  const saidBlue = held.blueRight + held.blueWrong;
  const areBlue = held.blueRight + held.orangeWrong;
  const voters = nearest(train, at, k);
  const colour = (side: number) => (side ? t.blue : t.orange);

  const load = (next: Layout, s = seed) => {
    setLayout(next);
    setMarks(makeMarks(next, s));
    reset(makeMarks(next, s), groups, draw);
  };
  const press = (x: number, y: number) => {
    const spot: Spot = [Math.round(x * 100) / 100, Math.round(y * 100) / 100];
    if (tool === 'ask') return setAt(spot);
    const next =
      tool === 'erase'
        ? marks.filter((m) => m !== nearest(marks, spot, 1)[0] || far(m, spot) > 0.1)
        : [
            ...marks,
            { x: spot[0], y: spot[1], side: tool === 'blue' ? 1 : 0, test: false } as Mark,
          ];
    setMarks(next);
    reset(next, groups, draw);
  };

  // Second half: the same dots without colours.
  const [task, setTask] = useState(0);
  const [groups, setGroups] = useState(2);
  const [draw, setDraw] = useState(3);
  const [centres, setCentres] = useState<Spot[]>(() => startCentres(makeMarks('groups'), 2, 3));
  const [group, setGroup] = useState<number[]>();
  const [rounds, setRounds] = useState(0);
  const [flat, setFlat] = useState(false);
  function reset(on: readonly Mark[], count: number, s: number) {
    setCentres(startCentres(on, count, s));
    setGroup(undefined);
    setRounds(0);
  }
  const assigned = marks.map((m) => closest(centres, m));
  const same = !!group && group.every((g, i) => g === assigned[i]);
  const moved = group ? recentre(marks, centres, group) : centres;
  const settled =
    same && moved.every((c, i) => Math.hypot(c[0] - centres[i]![0], c[1] - centres[i]![1]) < 1e-12);
  const repeat = () => {
    let now = centres;
    let own = assigned;
    let count = rounds;
    for (let i = 0; i < 200; i++) {
      const next = recentre(marks, now, own);
      count++;
      const still = next.every((c, j) => c[0] === now[j]![0] && c[1] === now[j]![1]);
      now = next;
      own = marks.map((m) => closest(now, m));
      if (still) break;
    }
    setCentres(now);
    setGroup(own);
    setRounds(count);
  };
  const main = useMemo(() => (marks.length > 2 ? principal(marks) : undefined), [marks]);
  const allSpread = main ? main.sizes[0] + main.sizes[1] : 1;

  return (
    <div className="tx">
      <div className="tx-examples" role="group" aria-label={t.data}>
        {layouts.map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={name === layout}
            onClick={() => load(name)}
          >
            {t.layouts[name]}
          </button>
        ))}
        <button
          type="button"
          onClick={() => {
            setSeed(seed + 1);
            load(layout, seed + 1);
          }}
        >
          {t.more}
        </button>
        <button
          type="button"
          onClick={() => {
            setMarks([]);
            reset([], groups, draw);
          }}
        >
          {t.clear}
        </button>
      </div>
      <div className="ex-steps" role="group" aria-label={t.method}>
        {(Object.keys(t.methods) as Method[]).map((m) => (
          <button key={m} type="button" aria-pressed={m === method} onClick={() => setMethod(m)}>
            {t.methods[m]}
          </button>
        ))}
      </div>
      <p className="ex-task">{t.says[method]}</p>
      <div className="ex-field">
        <div className="ex-side">
          <Plane
            locale={locale}
            width={SIDE}
            height={SIDE}
            steps={[40, 40]}
            className="ex-plane ex-big"
            label={t.plane}
            onPress={(x, y) => press(x * 2 - 1, 1 - y * 2)}
          >
            {model &&
              field.map((p, i) => (
                <rect
                  key={i}
                  x={(i % CELLS) * 10}
                  y={Math.floor(i / CELLS) * 10}
                  width="10"
                  height="10"
                  fill={p > 0.5 ? BLUE : ORANGE}
                  fillOpacity={(0.08 + Math.abs(p - 0.5) * 0.5).toFixed(3)}
                />
              ))}
            {edges.map((d, i) => (
              <path key={i} d={d} stroke="var(--paper)" strokeWidth="3" fill="none" />
            ))}
            {model?.method === 'near' &&
              voters.map((m, i) => (
                <path
                  key={i}
                  d={`M${X(at[0])} ${Y(at[1])}L${X(m.x)} ${Y(m.y)}`}
                  stroke="var(--ink)"
                  strokeWidth="1.5"
                />
              ))}
            {marks.map((m, i) => (
              <circle
                key={i}
                cx={X(m.x)}
                cy={Y(m.y)}
                r={m.test ? 5 : 6}
                fill={m.test ? 'var(--paper)' : m.side ? BLUE : ORANGE}
                stroke={m.test ? (m.side ? BLUE : ORANGE) : 'var(--paper)'}
                strokeWidth={m.test ? 2.5 : 1.5}
              />
            ))}
            {model?.method === 'margin' &&
              model.margin.held.map((h, i) => (
                <circle
                  key={i}
                  cx={X(h.mark.x)}
                  cy={Y(h.mark.y)}
                  r="10"
                  fill="none"
                  stroke="var(--ink)"
                  strokeWidth="2"
                />
              ))}
            <path
              d={`M${X(at[0]) - 10} ${Y(at[1])}h20M${X(at[0])} ${Y(at[1]) - 10}v20`}
              stroke="var(--ink)"
              strokeWidth="4"
            />
          </Plane>
          <b>{t.tool}</b>
          <Choice
            name={t.tool}
            options={(Object.keys(t.tools) as Tool[]).map((x) => [x, t.tools[x]] as const)}
            value={tool}
            onChange={setTool}
          />
          <p className="tx-note">
            {t.legend}
            {method === 'margin' && ` ${t.strip}`}
          </p>
        </div>
        <div className="ex-side">
          {method === 'near' && (
            <Slider name={t.k} value={k} min={1} max={25} step={1} digits={0} onChange={setK} />
          )}
          {method === 'tree' && (
            <Slider
              name={t.depth}
              value={depth}
              min={1}
              max={10}
              step={1}
              digits={0}
              onChange={setDepth}
            />
          )}
          {method === 'margin' && (
            <>
              <b>{t.border}</b>
              <Choice
                name={t.border}
                options={(['line', 'curve'] as const).map((x) => [x, t.borders[x]] as const)}
                value={border}
                onChange={setBorder}
              />
              <b>{t.strict}</b>
              <Choice
                name={t.strict}
                options={[0.1, 1, 10, 100].map((c) => [c, String(c)] as const)}
                value={strict}
                onChange={setStrict}
              />
              <p className="tx-note">{t.strictNote}</p>
            </>
          )}
          {!model ? (
            <p>{t.need}</p>
          ) : (
            <>
              <p className="ex-scores">
                <span>
                  {t.train} <b>{pct(done.right, done.count)}</b>
                </span>
                <span>
                  {t.test} <b>{pct(held.right, held.count)}</b>
                </span>
              </p>
              {testRate !== undefined &&
                held.count >= 20 &&
                trainRate >= 0.8 &&
                trainRate - testRate >= 0.1 && <p>{t.gap}</p>}
              {trainRate < 0.8 && <p>{t.poor}</p>}
              <h2>{t.why}</h2>
              <p aria-live="polite">{t.here(colour(guess(at)))}</p>
              {model.method === 'line' && (
                <>
                  <p>{t.lineSum}</p>
                  <p className="ex-math">
                    {par(model.w[0])} × {par(at[0])} + {par(model.w[1])} × {par(at[1])} +{' '}
                    {par(model.b)} = <b>{n2(model.w[0] * at[0] + model.w[1] * at[1] + model.b)}</b>
                  </p>
                  <p>
                    {t.lineBend} <b>{n2(blueness(at))}</b>
                  </p>
                </>
              )}
              {model.method === 'near' && (
                <>
                  <p>
                    {t.vote(
                      voters.filter((m) => m.side).length,
                      voters.filter((m) => !m.side).length,
                    )}
                    {blueness(at) === 0.5 && ` ${t.tie}`}
                  </p>
                  <ul className="ex-votes">
                    {voters.slice(0, 8).map((m, i) => (
                      <li key={i}>
                        <i style={{ background: m.side ? BLUE : ORANGE }} /> {colour(m.side)} ·{' '}
                        {t.distance} {n2(far(m, at))}
                      </li>
                    ))}
                    {voters.length > 8 && <li>… +{voters.length - 8}</li>}
                  </ul>
                </>
              )}
              {model.method === 'tree' && (
                <>
                  <ol className="ex-walk">
                    {walk(model.tree, at).map((node, i) => (
                      <li key={i}>
                        <span className="tx-note">
                          {t.box(
                            node.blue,
                            node.count - node.blue,
                            show(gini(node.blue, node.count)),
                          )}
                        </span>
                        {node.split && (
                          <>
                            <br />
                            {t.question(node.split.axis, showFine(node.split.cut, 4))}{' '}
                            <b>{at[node.split.axis] <= node.split.cut ? t.yes : t.no}</b>
                          </>
                        )}
                      </li>
                    ))}
                  </ol>
                  <p>
                    {t.last} {blueness(at) === 0.5 && t.tie}
                  </p>
                  <p className="tx-note">{t.boxes(leaves(model.tree))}</p>
                </>
              )}
              {model.method === 'margin' &&
                (() => {
                  const { margin } = model;
                  const pulls = margin.held
                    .map((h) => ({
                      ...h,
                      here: h.pull * alike(margin.kind, [h.mark.x, h.mark.y], at),
                    }))
                    .sort((a, b) => Math.abs(b.here) - Math.abs(a.here));
                  const total = (side: number) =>
                    pulls.filter((p) => p.mark.side === side).reduce((s, p) => s + p.here, 0);
                  return (
                    <>
                      <p>{t.marginSum}</p>
                      <p className="ex-math">
                        {t.pulls(
                          par(total(1)),
                          par(total(0)),
                          par(margin.b),
                          n2(marginAt(margin, at)),
                        )}
                      </p>
                      <p>{t.marginSign}</p>
                      <b>{t.strongest}</b>
                      <ul className="ex-votes">
                        {pulls.slice(0, 4).map((p, i) => (
                          <li key={i}>
                            <i style={{ background: p.mark.side ? BLUE : ORANGE }} />{' '}
                            {colour(p.mark.side)} {par(p.pull)} ×{' '}
                            {close4(alike(margin.kind, [p.mark.x, p.mark.y], at))} = {n2(p.here)}
                          </li>
                        ))}
                      </ul>
                      <p className="tx-note">
                        {t.likeness[margin.kind]} {t.holding(margin.held.length, train.length)}
                      </p>
                    </>
                  );
                })()}
              <Slider
                name={t.across}
                value={at[0]}
                min={-1}
                max={1}
                step={0.01}
                digits={2}
                onChange={(v) => setAt([v, at[1]])}
              />
              <Slider
                name={t.up}
                value={at[1]}
                min={-1}
                max={1}
                step={0.01}
                digits={2}
                onChange={(v) => setAt([at[0], v])}
              />
            </>
          )}
        </div>
      </div>

      {model && held.count > 0 && (
        <section className="ex-confusion">
          <h2>{t.table}</h2>
          <table>
            <thead>
              <tr>
                <td />
                {t.said.map((x) => (
                  <th key={x} scope="col">
                    {x}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <th scope="row">{t.were[0]}</th>
                <td className="is-right">{held.blueRight}</td>
                <td>{held.orangeWrong}</td>
              </tr>
              <tr>
                <th scope="row">{t.were[1]}</th>
                <td>{held.blueWrong}</td>
                <td className="is-right">{held.orangeRight}</td>
              </tr>
            </tbody>
          </table>
          <p>
            {t.precision(held.blueRight, saidBlue, pct(held.blueRight, saidBlue))}
            <br />
            {t.recall(held.blueRight, areBlue, pct(held.blueRight, areBlue))}
          </p>
        </section>
      )}

      <section className="ex-field ex-bare">
        <svg
          viewBox={`0 0 ${SIDE} ${SIDE}`}
          className="ex-plane ex-big is-still"
          role="img"
          aria-label={t.plane2}
        >
          {task === 1 && main && (
            <>
              {main.sizes.map((size, i) => {
                const reach = 2 * Math.sqrt(Math.max(size, 0));
                const way: Spot = i ? [-main.way[1], main.way[0]] : main.way;
                const end = (s: number) =>
                  `${X(main.middle[0] + s * reach * way[0])} ${Y(main.middle[1] + s * reach * way[1])}`;
                return (
                  <path
                    key={i}
                    d={`M${end(-1)}L${end(1)}`}
                    stroke={i ? 'var(--faint)' : BLUE}
                    strokeWidth={i ? 3 : 5}
                  />
                );
              })}
            </>
          )}
          {marks.map((m, i) => {
            const along = main
              ? (m.x - main.middle[0]) * main.way[0] + (m.y - main.middle[1]) * main.way[1]
              : 0;
            const slid = task === 1 && flat && main;
            const x = slid ? main.middle[0] + along * main.way[0] : m.x;
            const y = slid ? main.middle[1] + along * main.way[1] : m.y;
            return (
              <g key={i}>
                {slid && (
                  <path
                    d={`M${X(m.x)} ${Y(m.y)}L${X(x)} ${Y(y)}`}
                    stroke="var(--line-strong)"
                    strokeWidth="1.5"
                  />
                )}
                <circle
                  cx={X(x)}
                  cy={Y(y)}
                  r="5.5"
                  fill={task === 0 && group ? groupInk[group[i]!] : 'var(--faint)'}
                  stroke="var(--paper)"
                />
              </g>
            );
          })}
          {task === 0 &&
            centres.map((c, i) => (
              <rect
                key={i}
                x={X(c[0]) - 10}
                y={Y(c[1]) - 10}
                width="20"
                height="20"
                transform={`rotate(45 ${X(c[0])} ${Y(c[1])})`}
                fill={groupInk[i]}
                stroke="var(--ink)"
                strokeWidth="3"
              />
            ))}
        </svg>
        <div className="ex-side">
          <h2>{t.bare}</h2>
          <p>{t.bareText}</p>
          <Choice
            name={t.task}
            options={t.tasks.map((x, i) => [i, x] as const)}
            value={task}
            onChange={setTask}
          />
          {marks.length < 5 ? (
            <p>{t.few}</p>
          ) : task === 0 ? (
            <>
              <b>{t.groups}</b>
              <Choice
                name={t.groups}
                options={[2, 3, 4, 5].map((n) => [n, String(n)] as const)}
                value={groups}
                onChange={(n) => {
                  setGroups(n);
                  reset(marks, n, draw);
                }}
              />
              <button type="button" disabled={same} onClick={() => setGroup(assigned)}>
                {t.step[0]}
              </button>
              <button
                type="button"
                disabled={!same || settled}
                onClick={() => {
                  setCentres(moved);
                  setRounds(rounds + 1);
                }}
              >
                {t.step[1]}
              </button>
              <button type="button" className="tx-add" disabled={settled} onClick={repeat}>
                {t.run}
              </button>
              <button
                type="button"
                onClick={() => {
                  setDraw(draw + 1);
                  reset(marks, groups, draw + 1);
                }}
              >
                {t.restart}
              </button>
              <p aria-live="polite">
                {t.rounds(rounds)}
                {group && (
                  <>
                    <br />
                    {t.total}: <b>{show(spread(marks, centres, group), 3)}</b>
                  </>
                )}
                {settled && (
                  <>
                    <br />
                    {t.settled}
                  </>
                )}
              </p>
              <p className="tx-note">{t.kmeansNote}</p>
            </>
          ) : (
            main && (
              <>
                <label className="ex-tick">
                  <input
                    type="checkbox"
                    checked={flat}
                    onChange={(e) => setFlat(e.target.checked)}
                  />{' '}
                  {t.slide}
                </label>
                <p>{t.pcaNote(pct(main.sizes[0], allSpread), pct(main.sizes[1], allSpread))}</p>
              </>
            )
          )}
        </div>
      </section>
    </div>
  );
}
