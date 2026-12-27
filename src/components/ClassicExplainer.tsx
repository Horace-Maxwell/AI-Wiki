import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useState } from 'react';
import {
  far,
  gini,
  layouts,
  leaves,
  makeMarks,
  marginAt,
  nearest,
  principal,
  score,
  walk,
  type Layout,
  type Likeness,
  type Mark,
  type Spot,
} from '../lib/classic-ml';
import { seeded } from '../lib/lesson-nets';
import { show, showFine } from '../lib/lesson-math';
import {
  logisticMath,
  treeMath,
  kernelMath,
  clusterMath,
  nearestMath,
  projectionMath,
} from '../lib/boundary-equations';
import { MathLine, numberTex as num } from './studio/MathLine';
import Formula from './lesson/Formula';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

import {
  Boundary,
  DotExample,
  MiniMethods,
  QueryReadout,
  FocusPoint,
  FreshEvaluation,
  ink,
  cyan,
  amber,
} from './studio/BoundaryViews';
import {
  classify,
  trainBoundaries,
  validClassic,
  projectionAt,
  clusterFrames,
  X,
  Y,
  methods,
  type Method,
} from '../lib/boundary-study';
import { useLocaleCarry } from './studio/useLocaleCarry';
import { Playback } from './studio/ExperimentSteps';
import { RefreshCw, Trash2, ScanSearch, Play, Pause } from 'lucide-react';
import '../styles/classic-study.css';
type Tool = 'ask' | 'blue' | 'orange' | 'erase';
const SIDE = 480;
const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const groupInk = [cyan, amber, '#41faca', '#db93ff', '#ffe75e'];
const n2 = (v: number) => showFine(v, 2);

const pct = (a: number, b: number) => (b ? `${Math.round((a / b) * 100)}%` : '–');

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
      'Only solid dots shape the fit. A hollow dot shows its true colour. The white border samples a grid, so the exact answer at the cross can differ near the edge.',
    strip: 'Dashed lines mark scores of −1 and +1. White rings mark support vectors.',
    k: 'Neighbours that vote',
    depth: 'Most questions in a row',
    border: 'Border',
    borders: { line: 'Straight', curve: 'Curved' } as Record<Likeness, string>,
    strict: 'Strictness C',
    strictNote:
      'A larger C charges more for crossing either margin. It can narrow the strip. A smaller C puts more weight on keeping it wide. The signed score sets the colour, with zero as the cut.',
    need: 'Add training dots of both colours first.',
    train: 'Training dots right',
    test: 'Held-back dots right',
    gap: 'The drop from training to held-out accuracy may indicate overfitting. See whether the gap persists on a fresh sample.',
    poor: 'Even the training score is low. A straight line through a ring underfits. Overlapping labels can also make a high score impossible. Try another method on the same dots.',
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
    lineSum: 'Weight the two coordinates and add the bias',
    lineBend: 'A sigmoid converts this into the estimated probability of blue,',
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
    marginSign:
      'Above 0 is blue. A zero or negative score selects orange. The two edges of the strip lie at scores of 1 and −1.',
    holding: (n: number, all: number) =>
      `${n} of ${all} training dots hold the border. The others have zero weight in this fitted score.`,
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
      'Each assignment or move can only lower the sum of squared distances or leave it unchanged. Empty groups keep their centre. Try a new start. Two stable solutions can have different totals.',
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
      '只用实心点训练。空心点的轮廓显示真实颜色。白色边界来自网格采样，在边界附近，以十字处的实际计算为准。',
    strip: '虚线表示分数为 −1 和 +1 的位置。白圈标出支持向量。',
    k: '几个邻居投票',
    depth: '最多连问几个问题',
    border: '边界',
    borders: { line: '直的', curve: '弯的' } as Record<Likeness, string>,
    strict: '严格程度 C',
    strictNote:
      'C 越大，越过本类间隔线的代价越高，间隔可能变窄。C 越小，越看重宽间隔。决策分数以零为分界。',
    need: '请先添加两种颜色的训练点。',
    train: '训练点答对',
    test: '留出的点答对',
    gap: '从训练集到留出集，准确率明显下降，可能存在过拟合。可以换一批数据，看看差距是否依然存在。',
    poor: '训练得分也偏低。用直线分圆环可能欠拟合，异色点重叠也会让高分很难达到。换个方法，比较同一批点上的成绩。',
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
    lineSum: '两个坐标加权后加上偏置',
    lineBend: 'Sigmoid 算出的蓝色概率估计为 ',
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
    marginSign: '正分判蓝，零分或负分判橙。两条间隔线的分数分别是 1 和 −1。',
    holding: (n: number, all: number) =>
      `${all} 个训练点里，有 ${n} 个决定了边界。其他点在这次拟合的分数中权重为零。`,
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
      '分组或移动中心都不会让距离平方和增加。空组的中心留在原地。试着更换起点，两次稳定下来时的平方和可能不同。',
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

function ClassicExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const zh = locale === 'zh';
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const [showErrors, setErrors] = useState(false);
  const [fresh, reveal] = useState(0);
  const [sample, counter] = useState(0);
  const edit = () => {
    reveal(0);
    setErrors(false);
  };
  const [playing, play] = useState(false);
  const [sliding, slide] = useState(false);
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
  const models = useMemo(
    () => trainBoundaries(marks, { k, depth, border, strict }),
    [marks, k, depth, border, strict],
  );
  const model = models?.[method];
  const blueness = (spot: Spot) => model?.value(spot) ?? 0.5;
  const guess = (spot: Spot): 0 | 1 => (model ? classify(model, spot) : 0);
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
    edit();
    setTool('ask');
    setMarks(makeMarks(next, s));
    reset();
  };
  const press = (x: number, y: number) => {
    const spot: Spot = [Math.round(x * 100) / 100, Math.round(y * 100) / 100];
    if (tool === 'ask') return setAt(spot);
    if (tool !== 'erase' && marks.length >= 250) return;
    const next =
      tool === 'erase'
        ? marks.filter((m) => m !== nearest(marks, spot, 1)[0] || far(m, spot) > 0.1)
        : [
            ...marks,
            { x: spot[0], y: spot[1], side: tool === 'blue' ? 1 : 0, test: false } as Mark,
          ];
    edit();
    setMarks(next);
    reset();
  };

  // Second half: the same dots without colours.
  const [task, setTask] = useState(0);
  const [groups, setGroups] = useState(2);
  const [draw, setDraw] = useState(3);
  const [frame, go] = useState(0);
  const [projection, setProjection] = useState(0);
  const [pinned, pin] = useState(0);
  const tracked = Math.max(0, Math.min(pinned, marks.length - 1));
  function reset() {
    play(false);
    slide(false);
    go(0);
    setProjection(0);
  }
  const frames = useMemo(
    () => clusterFrames(marks, startCentres(marks, groups, draw)),
    [marks, groups, draw],
  );
  const n = Math.min(frame, frames.length - 1);
  const { group, centres, settled, rounds, loss } = frames[n]!;
  const next = frames[n + 1];
  const jump = (i: number) => {
    play(false);
    go(i);
  };
  const errors = model ? test.filter((m) => m.side !== guess([m.x, m.y])) : [];
  const selected = errors.findIndex((m) => m.x === at[0] && m.y === at[1]);
  const edited = useMemo(
    () => JSON.stringify(makeMarks(layout, seed)) !== JSON.stringify(marks),
    [layout, seed, marks],
  );
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const initial = params.get('layout') as Layout,
      key = params.get('method') as Method;
    if (layouts.includes(initial)) {
      setLayout(initial);
      setMarks(makeMarks(initial));
    }
    if (methods.includes(key)) setMethod(key);
  }, []);
  useLocaleCarry(
    'classic',
    () => ({
      method,
      layout,
      seed,
      at,
      marks,
      tool,
      k,
      depth,
      border,
      strict,
      frame: n,
      groups,
      draw,
      task,
      projection,
      showErrors,
      tracked,
      fresh,
      sample,
    }),
    (s) => {
      if (!validClassic(s)) return;
      setLayout(s.layout);
      setSeed(s.seed);
      setMarks(s.marks);
      setTool(s.tool as Tool);
      setAt(s.at);
      setMethod(s.method);
      setK(s.k);
      setDepth(s.depth);
      setBorder(s.border);
      setStrict(s.strict);
      go(s.frame);
      setGroups(s.groups);
      setDraw(s.draw);
      setTask(s.task);
      setProjection(s.projection);
      pin(s.tracked ?? 0);
      setErrors(s.showErrors);
      reveal(s.fresh);
      counter(s.sample);
    },
  );
  useEffect(() => {
    if (!sliding) return;
    const timer = setInterval(() => {
      if (document.hidden) return;
      setProjection((v) => Math.min(100, v + 1));
    }, 32);
    return () => clearInterval(timer);
  }, [sliding]);
  useEffect(() => {
    if (projection >= 100) slide(false);
  }, [projection]);
  const main = useMemo(() => (marks.length > 2 ? principal(marks) : undefined), [marks]);
  const allSpread = main ? main.sizes[0] + main.sizes[1] : 1;
  const extra = useMemo(
    () =>
      !main || task === 0
        ? 16
        : Math.ceil(
            Math.max(
              1,
              ...marks.flatMap((m) => projectionAt(m, main.middle, main.way, 1).map(Math.abs)),
            ) * 240,
          ) - 224,
    [task, marks, main],
  );
  const linear = model?.method === 'line' ? logisticMath(model, at) : undefined;
  const nearestWork = model?.method === 'near' ? nearestMath(voters, at) : undefined;
  const grouping =
    task === 0 && marks.length >= 5 ? clusterMath(marks, frames[n]!, tracked) : undefined;
  const mapping =
    task === 1 && main && allSpread >= 1e-15
      ? projectionMath(marks[tracked]!, main, projection)
      : undefined;
  return (
    <div className="tx ml-lab">
      <div className="tx-examples" role="group" aria-label={t.data}>
        {layouts.map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={name === layout}
            onClick={() => load(name)}
          >
            <DotExample layout={name} />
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
          <RefreshCw size={18} />
          {t.more}
        </button>
        <button
          type="button"
          onClick={() => {
            setMarks([]);
            edit();
            reset();
          }}
        >
          <Trash2 size={18} />
          {t.clear}
        </button>
      </div>
      <div className="ex-field">
        <div className="ex-side ml-case">
          <div className="ml-board">
            <Plane
              locale={locale}
              width={SIDE}
              height={SIDE}
              steps={[40, 40]}
              className="ex-plane ex-big"
              label={t.plane}
              drag={tool === 'ask'}
              onPress={(x, y) => press(x * 2 - 1, 1 - y * 2)}
            >
              {model && <Boundary model={model} />}
              <g className="ml-lines" stroke="#daf2ff">
                {Array.from({ length: 19 }, (_, i) => (
                  <path
                    key={i}
                    strokeDasharray={i === 9 ? '5 5' : '1 6'}
                    opacity={i === 9 ? 0.45 : 0.26}
                    d={`M${(i + 1) * 24} 0v480M0 ${(i + 1) * 24}h480`}
                  />
                ))}
              </g>
              <g className="ml-axis">
                <text x={455} y={232}>
                  x
                </text>
                <text x={248} y={22}>
                  y
                </text>
              </g>
              {edges.map((d, i) => (
                <path
                  key={i}
                  d={d}
                  stroke="#fff"
                  strokeDasharray="6 5"
                  strokeWidth="1.6"
                  fill="none"
                />
              ))}
              {model?.method === 'near' &&
                voters.map((m, i) => (
                  <path
                    key={i}
                    d={`M${X(at[0])} ${Y(at[1])}L${X(m.x)} ${Y(m.y)}`}
                    stroke="white"
                    strokeWidth="1.5"
                  />
                ))}
              {marks.map((m, i) => (
                <circle
                  key={i}
                  cx={X(m.x)}
                  cy={Y(m.y)}
                  r={m.test ? 5 : 6}
                  fill={m.test ? '#071739' : ink(m)}
                  className={m.test ? 'ml-hole' : 'ml-dot'}
                  stroke={m.test ? ink(m) : m.side ? '#92ecff' : '#ffe59f'}
                  strokeWidth={m.test ? 2.6 : 1.1}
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
                    stroke="white"
                    strokeWidth="2"
                  />
                ))}
              {showErrors &&
                errors.map((m, i) => (
                  <g key={i} transform={`translate(${X(m.x)} ${Y(m.y)})`}>
                    <circle r="13" fill="none" stroke="#ff5391" strokeWidth={4} />
                    <circle
                      r="13"
                      fill="none"
                      stroke="white"
                      strokeDasharray="5 4"
                      strokeWidth={1.5}
                    />
                  </g>
                ))}
              <FocusPoint at={at} zh={zh} />
            </Plane>
            <div className="ml-line">
              <span>x, y ∈ [−1, 1]</span>
              <span>● {tr('Training', '训练')}</span>
              <span>○ {tr('Held out', '留出')}</span>
            </div>
          </div>
          <Choice
            name={t.tool}
            options={(Object.keys(t.tools) as Tool[]).map((x) => [x, t.tools[x]] as const)}
            value={tool}
            onChange={setTool}
          />
          {marks.length >= 250 && (
            <p role="status">
              {tr(
                '250 dots on the board. Erase a dot to make room.',
                '画板已有 250 个点，删掉一些就能继续添加。',
              )}
            </p>
          )}
          {held.count > 0 && model && (
            <div className="ml-errors">
              <label>
                <input
                  type="checkbox"
                  checked={showErrors}
                  onChange={(e) => setErrors(e.target.checked)}
                />
                {tr('Mark mistakes', '圈出错判')} ({errors.length}/{held.count})
              </label>
              <button
                type="button"
                disabled={!errors.length}
                onClick={() => {
                  const m = errors[(selected + 1) % errors.length]!;
                  setErrors(true);
                  setTool('ask');
                  setAt([m.x, m.y]);
                }}
              >
                <ScanSearch size={18} />
                {tr('Inspect next miss', '看下一个错判')}
              </button>
              {selected >= 0 && (
                <p role="status">
                  {tr('True colour', '实际颜色')} <strong>{colour(errors[selected]!.side)}</strong>{' '}
                  · {tr('Predicted', '判为')} <strong>{colour(guess(at))}</strong> ({selected + 1}/
                  {errors.length})
                </p>
              )}
            </div>
          )}
          <p className="tx-note">
            {t.legend}
            {method === 'margin' && ` ${t.strip}`}
          </p>
          <div className="ml-coords">
            <Slider
              name={t.across}
              value={at[0]}
              min={-1}
              max={1}
              step={0.001}
              digits={3}
              onChange={(v) => setAt([v, at[1]])}
            />
            <Slider
              name={t.up}
              value={at[1]}
              min={-1}
              max={1}
              step={0.001}
              digits={3}
              onChange={(v) => setAt([at[0], v])}
            />
          </div>
        </div>
        <div className="ex-side ml-solve">
          <MiniMethods
            models={models}
            at={at}
            marks={marks}
            held={test}
            method={method}
            choose={setMethod}
            names={t.methods}
            title={t.method}
            zh={zh}
          />
          {model && <QueryReadout model={model} at={at} zh={zh} />}
          <p className="ml-says">{t.says[method]}</p>
          {method === 'near' && (
            <Slider
              name={t.k}
              value={k}
              min={1}
              max={25}
              step={1}
              digits={0}
              onChange={(v) => {
                setK(v);
                reveal(0);
              }}
            />
          )}
          {method === 'tree' && (
            <Slider
              name={t.depth}
              value={depth}
              min={1}
              max={10}
              step={1}
              digits={0}
              onChange={(v) => {
                setDepth(v);
                reveal(0);
              }}
            />
          )}
          {method === 'margin' && (
            <>
              <b>{t.border}</b>
              <Choice
                name={t.border}
                options={(['line', 'curve'] as const).map((x) => [x, t.borders[x]] as const)}
                value={border}
                onChange={(v) => {
                  setBorder(v);
                  reveal(0);
                }}
              />
              <b>{t.strict}</b>
              <Choice
                name={t.strict}
                options={[0.1, 1, 10, 100].map((c) => [c, String(c)] as const)}
                value={strict}
                onChange={(v) => {
                  setStrict(v);
                  reveal(0);
                }}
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
              {linear && (
                <>
                  <MathLine zh={zh} compact label={t.lineSum} {...linear.dot} />
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('Estimated probability of blue', '预测为蓝色的概率')}
                    {...linear.chance}
                  />
                  <p>
                    {t.lineBend} <b>{blueness(at).toFixed(4)}</b>
                  </p>
                </>
              )}
              {nearestWork && (
                <>
                  <p>
                    {t.vote(
                      voters.filter((m) => m.side).length,
                      voters.filter((m) => !m.side).length,
                    )}
                    {blueness(at) === 0.5 && ` ${t.tie}`}
                  </p>
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('Distance to the nearest training dot', '到最近训练点的距离')}
                    {...nearestWork.distance}
                  />
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('Blue votes among the nearest dots', '近邻里的蓝色票占比')}
                    {...nearestWork.vote}
                  />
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
                  <MathLine
                    zh={zh}
                    compact
                    label={tr(
                      'Blue fraction and Gini impurity in the last box',
                      '叶节点里的蓝色占比与基尼不纯度',
                    )}
                    {...treeMath(model.tree, at)}
                  />
                  <p className="tx-note">{t.boxes(leaves(model.tree))}</p>
                </>
              )}
              {model.method === 'margin' &&
                (() => {
                  const { margin } = model;
                  const { pulls, kernel, score } = kernelMath(margin, at);
                  return (
                    <>
                      <p>{t.marginSum}</p>
                      <p className="tx-note">
                        {tr(
                          'The bias comes first, followed by the totals for blue and orange support vectors. Each coefficient a already includes its class sign.',
                          '下式先写偏置，再分别加上蓝、橙两类支持向量的总贡献。系数 a 已经带上类别的正负号。',
                        )}
                      </p>
                      <MathLine
                        zh={zh}
                        compact
                        label={tr('Signed decision score', '带符号的决策分数')}
                        {...score}
                      />
                      <p>{t.marginSign}</p>
                      <b>{t.strongest}</b>
                      {kernel && (
                        <MathLine
                          zh={zh}
                          compact
                          label={tr(
                            'Kernel and contribution of the strongest point',
                            '贡献最大的点，它的核函数值与贡献',
                          )}
                          {...kernel}
                        />
                      )}
                      <ul className="ex-votes">
                        {pulls.slice(0, 4).map((p, i) => (
                          <li key={i}>
                            <i style={{ background: p.mark.side ? BLUE : ORANGE }} />{' '}
                            {colour(p.mark.side)}{' '}
                            <Formula
                              tex={String.raw`${num(p.pull, 4)}\cdot${num(p.k, 4, true)}\approx${num(p.here, 4)}`}
                            />
                          </li>
                        ))}
                      </ul>
                      <p className="tx-note">
                        {t.likeness[margin.kind]} {t.holding(margin.held.length, train.length)}
                      </p>
                    </>
                  );
                })()}
            </>
          )}
        </div>
      </div>

      {model && held.count > 0 && (
        <div className="ml-eval">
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
          <FreshEvaluation
            models={models!}
            layout={layout}
            seed={seed}
            zh={zh}
            held={test}
            names={t.methods}
            at={fresh}
            set={() => {
              counter(sample + 1);
              reveal(sample + 1);
            }}
            custom={edited}
          />
        </div>
      )}

      <section className="ex-field ex-bare">
        <div className="ex-side ml-shapes">
          <svg
            viewBox={`${-extra} ${-extra} ${SIDE + 2 * extra} ${SIDE + 2 * extra}`}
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
                      stroke={i ? amber : cyan}
                      strokeWidth={i ? 3 : 5}
                    />
                  );
                })}
              </>
            )}
            {marks.map((m, i) => {
              const slid = task === 1 && main;
              const [x, y] = slid
                ? projectionAt(m, slid.middle, slid.way, projection / 100)
                : [m.x, m.y];
              const c = group && task === 0 ? centres[group[i]!] : undefined;
              return (
                <g key={i}>
                  {slid && (
                    <>
                      <path
                        d={`M${X(m.x)} ${Y(m.y)}L${X(x)} ${Y(y)}`}
                        stroke="#a4dfff"
                        strokeWidth="1.6"
                        opacity={0.64}
                      />
                      <circle
                        cx={X(m.x)}
                        cy={Y(m.y)}
                        r="4"
                        fill="none"
                        stroke="#cee9ff"
                        opacity=".55"
                      />
                    </>
                  )}
                  {c && (
                    <line
                      x1={X(m.x)}
                      y1={Y(m.y)}
                      x2={X(c[0])}
                      y2={Y(c[1])}
                      opacity=".53"
                      stroke={groupInk[group![i]!]}
                      strokeWidth="1.5"
                    />
                  )}
                  <circle
                    cx={X(x)}
                    cy={Y(y)}
                    r="5.5"
                    fill={task === 0 && group ? groupInk[group[i]!] : task === 1 ? cyan : '#c6deff'}
                    stroke="#08274b"
                  />
                </g>
              );
            })}
            {marks.length >= 5 &&
              (() => {
                const m = marks[tracked]!,
                  p =
                    task === 1 && main
                      ? projectionAt(m, main.middle, main.way, projection / 100)
                      : ([m.x, m.y] as Spot);
                return (
                  <g className="ml-picked" transform={`translate(${X(p[0])} ${Y(p[1])})`}>
                    <circle r="13" fill="none" stroke="#00123b" strokeWidth="6" />
                    <circle r="13" fill="none" stroke="#fff" strokeWidth="3" />
                    <circle r="2" fill="white" />
                  </g>
                );
              })()}
            {task === 0 &&
              centres.map((c, i) => (
                <rect
                  key={i}
                  x="-10"
                  y="-10"
                  className="ml-diamond"
                  style={{ transform: `translate(${X(c[0])}px, ${Y(c[1])}px) rotate(45deg)` }}
                  width="20"
                  height="20"

                  fill={groupInk[i]}
                  stroke="white"
                  strokeWidth="3"
                />
              ))}
          </svg>
          {task === 0 && marks.length >= 5 && (
            <>
              <Playback
                names={frames.map((m) =>
                  m.phase === 'assign'
                    ? tr('Assign', '分组')
                    : m.phase === 'move'
                      ? tr('Move centres', '移动中心')
                      : tr('Initial centres', '初始中心'),
                )}
                at={n}
                go={go}
                zh={zh}
                playing={playing}
                play={play}
                duration={1750}
                scrub={tr('Clustering step', '分组步骤')}
              />
              {group && (
                <div className="ml-groups">
                  {centres.map((_, i) => (
                    <span key={i}>
                      <i style={{ background: groupInk[i] }} />
                      {tr('Group', '组')} {i + 1} · {group.filter((g) => g === i).length}
                    </span>
                  ))}
                </div>
              )}
            </>
          )}
          {marks.length >= 5 && (
            <label className="ml-point-choice">
              <span>{tr('Follow the circled dot', '追踪白圈里的点')}</span>
              <select
                value={tracked}
                onChange={(e) => {
                  slide(false);
                  play(false);
                  pin(+e.target.value);
                }}
              >
                {marks.map((m, i) => (
                  <option key={i} value={i}>
                    № {i + 1} · ({n2(m.x)}, {n2(m.y)})
                  </option>
                ))}
              </select>
            </label>
          )}
        </div>
        <div className="ex-side">
          <h2>{t.bare}</h2>
          <p>{t.bareText}</p>
          <Choice
            name={t.task}
            options={t.tasks.map((x, i) => [i, x] as const)}
            value={task}
            onChange={(v) => {
              setTask(v);
              slide(false);
              play(false);
            }}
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
                  reset();
                }}
              />
              <div className="ml-advance">
                {t.step.map((label, i) => (
                  <button
                    type="button"
                    key={label}
                    disabled={next?.phase !== (i === 0 ? 'assign' : 'move')}
                    onClick={() => jump(n + 1)}
                  >
                    {label}
                  </button>
                ))}
              </div>
              <div className="ml-controls">
                <button
                  type="button"
                  className="tx-add"
                  disabled={!next}
                  onClick={() => jump(frames.length - 1)}
                >
                  {t.run}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setDraw(draw + 1);
                    reset();
                  }}
                >
                  {t.restart}
                </button>
              </div>
              <p aria-live="polite">
                {t.rounds(rounds)}
                {loss !== undefined && (
                  <>
                    <br />
                    {t.total} <b>{show(loss, 3)}</b>
                  </>
                )}
                {settled && (
                  <>
                    <br />
                    {t.settled}
                  </>
                )}
                {!settled && !next && (
                  <>
                    <br />
                    {tr('Stopped at 200 rounds.', '已达 200 轮上限。')}
                  </>
                )}
              </p>
              {grouping && (
                <>
                  <MathLine
                    zh={zh}
                    compact
                    label={
                      group
                        ? tr('Distance squared to the assigned center', '到所属中心的距离平方')
                        : tr('Distance squared to the nearest center', '到最近中心的距离平方')
                    }
                    {...grouping.placement}
                  />
                  {grouping.recenter && (
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Mean of the assigned points', '这一组点的均值')}
                      {...grouping.recenter}
                    />
                  )}
                  {grouping.objective && (
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Total squared distance for all points', '所有点的距离平方和')}
                      {...grouping.objective}
                    />
                  )}
                </>
              )}
              <p className="tx-note">{t.kmeansNote}</p>
            </>
          ) : (
            main && (
              <>
                {allSpread < 1e-15 ? (
                  <p>
                    {tr(
                      'All dots coincide. There is no variation to preserve.',
                      '所有点重合，没有可保留的变化。',
                    )}
                  </p>
                ) : (
                  <>
                    <div className="ml-score" data-blue="true">
                      <b>{tr('Variance on the first axis', '第一主轴方差占比')}</b>
                      <span>
                        <i style={{ width: (100 * main.sizes[0]) / allSpread + '%' }} />
                      </span>
                      <strong>{pct(main.sizes[0], allSpread)}</strong>
                    </div>
                    <label className="ex-tick">
                      <input
                        type="checkbox"
                        checked={projection === 100}
                        onChange={(e) => {
                          slide(false);
                          setProjection(e.target.checked ? 100 : 0);
                        }}
                      />{' '}
                      {t.slide}
                    </label>
                    <Slider
                      name={tr('Projection progress (%)', '投影进度 (%)')}
                      value={projection}
                      min={0}
                      max={100}
                      step={1}
                      digits={0}
                      onChange={(v) => {
                        slide(false);
                        setProjection(v);
                      }}
                    />
                    <button
                      className="tx-add"
                      type="button"
                      onClick={() => {
                        if (projection === 100) setProjection(0);
                        slide(!sliding);
                      }}
                    >
                      {sliding ? <Pause size={18} /> : <Play size={18} />}
                      {sliding
                        ? tr('Pause projection', '暂停投影')
                        : tr('Play projection', '播放投影')}
                    </button>
                    <p>
                      {tr('Mean squared movement so far', '目前每点位移平方的平均值')}{' '}
                      <b>
                        {show(
                          ((Math.max(0, main.sizes[1]) * (marks.length - 1)) / marks.length) *
                            (projection / 100) ** 2,
                          4,
                        )}
                      </b>
                    </p>
                    <p>{t.pcaNote(pct(main.sizes[0], allSpread), pct(main.sizes[1], allSpread))}</p>
                    {mapping && (
                      <>
                        <p>
                          {tr(
                            'The center μ is the mean of all dots. The unit vector u points along the first axis. Slide the circled point from its original position to its projection. The slider sets the fraction t of the journey.',
                            'μ 是所有点的均值，单位向量 u 沿第一主轴。白圈里的点从原处移向投影位置，滑块 t 控制走完了全程的几分之几。',
                          )}
                        </p>
                        <MathLine
                          zh={zh}
                          compact
                          label={tr(
                            'The circled point and its squared movement',
                            '白圈点的位置与移动距离平方',
                          )}
                          {...mapping.projected}
                        />
                        <MathLine
                          zh={zh}
                          compact
                          label={tr(
                            'Share of sample variance along this axis',
                            '这条轴保留的样本方差占比',
                          )}
                          {...mapping.explained}
                        />
                      </>
                    )}
                    <p className="tx-note">
                      {tr(
                        'At 100%, each segment runs at right angles to the first axis. Its length squared is the error from storing just one coordinate and reconstructing the dot.',
                        '到 100% 时，每条线段都垂直于第一主轴。只保存一个坐标再还原点，原位置与还原位置之间的距离平方就是这个点的平方误差。',
                      )}
                    </p>
                  </>
                )}
              </>
            )
          )}
        </div>
      </section>
    </div>
  );
}

export default withReadyControls(ClassicExplainer);
