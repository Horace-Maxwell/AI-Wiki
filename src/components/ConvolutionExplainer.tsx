import { useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react';
import model from '../data/shape-cnn.json';
import {
  at,
  bias1,
  bias2,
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
import type { Locale } from '../lib/types';
import { Choice } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

type Stage = 'maps1' | 'pool1' | 'maps2' | 'pool2';
type Pick = { stage: Stage | 'score'; map: number; r: number; c: number };
/** Square of the drawing that a cell in each stage can see: step between cells, and width. */
const view: Record<Stage, [number, number]> = {
  maps1: [1, 3],
  pool1: [2, 4],
  maps2: [2, 8],
  pool2: [4, 10],
};
const presets = {
  upright: [-1, 0, 1, -1, 0, 1, -1, 0, 1],
  flat: [-1, -1, -1, 0, 0, 0, 1, 1, 1],
  blur: [0.11, 0.11, 0.11, 0.11, 0.12, 0.11, 0.11, 0.11, 0.11],
  sharpen: [0, -1, 0, -1, 5, -1, 0, -1, 0],
};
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
    guess: 'The network’s answer:',
    blank:
      'Draw something first. With an empty picture the network still has to choose, so its answer means nothing.',
    stages: {
      maps1: [
        '1. First convolution: 6 filters',
        'A filter is the kernel from the pictures lesson: a small grid of weights. Each one slides a 3 × 3 window over the drawing. Darker means a stronger match. 20 × 20 each.',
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
    sumWord: 'sum',
    biasWord: 'bias',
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
    guess: '网络的答案：',
    blank: '先画点什么。图是空的时候，网络也必须选一个，这时的答案没有意义。',
    stages: {
      maps1: [
        '1. 第一次卷积：6 个滤波器',
        '滤波器就是图片那一课里的卷积核：一小格一小格的权重。每个滤波器拿一个 3 × 3 的窗口扫过整幅画。颜色越深，匹配得越好。每张 20 × 20。',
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
    sumWord: '总和',
    biasWord: '偏置',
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
function Pixels({ g, top, ink = false }: { g: Grid; top: number; ink?: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const context = ref.current?.getContext('2d');
    if (!context) return;
    const image = context.createImageData(g.size, g.size);
    g.v.forEach((v, p) => {
      const [red, green, blue] = ink ? [20, 28, 43] : v < 0 ? [194, 87, 26] : [7, 85, 255];
      image.data.set([red!, green!, blue!, 255 * Math.min(1, Math.abs(v) / (top || 1))], p * 4);
    });
    context.putImageData(image, 0, 0);
  }, [g, top, ink]);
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
  onPick,
}: {
  g: Grid;
  top: number;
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
      <Pixels g={g} top={top} />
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
const square = (g: Grid, r: number, c: number, width: number) =>
  Array.from({ length: width * width }, (_, i) =>
    at(g, r + Math.floor(i / width), c + (i % width)),
  );
const dot = (a: number[], b: number[]) => a.reduce((s, v, i) => s + v * b[i]!, 0);

export default function ConvolutionExplainer({ locale }: { locale: Locale }) {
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
  const blank = !picture.v.some((v) => v > 0.2);
  const best = seen.shares.indexOf(Math.max(...seen.shares));

  const mark = (from: [number, number], to: [number, number]) =>
    setPicture((p) => brush(p, from, to, tool === 'pen' ? 0.8 : 1.4, tool === 'pen' ? 1 : 0));
  const spot = (e: PointerEvent<HTMLElement>): [number, number] => {
    const b = e.currentTarget.getBoundingClientRect();
    return [((e.clientX - b.left) / b.width) * SIZE, ((e.clientY - b.top) / b.height) * SIZE];
  };
  const keyDraw = (e: KeyboardEvent) => {
    const now = pen ?? [SIZE / 2, SIZE / 2];
    const step = arrows[e.key];
    if (step) {
      e.preventDefault();
      const clip = (v: number) => Math.min(SIZE - 0.5, Math.max(0.5, v));
      setPen([clip(now[0] + step[1]), clip(now[1] + step[0])]);
    } else if (e.key === ' ') {
      e.preventDefault();
      setPen(now);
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
  const stageTop = (maps: Grid[]) => Math.max(...maps.map((g) => Math.max(...g.v)), 1e-9);
  const { map: k, r, c } = pick;

  return (
    <div className="tx">
      <div className="ex-conv">
        <div className="ex-draw">
          <h2>{t.draw}</h2>
          <div
            className="ex-paper"
            role="application"
            tabIndex={0}
            aria-label={t.canvas}
            onKeyDown={keyDraw}
            onBlur={() => setPen(undefined)}
            onPointerDown={(e) => {
              e.currentTarget.setPointerCapture(e.pointerId);
              last.current = spot(e);
              mark(last.current, last.current);
            }}
            onPointerMove={(e) => {
              if (!last.current) return;
              const to = spot(e);
              mark(last.current, to);
              last.current = to;
            }}
            onPointerUp={() => (last.current = undefined)}
            onPointerCancel={() => (last.current = undefined)}
          >
            <Pixels g={picture} top={1} ink />
            {field && <i style={box(r * field[0], c * field[0], field[1], SIZE)} />}
            {pen && <em style={box(pen[1] - 0.5, pen[0] - 0.5, 1, SIZE)} />}
          </div>
          <div className="tx-examples">
            <Choice
              name={t.tool}
              options={[
                ['pen', t.pen],
                ['eraser', t.eraser],
              ]}
              value={tool}
              onChange={setTool}
            />
            <button type="button" onClick={() => setPicture(grid(SIZE))}>
              {t.clear}
            </button>
          </div>
          <div className="tx-examples" role="group" aria-label={t.examples}>
            {t.names.map((name, n) => (
              <button key={name} type="button" onClick={() => setPicture(samples[n]!)}>
                {name}
              </button>
            ))}
          </div>
          <p className="tx-note">{t.hint}</p>
          <div className="tx-next" aria-live="polite">
            <h2>
              {t.guess}
              {!blank && <> {t.names[best]}</>}
            </h2>
            {blank && <p className="tx-note">{t.blank}</p>}
            <ol>
              {t.names.map((name, n) => (
                <li key={name}>
                  <b>{name}</b>
                  <span className="tx-bar">
                    <i style={{ width: pct(seen.shares[n]!) }} />
                  </span>
                  <span>{pct(seen.shares[n]!)}</span>
                </li>
              ))}
            </ol>
          </div>
        </div>
        <div className="ex-flow">
          {(Object.keys(view) as Stage[]).map((stage) => (
            <section key={stage}>
              <h3>{t.stages[stage][0]}</h3>
              <p className="tx-note">{t.stages[stage][1]}</p>
              <div className={`ex-maps is-${stage}`}>
                {seen[stage].map((g, m) => (
                  <MapButton
                    key={m}
                    g={g}
                    top={stageTop(seen[stage])}
                    label={t.map(m)}
                    chosen={pick.stage === stage && pick.map === m ? [r, c] : undefined}
                    onPick={(row, col) => setPick({ stage, map: m, r: row, c: col })}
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
                  onClick={() => setPick({ stage: 'score', map: n, r: 0, c: 0 })}
                >
                  {name} <b>{n2(seen.scores[n]!)}</b>
                </button>
              ))}
            </div>
          </section>
        </div>
      </div>

      <section className="ex-cell" aria-live="polite">
        <h2>{t.inside}</h2>
        <p>
          <b>{pick.stage === 'score' ? t.scoreHead(t.names[k]!) : t.cell(k, r, c)}</b>
          {field && <span className="tx-note"> {t.sees(field[1])}</span>}
        </p>
        {pick.stage === 'maps1' && (
          <>
            <div className="ex-pair">
              <Numbers values={square(picture, r, c, 3)} caption={t.patch} />
              <span aria-hidden="true">×</span>
              <Numbers values={kernel1(k)} caption={t.filter} />
            </div>
            <p>{t.multiply}</p>
            <p className="ex-math">
              {t.sumWord} {n2(dot(square(picture, r, c, 3), kernel1(k)))} + {t.biasWord}{' '}
              {n2(bias1[k]!)} = {n2(at(seen.raw1[k]!, r, c))}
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
            <p className="ex-math">
              {t.sumWord} {n2(at(seen.raw2[k]!, r, c) - bias2[k]!)} + {t.biasWord} {n2(bias2[k]!)} ={' '}
              {n2(at(seen.raw2[k]!, r, c))}
            </p>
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
            <p>
              {t.largest} <b>{n2(at(seen[pick.stage][k]!, r, c))}</b>
            </p>
          </>
        )}
        {pick.stage === 'score' && (
          <>
            <p>{t.scoreText}</p>
            <p className="ex-math">
              {seen.parts[k]!.map((v) => (v < 0 ? `(${n2(v)})` : n2(v))).join(' + ')} + {t.biasWord}{' '}
              {n2(model.out.b[k]!)}
            </p>
            <p>
              {t.scoreTotal} <b>{n2(seen.scores[k]!)}</b> · {t.share} <b>{pct(seen.shares[k]!)}</b>
            </p>
          </>
        )}
      </section>

      <section className="ex-slide">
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
                aria-label={t.weightAt(Math.floor(i / 3), i % 3)}
                onChange={(e) => {
                  const next = typed.map((old, n) => (n === i ? e.target.value : old));
                  setTyped(next);
                  const value = Number(e.target.value.replace('−', '-'));
                  if (e.target.value.trim() && Number.isFinite(value) && Math.abs(value) <= 100)
                    setKernel(kernel.map((old, n) => (n === i ? value : old)));
                }}
                onBlur={() => setTyped(kernel.map(String))}
              />
            ))}
          </div>
          <b>{t.stride}</b>
          <Choice
            name={t.stride}
            options={[
              [1, '1'],
              [2, '2'],
              [3, '3'],
            ]}
            value={stride}
            onChange={setStride}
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
            onChange={setPadding}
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
            onChange={setDilation}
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
                onPick={(a, b) => setOut([a, b])}
              />
            </div>
          </figure>
          <p aria-live="polite">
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
        </div>
      </section>
    </div>
  );
}
