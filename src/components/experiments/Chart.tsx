import type { ReactNode } from 'react';
import type { Point } from '../../lib/lab-engine';
import { metric as m } from '../../lib/experiment-inspect';
export const colors = ['#3beaff', '#c1a1ff', '#ffca48', '#75fda0', '#ff8fa4'];
export const blue = colors[0]!,
  violet = colors[1]!,
  gold = colors[2]!,
  mint = colors[3]!,
  coral = colors[4]!;
export const pixel = (n: number) => +n.toFixed(2);
export const xy = (x: number, y: number) => [pixel(x), pixel(y)].join(' ');
export const between = (v: number, x: number, y: number) => Math.min(y, Math.max(v, x));
export function Chart({
  children,
  label,
  height = 354,
  width = 660,
  className = '',
}: {
  children: ReactNode;
  label: string;
  height?: number;
  width?: number;
  className?: string;
}) {
  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      role="img"
      aria-label={label}
      className={'xl-figure ' + className}
    >
      <defs>
        {colors.map((v, i) => (
          <g key={i}>
            <radialGradient id={'xp-dot' + i} cx=".34" cy=".28" r=".76">
              <stop stopColor="#fff" />
              <stop offset=".4" stopColor={v} />
              <stop offset="1" stopColor={v} stopOpacity=".48" />
            </radialGradient>
            <linearGradient id={'xp-block' + i} x2="0" y2="1">
              <stop stopColor={v} stopOpacity=".88" />
              <stop offset=".14" stopColor={v} stopOpacity=".49" />
              <stop offset=".46" stopColor={v} stopOpacity=".17" />
              <stop offset=".9" stopColor={v} stopOpacity=".23" />
              <stop offset="1" stopColor={v} stopOpacity=".57" />
            </linearGradient>
            <marker
              id={'xp-end' + i}
              markerWidth="9"
              markerHeight="9"
              refX="8"
              refY="4"
              viewBox="0 0 9 8"
              orient="auto"
              markerUnits="userSpaceOnUse"
            >
              <path d="M0 0L9 4L0 8L2 4Z" fill={v} />
            </marker>
          </g>
        ))}
      </defs>
      {children}
    </svg>
  );
}
export function Node({
  x,
  y,
  w = 124,
  h = 46,
  children,
  c = 0,
  active = false,
  s = 23,
  dim = false,
}: {
  x: number;
  y: number;
  w?: number;
  h?: number;
  children: ReactNode;
  c?: number;
  active?: boolean;
  s?: number;
  dim?: boolean;
}) {
  return (
    <g
      transform={`translate(${xy(x, y)})`}
      className={'xl-shape' + (active ? ' is-lit' : '')}
      opacity={dim ? 0.45 : 1}
    >
      <rect
        x={-w / 2}
        y={-h / 2}
        width={w}
        height={h}
        rx={Math.min(13, h / 3)}
        fill="#042554"
        stroke={colors[c]}
        strokeWidth={active ? 2.6 : 1.4}
      />
      <rect
        x={-w / 2}
        y={-h / 2}
        width={w}
        height={h}
        rx={Math.min(13, h / 3)}
        fill={`url(#xp-block${c})`}
      />
      <text textAnchor="middle" y={s * 0.34} fill="#fff" fontWeight="720" fontSize={s}>
        {children}
      </text>
    </g>
  );
}
export function Orb({
  x,
  y,
  c = 0,
  r = 7,
  active = false,
  label,
}: {
  x: number;
  y: number;
  c?: number;
  r?: number;
  active?: boolean;
  label?: string;
}) {
  return (
    <g className={active ? 'xl-orb is-lit' : 'xl-orb'}>
      {active && (
        <circle
          cx={pixel(x)}
          cy={pixel(y)}
          r={r + 5}
          stroke={colors[c]}
          strokeWidth="2.5"
          fill="none"
        />
      )}
      <circle
        cx={pixel(x)}
        cy={pixel(y)}
        r={r}
        fill={`url(#xp-dot${c})`}
        stroke={active ? 'white' : colors[c]}
        strokeWidth={active ? 1.8 : 1}
      >
        {label && <title>{label}</title>}
      </circle>
    </g>
  );
}
export function Arrow({
  path,
  c = 0,
  on = true,
  dotted = false,
  weight = 3,
  head = true,
}: {
  path: string;
  c?: number;
  on?: boolean;
  dotted?: boolean;
  weight?: number;
  head?: boolean;
}) {
  return (
    <g className="xl-link" opacity={on ? 1 : 0.22}>
      <path
        d={path}
        fill="none"
        stroke={colors[c]}
        strokeWidth={pixel(weight)}
        strokeLinecap="round"
        markerEnd={head ? `url(#xp-end${c})` : undefined}
        strokeDasharray={dotted ? '6 6' : undefined}
      />
      {on && !dotted && (
        <path
          d={path}
          className="xl-flow"
          stroke="#fff"
          strokeWidth={pixel(weight * 0.55)}
          strokeDasharray="2.5 18"
          strokeLinecap="round"
          fill="none"
        />
      )}
    </g>
  );
}
export function grid(x0: number, x1: number, y0: number, y1: number, matched = false) {
  if (matched) {
    const scale = Math.min(540 / (x1 - x0), 272 / (y1 - y0)),
      mx = (x0 + x1) / 2,
      my = (y0 + y1) / 2;
    x0 = mx - 270 / scale;
    x1 = mx + 270 / scale;
    y0 = my - 136 / scale;
    y1 = my + 136 / scale;
  }
  const X = (v: number) => pixel(73 + (540 * (v - x0)) / (x1 - x0)),
    Y = (v: number) => pixel(304 - (272 * (v - y0)) / (y1 - y0));
  const axis = (
    <g className="xl-gridlines">
      <defs>
        <clipPath id="xp-box">
          <rect x="65" y="21" width="558" height="292" />
        </clipPath>
      </defs>
      {Array.from({ length: 5 }, (_, i) => {
        const a = x0 + (i * (x1 - x0)) / 4,
          b = y0 + (i * (y1 - y0)) / 4;
        return (
          <g key={i}>
            <path d={`M${X(a)} 32V304M73 ${Y(b)}H613`} stroke="#5889bb62" fill="none" />
            <text x={X(a)} y="334" textAnchor="middle">
              {m(a, 1)}
            </text>
            <text x="63" y={Y(b) + 6} textAnchor="end">
              {m(b, 1)}
            </text>
          </g>
        );
      })}
      {x0 <= 0 && x1 >= 0 && <path d={`M${X(0)} 32V304`} stroke="#a1c8f9" strokeWidth="1.4" />}
      {y0 <= 0 && y1 >= 0 && <path d={`M73 ${Y(0)}H613`} stroke="#a1c8f9" strokeWidth="1.4" />}
    </g>
  );
  return {
    X,
    Y,
    axis,
    path: (data: Point[]) => 'M' + data.map((p) => xy(X(p.x), Y(p.y))).join('L'),
  };
}
export function Pick({
  n,
  value,
  name,
  go,
  min = 0,
  display,
}: {
  n: number;
  value: number;
  name: string;
  go: (v: number) => void;
  min?: number;
  display?: string;
}) {
  return (
    <label className="xl-pick">
      <span>
        {name} <b>{display ?? value}</b>
      </span>
      <input
        type="range"
        aria-label={name}
        min={min}
        max={n}
        step={1}
        value={value}
        onChange={(e) => go(e.target.valueAsNumber)}
      />
    </label>
  );
}
export function Strip({
  labels,
  at,
  onPick,
  name,
}: {
  labels: string[];
  at: number;
  onPick: (i: number) => void;
  name: string;
}) {
  return (
    <div role="group" className="xl-strip" aria-label={name}>
      {labels.map((s, i) => (
        <button key={i} type="button" aria-pressed={i === at} onClick={() => onPick(i)}>
          {s}
        </button>
      ))}
    </div>
  );
}
export function Hint({
  stage,
  children,
  work,
}: {
  stage: number;
  children: ReactNode[];
  work?: ReactNode;
}) {
  return (
    <div className="xl-hint">
      {work && <b>{work}</b>}
      <p>{children[stage]}</p>
    </div>
  );
}
