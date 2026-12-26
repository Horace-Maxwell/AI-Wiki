import { useRef, useState, useEffect, useId, type CSSProperties } from 'react';
import type { Mlp, Pass } from '../../lib/backprop-net';
import { show } from '../../lib/lesson-math';
export const short = (v: number, d = 3) => {
  if (!Number.isFinite(v)) return v > 0 ? '∞' : v < 0 ? '−∞' : '?';
  if (v === 0) return '0';
  if (Math.abs(v) >= 1000 || Math.abs(v) < 1e-3)
    return v.toExponential(1).replaceAll('-', '−').replace('+', '');
  return show(v, d);
};
export const nodeName = (l: number, j: number) =>
  l < 0 ? `x${'₁₂₃'[j]}` : l === 2 ? 'p' : `${l ? 'g' : 'h'}${'₁₂₃'[j]}`;
export const weightName = (l: number, j: number, i: number) =>
  `${nodeName(l - 1, i)} → ${nodeName(l, j)}`;
export const paramName = (l: number, j: number, i?: number) =>
  i === undefined ? 'b · ' + nodeName(l, j) : weightName(l, j, i);
type GraphProps = {
  net: Mlp;
  pass: Pass;
  stage: number;
  picked: string;
  select: (key: string) => void;
  zh: boolean;
  label: string;
  playing: boolean;
};
const positive = '#3bedff',
  negative = '#ffad42',
  zero = '#b6c7e6';
const hue = (x: number) => (x < 0 ? negative : x > 0 ? positive : zero);
const palettes = [
  ['#91fbff', '#159bee', '#09295c', '#43dfff'],
  ['#ccc8ff', '#625cf3', '#141e55', '#9887ff'],
  ['#cabfff', '#6951eb', '#14194c', '#af93ff'],
  ['#87f7ff', '#077bda', '#071f53', '#58daff'],
  ['#fff8b2', '#e3841f', '#4b210f', '#ffbc40'],
] as const;
const compact = (x: number) =>
  Math.abs(x) >= 10 ? short(x, 1) : Math.abs(x) < 0.01 && x !== 0 ? short(x, 3) : short(x, 2);
const signed = (x: number) => (x > 0 ? '+' : '') + short(x, 2);

export default function GradientGraph({
  net,
  pass,
  stage,
  picked,
  select,
  zh,
  label,
  playing,
}: GraphProps) {
  const id = useId().replaceAll(':', '');
  const ref = useRef<SVGSVGElement>(null);
  const [portrait, vertical] = useState(false);
  const [hovered, highlight] = useState('');
  const inspect = hovered || picked;
  const back = stage > 3;
  const focus = back ? 7 - stage : stage + 1;
  const [, index, row, source] = inspect.split('-').map(Number) as [
    number,
    number,
    number,
    number | undefined,
  ];
  const knownSlope = (l: number) => stage >= 6 - l;
  const maxWeight = Math.max(...net.w.flat(2).map(Math.abs), 1e-9);
  const maxGrad = Math.max(...pass.dw.flat(2).map(Math.abs), 1e-9);
  const position = (c: number, n = 0) => {
    const d = n - ([0.5, 1, 1, 0, 0][c] ?? 0);
    return portrait
      ? { x: 178 + d * 112, y: [55, 192, 333, 468, 576][c]! }
      : { x: [83, 315, 542, 766, 915][c]!, y: 243 + d * (c === 0 ? 163 : 141) };
  };
  useEffect(() => {
    const el = ref.current!;
    const container = el.parentElement!;
    const resize = () => vertical(container.clientWidth < 705);
    const ro = new ResizeObserver(resize);
    ro.observe(container);
    resize();
    return () => ro.disconnect();
  }, []);
  const headers = zh
    ? ['输入 x', '隐层 h', '隐层 g', '输出 p', '损失']
    : ['Input x', 'Layer h', 'Layer g', 'Output', 'Loss'];
  const drawEdge = (l: number, j: number, i: number, w: number) => {
    const key = `w-${l}-${j}-${i}`;
    const signal = l === 3;
    const known = signal ? stage >= 3 : back ? knownSlope(l) : stage >= l;
    const slope = signal ? pass.da[2]![0]! : pass.dw[l]![j]![i]!;
    const v = back ? slope : w;
    const size = signal ? 0.4 : Math.min(1, Math.abs(v) / (back ? maxGrad : maxWeight));
    const color = signal ? '#e8efff' : !known ? '#8191b5' : hue(v);
    const selected = inspect === key;
    const adjacent =
      ((inspect.startsWith('n') || inspect.startsWith('b')) &&
        ((index === l && row === j) || (index === l - 1 && row === i))) ||
      (signal && inspect === 'loss');
    const emphasis = selected || adjacent;
    const active = signal ? stage === 3 || stage === 4 : back ? l === 6 - stage : l === stage;
    const a = position(l, i),
      b = position(l + 1, j);
    const length = Math.hypot(b.x - a.x, b.y - a.y);
    const dx = (b.x - a.x) / length,
      dy = (b.y - a.y) / length;
    const r = portrait ? 26 : 37,
      bound = signal ? (portrait ? 24 : 43) : r;
    const start = { x: a.x + dx * (r + 2), y: a.y + dy * (r + 2) };
    const end = { x: b.x - dx * (bound + 2), y: b.y - dy * (bound + 2) };
    const path = back
      ? `M${end.x} ${end.y}L${start.x} ${start.y}`
      : `M${start.x} ${start.y}L${end.x} ${end.y}`;
    const arrow = back ? start : end;
    const labelX = start.x + (end.x - start.x) * 0.54;
    const labelY = start.y + (end.y - start.y) * (portrait ? 0.68 : 0.54);
    const edgeName = signal ? (zh ? '输出到损失' : 'Output to loss') : weightName(l, j, i);
    const thin = (portrait ? 1.15 : 1.45) + (portrait ? 3.3 : 4.1) * size;
    const text = signal ? '' : back && !known ? '?' : signed(v);
    return (
      <g
        key={key}
        className="bp-edge"
        style={{ '--beam': color } as CSSProperties}
        data-used={known}
        data-bright={emphasis}
        data-signal={signal}
        onClick={() => select(signal ? 'loss' : key)}
        onPointerEnter={(e) => {
          if (!signal && e.pointerType === 'mouse') highlight(key);
        }}
        onPointerLeave={() => highlight('')}
      >
        <title>
          {edgeName +
            (signal
              ? ''
              : ' · w = ' + short(w, 5) + (knownSlope(l) ? ' · ∂L/∂w = ' + short(slope, 5) : ''))}
        </title>
        <g opacity={selected || adjacent ? 1 : !known ? 0.36 : inspect.startsWith('w') ? 0.48 : 1}>
          {selected && (
            <path d={path} fill="none" stroke="#ffe586" opacity=".63" strokeWidth={thin + 6} />
          )}
          <path
            className="bp-link"
            d={path}
            pathLength={100}
            fill="none"
            strokeWidth={thin}
            stroke={color}
            strokeDasharray={!known ? '3 4' : undefined}
          />
          {known && (
            <path
              d="M-10 -4 L1 0 -10 4 -7 0 Z"
              transform={`translate(${arrow.x} ${arrow.y}) rotate(${(Math.atan2(dy, dx) * 180) / Math.PI + (back ? 180 : 0)}) scale(${portrait ? 0.8 : 1.15})`}
              fill={color}
            />
          )}
          {known && v !== 0 && (emphasis || active || stage === 3) && (
            <path
              className="bp-pulse"
              d={path}
              fill="none"
              pathLength={100}
              stroke="white"
              strokeWidth={thin * 0.79}
              strokeDasharray="11 115"
              strokeLinecap="round"
              style={{
                animationDelay: `${(back ? 3 - l : l) * 0.16 + (i + j) * 0.03}s`,
                animationIterationCount: playing ? 'infinite' : 2,
              }}
              key={stage + '.' + inspect}
            />
          )}
        </g>
        <path d={path} stroke="transparent" strokeWidth={portrait ? 12 : 17} fill="none" />
        {!signal &&
          (selected ||
            (!portrait &&
              known &&
              !inspect.startsWith('w') &&
              (l === 2 ||
                (i === j && j !== 1 && l === 1) ||
                (l === 0 && ((j === 0 && i === 0) || (j === 2 && i === 1)))))) && (
            <text
              x={labelX}
              y={labelY - (portrait ? 6 : 8)}
              fill={color}
              className="bp-float"
              textAnchor="middle"
            >
              {text}
            </text>
          )}
      </g>
    );
  };
  const drawNode = (c: number, n: number, v: number) => {
    const l = c - 1,
      key = c === 4 ? 'loss' : `n-${l}-${n}`;
    const { x, y } = position(c, n);
    const known = stage >= l;
    const chosen = inspect === key || inspect === `b-${l}-${n}`;
    const waiting = !known;
    const hot = chosen || c === focus;
    const r = portrait ? 26 : 37;
    const value = c === 4 ? short(v) : compact(v);
    const name = c === 4 ? 'L' : nodeName(l, n);
    const slope = c && c !== 4 && knownSlope(l) ? pass.da[l]![n] : undefined;
    const glow = chosen || c === 4 ? '#ffd25a' : palettes[c]![3];
    const f = c === 4 ? `url(#${id}-loss)` : `url(#${id}-c${c})`;
    return (
      <g
        key={key}
        transform={`translate(${x} ${y})`}
        className="bp-unit"
        data-active={chosen}
        data-hot={hot}
        data-known={known}
        onClick={() => c && select(key)}
        style={{ '--beam': glow } as CSSProperties}
      >
        <title>
          {name +
            ' = ' +
            (known ? short(v, 6) : '?') +
            (slope === undefined ? '' : ' · ∂L/∂' + name + ' = ' + short(slope, 6))}
        </title>
        {c === 4 ? (
          <rect
            x={portrait ? -44 : -43}
            y={portrait ? -22 : -37}
            width={portrait ? 88 : 86}
            height={portrait ? 44 : 74}
            rx={14}
            fill={f}
            stroke={glow}
          />
        ) : (
          <circle r={r} fill={f} stroke={glow} />
        )}
        {chosen && c !== 4 && (
          <circle className="bp-ring" r={r + 5} fill="none" stroke={glow} strokeWidth="1.4" />
        )}
        <text className="bp-unit-name" textAnchor="middle" y={portrait ? -6 : -9}>
          {name}
        </text>
        <text
          className="bp-number"
          textAnchor="middle"
          y={portrait ? 13 : 18}
          style={{ fontSize: (portrait ? 17 : 23) * Math.min(1, 4.1 / value.length) }}
        >
          {waiting ? '?' : value}
        </text>
        {slope !== undefined && (
          <text
            textAnchor="middle"
            className="ex-slope"
            x={portrait && c === 3 ? 92 : 0}
            y={portrait ? (c === 3 ? 4 : 46) : 58}
            fill={hue(slope)}
          >
            ∂L/∂{name}{' '}
            <tspan x={portrait && c === 3 ? 92 : 0} dy={portrait ? 15 : 18}>
              {short(slope)}
            </tspan>
          </text>
        )}
      </g>
    );
  };
  const ann = inspect.startsWith('w')
    ? {
        name: weightName(index, row, source!),
        v: net.w[index]![row]![source!]!,
        g: pass.dw[index]![row]![source!]!,
      }
    : inspect.startsWith('b')
      ? { name: paramName(index, row), v: net.b[index]![row]!, g: pass.dz[index]![row]! }
      : undefined;
  return (
    <div className="bp-circuit">
      <svg
        ref={ref}
        className="bp-glass"
        viewBox={portrait ? '0 0 356 618' : '0 0 996 476'}
        role="img"
        aria-label={label}
        data-vertical={portrait}
        onPointerLeave={() => highlight('')}
      >
        <defs>
          <linearGradient id={id + '-loss'} x1="0" y1="0" x2=".17" y2="1">
            <stop stopColor="#ffd463" />
            <stop offset=".15" stopColor="#96460d" />
            <stop offset=".47" stopColor="#481d12" />
            <stop offset=".89" stopColor="#934515" />
            <stop offset="1" stopColor="#ffc351" />
          </linearGradient>
          {palettes.map(([rim, light, core], i) => (
            <radialGradient key={i} id={`${id}-c${i}`} cx=".5" cy=".55" r=".58" fx=".49" fy=".74">
              <stop offset="0%" stopColor={light} />
              <stop offset=".53" stopColor={core} />
              <stop offset=".80" stopColor={light} />
              <stop offset=".93" stopColor={rim} />
              <stop offset="1" stopColor={light} />
            </radialGradient>
          ))}
        </defs>
        {!portrait &&
          headers.map((name, c) => (
            <g
              key={c}
              transform={`translate(${position(c).x} 35)`}
              className="bp-top"
              style={{ '--beam': palettes[c]![3] } as CSSProperties}
            >
              <rect x="-55" width="110" y="-17" height="34" rx="14" />
              <text y="6" textAnchor="middle">
                {name}
              </text>
            </g>
          ))}
        {net.w
          .flatMap((rows, a) => rows.flatMap((row, j) => row.map((w, i) => [a, j, i, w] as const)))
          .sort(
            (a, b) =>
              Number(`w-${a[0]}-${a[1]}-${a[2]}` === inspect) -
              Number(`w-${b[0]}-${b[1]}-${b[2]}` === inspect),
          )
          .map((args) => drawEdge(...args))}
        {drawEdge(3, 0, 0, 1)}
        {pass.a.map((ns, c) => ns.map((v, n) => drawNode(c, n, v)))}
        {drawNode(4, 0, pass.loss)}
      </svg>
      <div className="bp-legend">
        <span>
          <i />
          {zh ? '正' : 'Positive'}
        </span>
        <span>
          <i />
          {zh ? '负' : 'Negative'}
        </span>
        <span>
          {ann ? (
            <>
              {ann.name} · {inspect.startsWith('w') ? 'w' : 'b'} = {short(ann.v, 4)}
              {knownSlope(index) ? ' · ' + (zh ? '梯度 ' : 'gradient ') + short(ann.g, 5) : ''}
            </>
          ) : back ? (
            zh ? (
              '粗细表示权重梯度的绝对值，灰色待算。'
            ) : (
              'Thickness shows gradient magnitude. Gray lines wait their turn.'
            )
          ) : zh ? (
            '线越粗，权重的绝对值越大。点线或圆圈查看详情。'
          ) : (
            'Thicker lines mean larger absolute weights. Select a line or a neuron.'
          )}
        </span>
      </div>
    </div>
  );
}
