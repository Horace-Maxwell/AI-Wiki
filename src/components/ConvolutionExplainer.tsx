import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react';

import {
  at,
  brush,
  convolve,
  grid,
  kernel1,
  kernel2,
  outSize,
  reach,
  recognise,
  samples,
  SIZE,
  type Grid,
} from '../lib/shape-cnn';
import { showFine } from '../lib/lesson-math';
import { visionMath, scanningMath } from '../lib/vision-equations';
import { MathLine, numberTex as num } from './studio/MathLine';
import Formula from './lesson/Formula';
import type { Locale } from '../lib/types';
import { Choice } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

import { useLocaleCarry } from './studio/useLocaleCarry';
import { Playback } from './studio/ExperimentSteps';
import CoverStudy from './studio/CoverStudy';
import FeatureStack from './studio/FeatureStack';
import {
  view,
  stages,
  stageTop,
  heat,
  occlusion,
  peak,
  selectStage,
  patch as square,
  isVisionState,
  restorePicture,
  type Stage,
  type Pick,
} from '../lib/vision-study';
import {
  Pencil,
  Eraser,
  Trash2,
  Undo2,
  Redo2,
  Circle,
  Square,
  Triangle,
  X,
  LocateFixed,
} from 'lucide-react';
import '../styles/vision-study.css';
const icons = [Circle, Square, Triangle, X];
const colors = ['#1958ff', '#844aff', '#029c8a', '#df7900'];
const presets = {
  upright: [-1, 0, 1, -1, 0, 1, -1, 0, 1],
  flat: [-1, -1, -1, 0, 0, 0, 1, 1, 1],
  blur: [0.11, 0.11, 0.11, 0.11, 0.12, 0.11, 0.11, 0.11, 0.11],
  sharpen: [0, -1, 0, -1, 5, -1, 0, -1, 0],
};
const coefficient = (s: string) => {
  const n = Number(s.replace('−', '-'));
  return s.trim() && Number.isFinite(n) && Math.abs(n) <= 100 ? n : undefined;
};
const shortInk = (v: number) => (v === 0 || v === 1 ? String(v) : v.toFixed(2).replace(/^0/, ''));
const n2 = (v: number) => showFine(v, 2);
const pct = (v: number) => `${(v * 100).toFixed(1)}%`;

const copy = {
  en: {
    names: ['circle', 'square', 'triangle', 'cross'],
    draw: 'Draw a shape',
    canvas: 'Drawing area, 22 by 22 squares. Arrow keys move the pen, Space makes a mark.',
    hint: 'Draw with a mouse or finger, or start from an example. The whole network runs again after every stroke.',
    pen: 'Pen',
    eraser: 'Eraser',
    tool: 'Tool',
    clear: 'Clear',
    examples: 'Examples',
    guess: 'Prediction',
    blank:
      'Draw something first. With an empty picture the network still has to choose, so its answer means nothing.',
    stages: {
      maps1: [
        '1. First convolution: 6 filters',
        'Slide each learned 3 × 3 grid of weights across the drawing. Each produces a 20 × 20 map. Brighter cells on the dark maps have higher values.',
      ],
      pool1: [
        '2. Max pooling',
        'Keep the largest of every 2 × 2 block. Half the width, with the strongest matches kept. 10 × 10 each.',
      ],
      maps2: [
        '3. Second convolution: 8 filters',
        'Each filter looks at all 6 small maps at once, so it can match combinations such as corners. 8 × 8 each.',
      ],
      pool2: [
        '4. Max pooling again',
        'Keep the largest of every 2 × 2 block once more. 4 × 4 each.',
      ],
    } as Record<Stage, [string, string]>,
    score: [
      '5. Scores',
      'All 128 remaining numbers are weighted and added, once per shape. Softmax turns the four scores into shares.',
    ],
    map: (k: number) =>
      `Filter ${k + 1}. Press a square, or use the arrow keys, to see its arithmetic.`,
    inside: 'How this number is made',
    cell: (k: number, r: number, c: number) => `Filter ${k + 1}, row ${r + 1}, column ${c + 1}`,
    sees: (w: number) =>
      `The yellow box on the drawing shows everything this number can see: ${w} × ${w} squares. This is its receptive field.`,
    patch: 'Window on the drawing (1 = ink, 0 = blank)',
    filter: 'Filter weights (learned)',
    multiply: 'Multiply each pair and add them up:',
    keep: 'ReLU keeps it, because it is above 0:',
    drop: 'ReLU turns it into 0, because it is not above 0:',

    largest: 'Keep the largest of the four:',
    each: 'The filter has a separate 3 × 3 set of weights for each of the 6 small maps. Each set gives a sum:',
    from: 'Small map',
    window: 'Window',
    weights: 'Weights',
    adds: 'Adds',
    scoreHead: (n: string) => `Score for “${n}”`,
    scoreText: 'Each of the 8 last maps adds to or takes away from the score:',
    scoreTotal: 'Score',
    share: 'Share after softmax',
    slide: 'Change how the window moves',
    slideHint:
      'This part uses a filter you choose instead of a learned one. The drawing is the same as above.',
    kernel: 'Filter',
    kernels: ['Upright edges', 'Level edges', 'Blur', 'Sharpen'],
    edit: 'or type your own numbers',
    weightAt: (r: number, c: number) => `Filter row ${r + 1}, column ${c + 1}`,
    stride: 'Stride: how far the window jumps',
    padding: 'Padding: rows of zeros added around',
    dilation: 'Dilation: distance between the squares it reads (1 = touching)',
    before: 'Drawing plus padding (yellow: squares read)',
    after: 'Result (press a square)',
    result: 'Result of the sliding window. Press a square, or use the arrow keys.',
    size: (a: string, n: number) => `Width of the result: ${a} = ${n}`,
    down: 'rounded down',
    covers:
      'The number subtracted is the width the window covers: 3, 5 or 7 for dilation 1, 2 or 3.',
    value: (r: number, c: number, v: string) =>
      `Row ${r + 1}, column ${c + 1}: ${v}. Blue is positive, orange is negative.`,
  },
  zh: {
    names: ['圆', '方形', '三角形', '叉'],
    draw: '画一个图形',
    canvas: '绘图区，22 × 22 格。方向键移动画笔，空格键落笔。',
    hint: '用鼠标或手指画，也可以从示例开始。每画一笔，整个网络都会重新计算。',
    pen: '画笔',
    eraser: '橡皮',
    tool: '工具',
    clear: '清空',
    examples: '示例',
    guess: '识别结果',
    blank: '先画点什么。图是空的时候，网络也必须选一个，这时的答案没有意义。',
    stages: {
      maps1: [
        '1. 第一次卷积：6 个滤波器',
        '每个滤波器用 3 × 3 的权重扫过整幅画，得到一张 20 × 20 的图。深色面板里越亮的格子，数值越大。',
      ],
      pool1: [
        '2. 最大池化',
        '每 2 × 2 格只留最大的数。宽度减半，最强的匹配留了下来。每张 10 × 10。',
      ],
      maps2: [
        '3. 第二次卷积：8 个滤波器',
        '每个滤波器同时看全部 6 张小图，所以能匹配拐角之类的组合。每张 8 × 8。',
      ],
      pool2: ['4. 再做一次最大池化', '每 2 × 2 格再只留最大的数。每张 4 × 4。'],
    } as Record<Stage, [string, string]>,
    score: [
      '5. 打分',
      '剩下的 128 个数按权重相加，每种图形各算一次。Softmax 再把四个分数变成占比。',
    ],
    map: (k: number) => `滤波器 ${k + 1}。点一格，或用方向键移动，查看它怎么算出来。`,
    inside: '这个数是怎么来的',
    cell: (k: number, r: number, c: number) => `滤波器 ${k + 1}，第 ${r + 1} 行第 ${c + 1} 列`,
    sees: (w: number) => `画上的黄框是这个数能看到的全部范围：${w} × ${w} 格。这叫它的感受野。`,
    patch: '画上的窗口（1 = 有墨，0 = 空白）',
    filter: '滤波器权重（学来的）',
    multiply: '对应的格子相乘，再全部加起来：',
    keep: '大于 0，ReLU 保留它：',
    drop: '不大于 0，ReLU 把它变成 0：',

    largest: '四个数里留最大的：',
    each: '这个滤波器给 6 张小图各配了一组 3 × 3 权重，每组得到一个和：',
    from: '小图',
    window: '窗口',
    weights: '权重',
    adds: '贡献',
    scoreHead: (n: string) => `“${n}”的分数`,
    scoreText: '最后 8 张图各自给分数加一点或减一点：',
    scoreTotal: '分数',
    share: 'Softmax 之后的占比',
    slide: '改变窗口的移动方式',
    slideHint: '这一部分用你选的滤波器，不用学来的。画还是上面那幅。',
    kernel: '滤波器',
    kernels: ['找竖边', '找横边', '模糊', '锐化'],
    edit: '也可以自己填数字',
    weightAt: (r: number, c: number) => `滤波器第 ${r + 1} 行第 ${c + 1} 列`,
    stride: '步幅：窗口每次跳几格',
    padding: '填充：四周补几圈 0',
    dilation: '膨胀：读取的格子相距几格（1 = 紧挨着）',
    before: '画加上填充（黄色是读取的格子）',
    after: '结果（点一格）',
    result: '滑动窗口的结果。点一格，或用方向键移动。',
    size: (a: string, n: number) => `结果的宽度：${a} = ${n}`,
    down: '向下取整',
    covers: '减去的数是窗口覆盖的宽度：膨胀为 1、2、3 时分别是 3、5、7。',
    value: (r: number, c: number, v: string) =>
      `第 ${r + 1} 行第 ${c + 1} 列：${v}。蓝色为正，橙色为负。`,
  },
};

/** One map of numbers as pixels. Ink is black (light on a dark page), positive is blue, negative is orange. */
function Pixels({
  g,
  top,
  ink = false,
  hot = false,
}: {
  g: Grid;
  top: number;
  ink?: boolean;
  hot?: boolean;
}) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const context = ref.current?.getContext('2d');
    if (!context) return;
    const image = context.createImageData(g.size, g.size);
    g.v.forEach((v, p) => {
      if (hot) {
        image.data.set([...heat(v, top), 255], p * 4);
        return;
      }
      const [red, green, blue] = ink ? [20, 28, 43] : v < 0 ? [194, 87, 26] : [7, 85, 255];
      image.data.set([red!, green!, blue!, 255 * Math.min(1, Math.abs(v) / (top || 1))], p * 4);
    });
    context.putImageData(image, 0, 0);
  }, [g, top, ink, hot]);
  return (
    <canvas
      ref={ref}
      width={g.size}
      height={g.size}
      aria-hidden="true"
      className={ink ? 'is-ink' : undefined}
    />
  );
}

const arrows: Record<string, [number, number]> = {
  ArrowUp: [-1, 0],
  ArrowDown: [1, 0],
  ArrowLeft: [0, -1],
  ArrowRight: [0, 1],
};
const box = (r: number, c: number, width: number, size: number) => ({
  top: `${(r / size) * 100}%`,
  left: `${(c / size) * 100}%`,
  width: `${(width / size) * 100}%`,
  height: `${(width / size) * 100}%`,
});

/** A map the reader can press; arrow keys move the chosen square. */
function MapButton({
  g,
  top,
  label,
  chosen,
  number,
  onPick,
}: {
  g: Grid;
  top: number;
  number?: number;
  label: string;
  chosen?: [number, number] | undefined;
  onPick: (r: number, c: number) => void;
}) {
  const key = (e: KeyboardEvent) => {
    const step = arrows[e.key];
    if (!step) return;
    e.preventDefault();
    const clip = (v: number) => Math.min(g.size - 1, Math.max(0, v));
    const [r, c] = chosen ?? [0, 0];
    onPick(clip(r + step[0]), clip(c + step[1]));
  };
  return (
    <button
      type="button"
      className="ex-map"
      aria-label={label}
      aria-pressed={!!chosen}
      onKeyDown={key}
      onClick={(e) => {
        // Keyboard presses carry no position: keep the chosen square, or start in the middle.
        if (!e.detail) return onPick(...(chosen ?? ([g.size >> 1, g.size >> 1] as const)));
        const b = e.currentTarget.getBoundingClientRect();
        const cell = (v: number) => Math.min(g.size - 1, Math.max(0, Math.floor(v * g.size)));
        onPick(cell((e.clientY - b.top) / b.height), cell((e.clientX - b.left) / b.width));
      }}
    >
      <Pixels g={g} top={top} hot={number !== undefined} />
      {number !== undefined && <span className="cv-marker">{number}</span>}
      {chosen && <i style={box(...chosen, 1, g.size)} />}
    </button>
  );
}

function Numbers({ values, caption }: { values: number[]; caption?: string }) {
  const top = Math.max(...values.map(Math.abs), 1e-9);
  return (
    <figure className="ex-numbers">
      {caption && <figcaption>{caption}</figcaption>}
      <div style={{ gridTemplateColumns: `repeat(${Math.sqrt(values.length)}, 1fr)` }}>
        {values.map((v, i) => (
          <span
            key={i}
            style={{
              background: `rgb(${v < 0 ? '194 87 26' : '7 85 255'} / ${((Math.abs(v) / top) * 0.35).toFixed(3)})`,
            }}
          >
            {n2(v)}
          </span>
        ))}
      </div>
    </figure>
  );
}

const dot = (a: number[], b: number[]) => a.reduce((s, v, i) => s + v * b[i]!, 0);

function ConvolutionExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [picture, setPicture] = useState(samples[2]!);
  const [tool, setTool] = useState<'pen' | 'eraser'>('pen');
  const [pen, setPen] = useState<[number, number]>();
  const last = useRef<[number, number]>(undefined);
  const [pick, setPick] = useState<Pick>({ stage: 'maps1', map: 3, r: 16, c: 9 });
  const [kernel, setKernel] = useState(presets.upright);
  const [typed, setTyped] = useState(presets.upright.map(String));
  const [stride, setStride] = useState(1);
  const [padding, setPadding] = useState(0);
  const [dilation, setDilation] = useState(1);
  const [out, setOut] = useState<[number, number]>([10, 7]);
  const seen = useMemo(() => recognise(picture), [picture]);
  const invalid = typed.some((v) => coefficient(v) === undefined);
  const blank = !picture.v.some((v) => v > 0);

  const mark = (from: [number, number], to: [number, number]) =>
    setPicture((p) => brush(p, from, to, tool === 'pen' ? 0.8 : 1.4, tool === 'pen' ? 1 : 0));
  const spot = (e: PointerEvent<HTMLElement>): [number, number] => {
    const b = e.currentTarget.getBoundingClientRect();
    return [((e.clientX - b.left) / b.width) * SIZE, ((e.clientY - b.top) / b.height) * SIZE];
  };
  const keyDraw = (e: KeyboardEvent) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
      e.preventDefault();
      undo(e.shiftKey);
      return;
    }
    const now = pen ?? [SIZE / 2 + 0.5, SIZE / 2 + 0.5];
    const step = arrows[e.key];
    if (step) {
      e.preventDefault();
      const clip = (v: number) => Math.min(SIZE - 0.5, Math.max(0.5, v));
      setPen([clip(now[0] + step[1]), clip(now[1] + step[0])]);
    } else if (e.key === ' ') {
      e.preventDefault();
      setPen(now);
      startEdit();
      mark(now, now);
    }
  };

  const slide = { stride, padding, dilation };
  const slid = useMemo(
    () => convolve(picture, kernel, { stride, padding, dilation }),
    [picture, kernel, stride, padding, dilation],
  );
  const cell = out.map((v) => Math.min(v, slid.size - 1)) as [number, number];
  const padded = useMemo(() => {
    const g = grid(SIZE + 2 * padding);
    for (let p = 0; p < g.v.length; p++)
      g.v[p] = at(picture, Math.floor(p / g.size) - padding, (p % g.size) - padding);
    return g;
  }, [picture, padding]);

  const field = pick.stage === 'score' ? undefined : view[pick.stage];
  const [playing, play] = useState(false);
  const [sweeping, sweep] = useState(false);
  const [hide, cover] = useState(false);
  const [past, save] = useState<Grid[]>([]);
  const [future, queue] = useState<Grid[]>([]);
  const step = stages.indexOf(pick.stage);
  const zh = locale === 'zh';
  const t2 = (en: string, cn: string) => (zh ? cn : en);
  const layerNames = zh
    ? ['卷积 1', '池化 1', '卷积 2', '池化 2', '打分']
    : ['Conv 1', 'Pool 1', 'Conv 2', 'Pool 2', 'Scores'];
  const choose = (p: Pick) => {
    play(false);
    setPick(p);
    cover(false);
  };
  const go = (stage: number) => {
    cover(false);
    setPick((current) => selectStage(stages[stage]!, current, seen));
  };
  const jump = (i: number) => {
    play(false);
    go(i);
  };
  const startEdit = () => {
    sweep(false);
    play(false);
    cover(false);
    save((items) => [...items.slice(-39), picture]);
    queue([]);
  };
  const set = (g: Grid) => {
    startEdit();
    setPicture(g);
  };
  const undo = (redo = false) => {
    const copy = redo ? future : past;
    if (!copy.length) return;
    play(false);
    cover(false);
    setPicture(copy.at(-1)!);
    if (redo) {
      queue(future.slice(0, -1));
      save([...past, picture]);
    } else {
      save(past.slice(0, -1));
      queue([...future, picture]);
    }
  };
  const excluded = useMemo(() => occlusion(picture, pick, seen), [picture, pick, seen]);
  const displayed = hide && excluded ? excluded.next : seen;
  const prediction = displayed.shares.indexOf(Math.max(...displayed.shares));
  const Winner = icons[prediction]!;
  const [initialized, ready] = useState(false);
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const s = params.get('step');
    if (s && stages.some((q) => q === s)) setPick((x) => selectStage(s as Pick['stage'], x, seen));
    ready(true);
  }, []);
  useLocaleCarry(
    'convolution',
    () => ({
      pick,
      tool,
      ink: Array.from(picture.v),
      kernel,
      stride,
      padding,
      dilation,
      out,
      hide,
    }),
    (data) => {
      if (!isVisionState(data)) return;
      const original = restorePicture(data);
      setPicture(samples.find((s) => s.v.every((v, i) => v === original.v[i])) ?? original);
      cover(data.hide === true);
      setPick(data.pick);
      setTool(data.tool);
      setKernel(data.kernel);
      setTyped(data.kernel.map(String));
      setStride(data.stride);
      setPadding(data.padding);
      setDilation(data.dilation);
      setOut(data.out);
    },
  );
  useEffect(() => {
    if (!initialized) return;
    const u = new URL(location.href);
    u.searchParams.set('step', pick.stage);
    if (u.href !== location.href) history.replaceState(history.state, '', u.href);
  }, [pick.stage, initialized]);
  const moveWindow = (index: number) => setOut([Math.floor(index / slid.size), index % slid.size]);
  const cursor = cell[0] * slid.size + cell[1];
  const end = slid.size * slid.size - 1;
  useEffect(() => {
    if (!sweeping) return;
    const timer = setTimeout(() => {
      if (document.hidden || cursor >= end) sweep(false);
      else moveWindow(cursor + 1);
    }, 180);
    return () => clearTimeout(timer);
  }, [cursor, end, sweeping]);
  const focus = pick.stage === 'score' ? t.score : t.stages[pick.stage];
  const selected = pick.stage === 'score' ? undefined : seen[pick.stage][pick.map];
  const altBlank = hide && excluded ? !excluded.out.v.some((v) => v > 0) : blank;
  const { map: k, r, c } = pick;
  const equations = useMemo(() => visionMath(picture, seen, pick), [picture, seen, pick]);
  const windowMath = scanningMath(slide, cell, at(slid, ...cell));

  return (
    <div className="tx cv-lab">
      <div className="cv-layout">
        <div className="ex-draw">
          <h2>
            {t.draw}
            <span>22 × 22</span>
          </h2>
          <div
            className="ex-paper"
            role="application"
            tabIndex={0}
            aria-label={t.canvas}
            onKeyDown={keyDraw}
            onBlur={() => setPen(undefined)}
            onPointerDown={(e) => {
              if (!e.isPrimary || e.button !== 0) return;
              startEdit();
              e.currentTarget.setPointerCapture(e.pointerId);
              last.current = spot(e);
              mark(last.current, last.current);
            }}
            onPointerMove={(e) => {
              if (!last.current || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
              const to = spot(e);
              mark(last.current, to);
              last.current = to;
            }}
            onPointerUp={() => (last.current = undefined)}
            onLostPointerCapture={() => (last.current = undefined)}
            onPointerCancel={() => (last.current = undefined)}
          >
            <Pixels g={picture} top={1} ink />
            <span className="cv-grid" aria-hidden="true" />
            {field && <i style={box(r * field[0], c * field[0], field[1], SIZE)} />}
            {pen && <em style={box(pen[1] - 0.5, pen[0] - 0.5, 1, SIZE)} />}
          </div>
          <div className="cv-tools" role="group" aria-label={t.tool}>
            <button type="button" aria-pressed={tool === 'pen'} onClick={() => setTool('pen')}>
              <Pencil />
              {t.pen}
            </button>
            <button
              type="button"
              aria-pressed={tool === 'eraser'}
              onClick={() => setTool('eraser')}
            >
              <Eraser />
              {t.eraser}
            </button>
            <button type="button" onClick={() => set(grid(SIZE))}>
              <Trash2 />
              {t.clear}
            </button>
          </div>
          <div className="cv-history">
            <b>{t.examples}</b>
            <button
              type="button"
              disabled={!past.length}
              onClick={() => undo()}
              title={t2('Undo', '撤销')}
              aria-label={t2('Undo stroke', '撤销上次绘制')}
            >
              <Undo2 />
            </button>
            <button
              type="button"
              disabled={!future.length}
              onClick={() => undo(true)}
              title={t2('Redo', '重做')}
              aria-label={t2('Redo stroke', '恢复上次绘制')}
            >
              <Redo2 />
            </button>
          </div>
          <div className="cv-presets" role="group" aria-label={t.examples}>
            {t.names.map((name, n) => {
              const Shape = icons[n]!;
              return (
                <button
                  key={name}
                  title={name}
                  aria-label={name}
                  aria-pressed={picture === samples[n]}
                  type="button"
                  onClick={() => set(samples[n]!)}
                >
                  <Shape aria-hidden="true" />
                </button>
              );
            })}
          </div>
          <p className="tx-note">
            {t.hint} {t2('Arrow keys move the pen. Space draws.', '方向键移动，空格键落笔。')}
          </p>
        </div>
        <div className="cv-machine">
          <div className="cv-layers" role="group" aria-label={t2('Layers', '选择层')}>
            {layerNames.map((name, i) => (
              <button type="button" key={i} aria-pressed={i === step} onClick={() => jump(i)}>
                <span>{i + 1}</span>
                {name}
              </button>
            ))}
          </div>
          <FeatureStack input={picture} seen={seen} pick={pick} zh={zh} choose={jump} />
          {selected && pick.stage !== 'score' ? (
            <>
              <div
                className="cv-maps"
                style={{ '--maps': seen[pick.stage].length } as React.CSSProperties}
              >
                {seen[pick.stage].map((g, m) => (
                  <MapButton
                    key={m}
                    g={g}
                    top={stageTop(seen[pick.stage as Stage])}
                    label={t.map(m)}
                    number={m + 1}
                    chosen={m === k ? [r, c] : undefined}
                    onPick={(row, col) => choose({ ...pick, map: m, r: row, c: col })}
                  />
                ))}
              </div>
              <div className="cv-coordinates" aria-live="polite">
                <b>
                  {t.cell(k, r, c)} · {n2(at(selected, r, c))}
                </b>
                <a href="#vision-calculation">{t2('See the math', '查看计算')}</a>
                <button type="button" onClick={() => choose({ ...pick, ...peak(selected) })}>
                  <LocateFixed />
                  {t2('Go to peak', '找到最大值')}
                </button>
              </div>
            </>
          ) : (
            <div className="cv-scores">
              {t.names.map((name, i) => (
                <button
                  key={i}
                  type="button"
                  aria-pressed={k === i}
                  onClick={() => choose({ ...pick, map: i })}
                >
                  {name}
                  <b>{n2(seen.scores[i]!)}</b>
                </button>
              ))}
            </div>
          )}
          <div className="cv-caption" role="status">
            <b>{focus[0]}</b> {focus[1]}
          </div>
          <Playback
            zh={zh}
            at={step}
            names={layerNames}
            playing={playing}
            play={(value) => {
              if (value) sweep(false);
              play(value);
            }}
            go={go}
            duration={5350}
          />
        </div>
        <div className="cv-results">
          <div className="tx-next" aria-live="polite">
            <h2>
              {t.guess}
              {!altBlank && (
                <span>
                  <Winner aria-hidden />
                  {t.names[prediction]}
                </span>
              )}
            </h2>
            {altBlank && <p className="tx-note">{t.blank}</p>}
            <ol>
              {t.names.map((name, n) => (
                <li key={name} data-best={n === prediction && !altBlank}>
                  <b>{name}</b>
                  <span className="tx-bar">
                    <i style={{ width: pct(displayed.shares[n]!), background: colors[n] }} />
                    {hide && <em style={{ left: pct(seen.shares[n]!) }} />}
                  </span>
                  <span>{pct(displayed.shares[n]!)}</span>
                </li>
              ))}
            </ol>
            <p className="tx-note">
              {t2(
                'The model always divides 100% among these four shapes.',
                '模型始终在四种形状之间分配 100% 的概率。',
              )}
            </p>
          </div>
          {field && excluded && selected ? (
            <div className="cv-cover">
              <h3>{t2('Cover this patch', '遮住这一块')}</h3>
              <div className="cv-patch">
                <div className="cv-mini">
                  <Pixels g={picture} top={1} ink />
                  <i data-hide={hide} style={box(r * field[0], c * field[0], field[1], SIZE)} />
                </div>
                <svg viewBox="0 0 49 94" aria-hidden="true">
                  <path d="M0 35L49 0V94L0 58Z" fill="var(--blue-soft)" stroke="var(--blue)" />
                </svg>
                <div className="cv-magnify" style={{ '--size': field[1] } as React.CSSProperties}>
                  {square(picture, r * field[0], c * field[0], field[1]).map((v, i) => (
                    <span key={i} style={{ '--ink-value': hide ? 0 : v } as React.CSSProperties}>
                      {field[1] <= 4 && shortInk(hide ? 0 : v)}
                    </span>
                  ))}
                </div>
              </div>
              <p>
                {t2(
                  `This activation can read a ${field[1]} × ${field[1]} patch. Remove its ink and predict again.`,
                  `当前数值看到 ${field[1]} × ${field[1]} 的区域。擦掉这块墨迹，再算一次。`,
                )}
              </p>
              <button
                className="cv-test"
                type="button"
                aria-pressed={hide}
                disabled={blank}
                onClick={() => {
                  play(false);
                  cover(!hide);
                }}
              >
                {hide
                  ? t2('Restore original', '恢复原图')
                  : t2('Test with patch covered', '遮住后再预测')}
              </button>
              {hide && (
                <div className="cv-change" role="status">
                  <b>
                    {t2('Activation', '激活值')} {n2(excluded.original)} → {n2(excluded.value)}
                  </b>
                  <p>
                    {t2(
                      'Bars show the covered result. Ticks mark the original. The stack keeps the original values.',
                      '柱长为遮挡后的结果，竖线标出原值。中间各层仍显示原图的数值。',
                    )}
                  </p>
                  {!excluded.changed && (
                    <p>
                      {t2(
                        'There was no ink here. Try the edge of the shape.',
                        '这块没有墨迹。试试图形的边缘。',
                      )}
                    </p>
                  )}
                </div>
              )}
            </div>
          ) : (
            <div className="cv-cover">
              <h3>{t2('Where does the score come from?', '分数从哪儿来？')}</h3>
              <p>
                {t2(
                  'Each of eight 4 × 4 maps adds its own weighted sum. Blue raises this score. Orange lowers it.',
                  '8 张 4 × 4 的图各自贡献一个加权和。蓝色提高当前分数，橙色降低分数。',
                )}
              </p>
              <div className="cv-votes">
                {seen.parts[k]!.map((v, i) => (
                  <span key={i} data-neg={v < 0}>
                    {i + 1}
                    <b>{n2(v)}</b>
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
      <section className="ex-cell" id="vision-calculation" tabIndex={-1}>
        <header className="cv-notes">
          <h2>{t.inside}</h2>
          <a href="#vision-scan">{t2('Try a filter of your own', '自己设计滤波器')} →</a>
        </header>
        <p>
          <b>{pick.stage === 'score' ? t.scoreHead(t.names[k]!) : t.cell(k, r, c)}</b>
          {field && <span className="tx-note"> {t.sees(field[1])}</span>}
        </p>
        {hide && excluded && (
          <p className="tx-note">
            {t2(
              'These sums use the uncovered drawing. The two predictions above compare it with the covered version.',
              '这里用未遮挡的原图计算。上方对比了遮挡前后的预测。',
            )}
          </p>
        )}
        {pick.stage === 'maps1' && equations.kind === 'filter' && (
          <>
            <div className="ex-pair cv-expression">
              <Numbers values={square(picture, r, c, 3)} caption={t.patch} />
              <span aria-hidden="true">×</span>
              <Numbers values={kernel1(k)} caption={t.filter} />
              <span aria-hidden="true">=</span>
              <Numbers
                values={equations.terms[0]!}
                caption={t2('Multiply matching cells', '对应位置相乘')}
              />
              <div className="cv-formula">
                <span>{t2('Sum the nine products', '九项相加')}</span>
                <b>
                  <Formula tex={String.raw`S\approx ${num(equations.parts[0]!, 4)}`} />
                </b>
                <span>{t2('Add bias and apply ReLU', '加偏置，经过 ReLU')}</span>
                <b>
                  <Formula
                    tex={String.raw`\max(0,${num(equations.before, 4)})\approx ${num(equations.after, 4)}`}
                  />
                </b>
              </div>
            </div>
            <p>
              {t2(
                'Weights are used in the order shown, without rotating the filter. This operation is cross-correlation, commonly called convolution in neural networks.',
                '按图中的顺序使用权重，卷积核不翻转。严格地说这是互相关运算，神经网络中通常称为卷积。',
              )}
            </p>
            <p className="tx-note">
              {t2(
                'S is the sum of the nine products. Add the bias b once, then apply ReLU. The display rounds after calculation.',
                'S 是九个乘积的和。加一次偏置 b，再经过 ReLU。显示数值时才四舍五入。',
              )}
            </p>
          </>
        )}
        {pick.stage === 'maps2' && (
          <>
            <p>{t.each}</p>
            <div className="ex-six">
              {seen.pool1.map((g, from) => (
                <div key={from}>
                  <b>
                    {t.from} {from + 1}
                  </b>
                  <Numbers values={square(g, r, c, 3)} caption={t.window} />
                  <Numbers values={kernel2(k, from)} caption={t.weights} />
                  <span>
                    {t.adds} <b>{n2(dot(square(g, r, c, 3), kernel2(k, from)))}</b>
                  </span>
                </div>
              ))}
            </div>
            <p className="tx-note">
              {t2(
                'Each map contributes one sum of nine products. Add those six contributions and one shared bias for this filter.',
                '每张图各算九个乘积的和。把六张图的贡献加起来，再加一次这个滤波器的偏置。',
              )}
            </p>
          </>
        )}
        {equations.kind === 'filter' && (
          <>
            <MathLine
              zh={zh}
              compact
              label={t2('Weighted sum plus bias', '加上偏置的加权和')}
              {...equations.weighted}
            />
            <MathLine
              zh={zh}
              compact
              label={t2('After ReLU', '经过 ReLU')}
              {...equations.activation}
            />
          </>
        )}
        {(pick.stage === 'maps1' || pick.stage === 'maps2') && (
          <p>
            {at(seen[pick.stage === 'maps1' ? 'raw1' : 'raw2'][k]!, r, c) > 0 ? t.keep : t.drop}{' '}
            <b>{n2(at(seen[pick.stage][k]!, r, c))}</b>
          </p>
        )}
        {(pick.stage === 'pool1' || pick.stage === 'pool2') && (
          <>
            <div className="ex-pair">
              <Numbers
                values={square(
                  seen[pick.stage === 'pool1' ? 'maps1' : 'maps2'][k]!,
                  2 * r,
                  2 * c,
                  2,
                )}
              />
            </div>
            {equations.kind === 'pool' && (
              <MathLine
                zh={zh}
                compact
                label={t2('One maximum from four cells', '四个数里选最大值')}
                {...equations.maximum}
              />
            )}
            <p>
              {t.largest} <b>{n2(at(seen[pick.stage][k]!, r, c))}</b>
            </p>
          </>
        )}
        {equations.kind === 'score' && (
          <>
            <p>{t.scoreText}</p>
            <MathLine
              zh={zh}
              compact
              label={t2('Eight contributions and the class bias', '八张图的贡献加上类别偏置')}
              {...equations.score}
            />
            <p className="tx-note">
              {t2(
                'For each class, subtract the highest score M before taking the exponential. This divides every weight by the same number, leaving the shares unchanged.',
                '每个类别的分数都先减去最高分 M，再取指数。所有权重相当于除以了同一个数，各自的占比不变。',
              )}
            </p>
            <MathLine
              zh={zh}
              compact
              label={t2(`Share for ${t.names[k]}`, `${t.names[k]}的占比`)}
              {...equations.prob}
            />
            <p>
              {t.scoreTotal} <b>{n2(seen.scores[k]!)}</b> · {t.share} <b>{pct(seen.shares[k]!)}</b>
            </p>
          </>
        )}
      </section>

      <CoverStudy
        picture={picture}
        names={t.names}
        shares={seen.shares}
        zh={zh}
        stop={() => {
          play(false);
          cover(false);
          sweep(false);
        }}
      />
      <div className="cv-details">
        <div className="ex-flow cv-atlas">
          <h2>{t2('All four sets of maps', '四组特征图')}</h2>
          {(Object.keys(view) as Stage[]).map((stage) => (
            <section key={stage}>
              <h3>{t.stages[stage][0]}</h3>
              <p className="tx-note">{t.stages[stage][1]}</p>
              <div className={`ex-maps is-${stage}`}>
                {seen[stage].map((g, m) => (
                  <MapButton
                    key={m}
                    g={g}
                    number={m + 1}
                    top={stageTop(seen[stage])}
                    label={t.map(m)}
                    chosen={pick.stage === stage && pick.map === m ? [r, c] : undefined}
                    onPick={(row, col) => choose({ stage, map: m, r: row, c: col })}
                  />
                ))}
              </div>
            </section>
          ))}
          <section>
            <h3>{t.score[0]}</h3>
            <p className="tx-note">{t.score[1]}</p>
            <div className="tx-examples">
              {t.names.map((name, n) => (
                <button
                  key={name}
                  type="button"
                  aria-pressed={pick.stage === 'score' && k === n}
                  onClick={() => choose({ stage: 'score', map: n, r: 0, c: 0 })}
                >
                  {name} <b>{n2(seen.scores[n]!)}</b>
                </button>
              ))}
            </div>
          </section>
        </div>
      </div>

      <section className="ex-slide" id="vision-scan" tabIndex={-1}>
        <div>
          <h2>{t.slide}</h2>
          <p className="tx-note">{t.slideHint}</p>
          <b>{t.kernel}</b>
          <div className="tx-examples">
            {Object.values(presets).map((p, n) => (
              <button
                key={n}
                type="button"
                aria-pressed={p.every((v, i) => v === kernel[i])}
                onClick={() => {
                  sweep(false);
                  setKernel(p);
                  setTyped(p.map(String));
                }}
              >
                {t.kernels[n]}
              </button>
            ))}
          </div>
          <p className="tx-note">{t.edit}</p>
          <div className="ex-kernel">
            {typed.map((v, i) => (
              <input
                key={i}
                value={v}
                inputMode="text"
                aria-invalid={coefficient(v) === undefined}
                aria-label={t.weightAt(Math.floor(i / 3), i % 3)}
                onChange={(e) => {
                  const next = typed.map((old, n) => (n === i ? e.target.value : old));
                  setTyped(next);
                  sweep(false);
                  const value = coefficient(e.target.value);
                  if (value !== undefined)
                    setKernel(kernel.map((old, n) => (n === i ? value : old)));
                }}
                onBlur={() => setTyped(kernel.map(String))}
              />
            ))}
          </div>
          {invalid && (
            <p role="alert">
              {t2(
                'Enter a number from −100 to 100. The scan still uses the last valid value.',
                '请输入 −100 到 100 之间的数字。扫描仍使用上一个有效值。',
              )}
            </p>
          )}
          <b>{t.stride}</b>
          <Choice
            name={t.stride}
            options={[
              [1, '1'],
              [2, '2'],
              [3, '3'],
            ]}
            value={stride}
            onChange={(n) => {
              sweep(false);
              setStride(n);
            }}
          />
          <b>{t.padding}</b>
          <Choice
            name={t.padding}
            options={[
              [0, '0'],
              [1, '1'],
              [2, '2'],
            ]}
            value={padding}
            onChange={(n) => {
              sweep(false);
              setPadding(n);
            }}
          />
          <b>{t.dilation}</b>
          <Choice
            name={t.dilation}
            options={[
              [1, '1'],
              [2, '2'],
              [3, '3'],
            ]}
            value={dilation}
            onChange={(n) => {
              sweep(false);
              setDilation(n);
            }}
          />
        </div>
        <div className="ex-before">
          <figure>
            <figcaption>{t.before}</figcaption>
            <div className="ex-paper is-still">
              <Pixels g={padded} top={1} ink />
              {padding > 0 && <u style={box(padding, padding, SIZE, padded.size)} />}
              {Array.from({ length: 9 }, (_, i) => (
                <i
                  key={i}
                  style={box(
                    cell[0] * stride + Math.floor(i / 3) * dilation,
                    cell[1] * stride + (i % 3) * dilation,
                    1,
                    padded.size,
                  )}
                />
              ))}
            </div>
          </figure>
          <figure>
            <figcaption>{t.after}</figcaption>
            <div style={{ width: `${((slid.size / padded.size) * 100).toFixed(2)}%` }}>
              <MapButton
                g={slid}
                top={Math.max(...slid.v.map(Math.abs))}
                label={t.result}
                chosen={cell}
                onPick={(a, b) => {
                  sweep(false);
                  setOut([a, b]);
                }}
              />
            </div>
          </figure>
          <p aria-live={sweeping ? 'off' : 'polite'}>
            {t.value(cell[0], cell[1], n2(at(slid, ...cell)))}
            <br />
            {t.size(
              `(${SIZE} + 2 × ${padding} − ${reach(3, dilation)}) ÷ ${stride} + 1${
                (SIZE + 2 * padding - reach(3, dilation)) % stride ? ` (${t.down})` : ''
              }`,
              outSize(SIZE, 3, slide),
            )}
            <br />
            <span className="tx-note">{t.covers}</span>
          </p>
          <MathLine
            zh={zh}
            compact
            label={t2('Output width, rounded down', '输出宽度，向下取整')}
            {...windowMath.size}
          />
          <p className="tx-note">
            {t2(
              'W is the input width. Padding p goes on both sides. D is the span of a filter with dilation d. Stride s is the distance between two window starts.',
              'W 是输入宽度，两侧各补 p 格。膨胀率为 d 时滤波器横跨 D 格，两个窗口起点的间隔是步长 s。',
            )}
          </p>
          <div className="cv-scan">
            <div>
              <button
                type="button"
                className="tx-add"
                onClick={() => {
                  play(false);
                  if (cursor === end && !sweeping) moveWindow(0);
                  sweep(!sweeping);
                }}
              >
                {sweeping ? t2('Pause scan', '暂停扫描') : t2('Scan the image', '开始扫描')}
              </button>
              <b>
                {cursor + 1} / {end + 1}
              </b>
            </div>
            <input
              aria-label={t2('Scan position', '扫描位置')}
              type="range"
              min="0"
              max={end}
              step="1"
              value={cursor}
              onChange={(e) => {
                sweep(false);
                moveWindow(+e.target.value);
              }}
            />
            <span>{t2('Products in the highlighted window', '黄色窗口内的逐项乘积')}</span>
            <Numbers
              values={kernel.map(
                (v, i) =>
                  v *
                  at(
                    padded,
                    cell[0] * stride + Math.floor(i / 3) * dilation,
                    cell[1] * stride + (i % 3) * dilation,
                  ),
              )}
            />
            <b>
              <Formula tex={String.raw`y\approx${num(at(slid, ...cell), 5)}`} />
            </b>
          </div>
          <p className="tx-note">
            {t2(
              'In the padded image P, row 1 and column 1 start at the top left. The highlighted window begins at (u, v). In the filter K, count offsets from zero. Each move in K skips forward d cells in P.',
              '补零后的图 P 从左上角的第 1 行第 1 列开始编号，窗口起点为 (u, v)。滤波器 K 内的偏移从 0 算起。在 K 里走一步，图 P 里就走 d 格。',
            )}
          </p>
          <MathLine
            zh={zh}
            compact
            label={t2('The highlighted output', '选中的输出值')}
            {...windowMath.pixel}
          />
        </div>
      </section>
    </div>
  );
}

export default withReadyControls(ConvolutionExplainer);
