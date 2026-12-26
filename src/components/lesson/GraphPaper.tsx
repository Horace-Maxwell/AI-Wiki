import { useId, useRef, type ReactNode, type PointerEvent } from 'react';
import type { Pair } from '../../lib/lesson-math';
import { show } from '../../lib/lesson-math';
import { scales, sampleLine, type Bounds } from '../../lib/plot-geometry';
import './graph-paper.css';

export const graphFrame = { left: 52, top: 31, w: 436, h: 296, width: 524, height: 382 };
export type Coords = ReturnType<typeof scales>;
export function paperScale(domain: Bounds) {
  const { left, top, w, h } = graphFrame;
  return scales(domain, left, top, w, h);
}
interface Props extends Bounds {
  ticks: readonly [readonly number[], readonly number[]];
  label: string;
  horizontal: string;
  vertical: string;
  yTick?: (value: number) => string;
  onInput?: (v: number) => void;
  resolution?: number;
  children: (coords: Coords) => ReactNode;
  f?: (x: number) => number;
}
export function GraphPaper({
  x,
  y,
  ticks,
  label,
  horizontal,
  vertical,
  yTick,
  onInput,
  resolution = 1,
  children,
  f,
}: Props) {
  const plane = paperScale({ x, y });
  const { X, Y, xValue } = plane;
  const { left, top, w, h, width, height } = graphFrame;
  const id = useId();
  const down = useRef<number | null>(null);
  const read = (e: PointerEvent<SVGSVGElement>) => {
    const matrix = e.currentTarget.getScreenCTM();
    if (!matrix || !onInput) return;
    const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(matrix.inverse());
    onInput(xValue(pt.x, resolution));
  };
  const edgeY = Y(Math.max(y[0], Math.min(y[1], 0)));
  const edgeX = X(Math.max(x[0], Math.min(x[1], 0)));
  return (
    <svg
      className="graph-paper"
      viewBox={`0 0 ${width} ${height}`}
      role="img"
      aria-label={label}
      data-touch={!!onInput}
      onPointerDown={(e) => {
        if (!onInput || !e.isPrimary || e.button !== 0) return;
        down.current = e.pointerId;
        e.currentTarget.setPointerCapture(e.pointerId);
        read(e);
      }}
      onPointerMove={(e) => {
        if (down.current === e.pointerId) read(e);
      }}
      onLostPointerCapture={() => (down.current = null)}
      onPointerUp={() => (down.current = null)}
      onPointerCancel={() => (down.current = null)}
    >
      <defs>
        <linearGradient id={id + 'wash'} x1="0" x2="0" y1="0" y2="1">
          <stop stopColor="#39d6ff" stopOpacity=".24" />
          <stop offset="1" stopColor="#101c51" stopOpacity=".015" />
        </linearGradient>
      </defs>
      {ticks[1].map((t) => (
        <g key={t}>
          <path d={`M${left} ${Y(t)}h${w}`} className="paper-grid" />
          <text x={left - 12} y={Y(t) + 6} textAnchor="end">
            {yTick ? yTick(t) : show(t)}
          </text>
        </g>
      ))}
      {ticks[0].map((t) => (
        <g key={t}>
          <path d={`M${X(t)} ${top}v${h}`} className="paper-grid" />
          <text x={X(t)} y={top + h + 27} textAnchor="middle">
            {show(t)}
          </text>
        </g>
      ))}
      {f && (
        <path
          fill={`url(#${id}wash)`}
          d={`${sampleLine(x[0], x[1], f, X, Y)}L${X(x[1])} ${edgeY}H${X(x[0])}Z`}
        />
      )}
      <path
        className="paper-axis"
        d={`M${left} ${edgeY}h${w + 15}m-8 -5 8 5 -8 5M${edgeX} ${top + h}V${top - 12}m-5 8 5 -8 5 8`}
      />
      <text x={left + 6} y="17" className="axis-label">
        {vertical}
      </text>
      <text x={left + w} y={height - 5} textAnchor="end" className="axis-label">
        {horizontal}
      </text>
      {f && <path className="paper-curve" d={sampleLine(x[0], x[1], f, X, Y)} />}
      {children(plane)}
    </svg>
  );
}
export function PlotHandle({
  cx,
  cy,
  selected = false,
}: {
  cx: number;
  cy: number;
  selected?: boolean;
}) {
  return (
    <g transform={`translate(${cx} ${cy})`} className="plot-handle">
      {selected && <circle className="plot-ring" r={15} />}
      <circle r={7} className="plot-dot" />
      <circle cx="-1.8" cy="-1.9" r={2.8} className="plot-sparkle" />
    </g>
  );
}
export function EquationPlate({
  at,
  label,
  color = 'cyan',
  align = 'start',
}: {
  at: Pair;
  label: string;
  color?: 'cyan' | 'gold' | 'violet';
  align?: 'start' | 'end' | 'middle';
}) {
  const width = label.length * 11.45 + 25;
  const x = at[0] - (align === 'end' ? width : align === 'middle' ? width / 2 : 0);
  return (
    <g className={'plot-plate ' + color} transform={`translate(${x} ${at[1]})`}>
      <rect width={width} height={36} rx={10} />
      <text textAnchor="middle" x={width / 2} y={24}>
        {label}
      </text>
    </g>
  );
}
