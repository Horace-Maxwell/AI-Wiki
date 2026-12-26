import type { ReactNode } from 'react';
import { show } from '../../lib/lesson-math';
import '../../styles/lessons.css';

const round = (v: number) => Math.round(v * 100) / 100;
/** A share as a CSS width. */
export const percent = (share: number) => `${round(share * 100)}%`;

type Range = readonly [number, number];
export const frame = { width: 560, height: 340, left: 60, right: 20, top: 34, bottom: 54 };

/** Height that makes one unit across as long as one unit up, so angles look true. */
export const evenHeight = (x: Range, y: Range) =>
  ((frame.width - frame.left - frame.right) * (y[1] - y[0])) / (x[1] - x[0]) +
  frame.top +
  frame.bottom;

/** A plain chart frame. Children receive functions that turn values into positions. */
export function Plot({
  x,
  y,
  xTicks,
  yTicks,
  yFormat,
  xLabel,
  yLabel,
  label,
  even = false,
  children,
}: {
  x: Range;
  y: Range;
  xTicks: readonly number[];
  yTicks: readonly number[];
  yFormat?: (value: number) => string;
  xLabel: string;
  yLabel: string;
  label: string;
  even?: boolean;
  children: (X: (v: number) => number, Y: (v: number) => number) => ReactNode;
}) {
  const { width, left, right, top, bottom } = frame;
  const height = even ? evenHeight(x, y) : frame.height;
  // Rounded, because servers and browsers can disagree in the last digit.
  const X = (v: number) => round(left + ((v - x[0]) / (x[1] - x[0])) * (width - left - right));
  const Y = (v: number) =>
    round(height - bottom - ((v - y[0]) / (y[1] - y[0])) * (height - top - bottom));
  return (
    <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
      {yTicks.map((v) => (
        <g key={v}>
          <path
            d={`M${left} ${Y(v)}H${width - right}`}
            className={v === 0 ? 'knob-axis' : 'knob-grid'}
          />
          <text x={left - 8} y={Y(v) + 5} textAnchor="end">
            {yFormat ? yFormat(v) : show(v)}
          </text>
        </g>
      ))}
      {xTicks.map((v) => (
        <text key={v} x={X(v)} y={height - bottom + 22} textAnchor="middle">
          {show(v)}
        </text>
      ))}
      {x[0] < 0 && x[1] > 0 && (
        <path d={`M${X(0)} ${top}V${height - bottom}`} className="knob-axis" />
      )}
      <text x={width - right} y={height - 8} textAnchor="end">
        {xLabel}
      </text>
      <text x={left} y="18">
        {yLabel}
      </text>
      {children(X, Y)}
    </svg>
  );
}

/** Points along a curve as an SVG path. Values outside the frame are left out. */
export function curvePath(
  f: (x: number) => number,
  x: Range,
  y: Range,
  X: (v: number) => number,
  Y: (v: number) => number,
) {
  const points: string[] = [];
  for (let i = 0; i <= 160; i++) {
    const at = x[0] + ((x[1] - x[0]) * i) / 160;
    const value = f(at);
    if (value < y[0] - 1e-9 || value > y[1] + 1e-9) continue;
    points.push(`${X(at).toFixed(1)} ${Y(value).toFixed(1)}`);
  }
  return `M${points.join('L')}`;
}

export function Slider({
  name,
  value,
  min,
  max,
  step,
  onChange,
  digits = 1,
}: {
  name: ReactNode;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (value: number) => void;
  digits?: number;
}) {
  return (
    <label>
      <span>
        {name} <b>{show(value, digits)}</b>
      </span>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </label>
  );
}

/** A row of buttons where one is chosen. */
export function Choice<T extends string | number>({
  name,
  options,
  value,
  onChange,
}: {
  name: string;
  options: readonly (readonly [T, ReactNode, string?])[];
  value: T;
  onChange: (value: T) => void;
}) {
  return (
    <div className="pycell-bar knob-choice" role="group" aria-label={name}>
      {options.map(([id, text, label]) => (
        <button
          key={id}
          type="button"
          aria-label={label}
          aria-pressed={id === value}
          onClick={() => onChange(id)}
        >
          {text}
        </button>
      ))}
    </div>
  );
}
