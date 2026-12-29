import type { Locale } from '../../lib/types';
import type { Trace } from '../../lib/paper-trace';
import { traceValue } from '../../lib/paper-trace';
import { useEffect, useRef, useState } from 'react';

export function InputPlot({
  t,
  locale,
  index,
  step,
  onSelect,
}: {
  t: Trace;
  locale: Locale;
  index: number;
  step: number;
  onSelect: (i: number) => void;
}) {
  const zh = locale === 'zh',
    col = step + 1;
  const values = t.rows.map((r) => r[col]!);
  const low = Math.min(0, ...values),
    high = Math.max(0, ...values);
  const min = low,
    max = high === low ? 1 : high,
    span = max - min;
  // Width and height are *CSS pixels*. Reserve a real label gutter on a narrow
  // scrollport, and budget the full width of each visible input label.
  const plot = useRef<HTMLDivElement>(null);
  const [w, setWidth] = useState(380);
  useEffect(() => {
    if (!plot.current) return;
    const measure = new ResizeObserver(([e]) => {
      if (e?.contentRect.width) setWidth(Math.max(180, Math.floor(e.contentRect.width)));
    });
    measure.observe(plot.current);
    return () => measure.disconnect();
  }, []);
  const short = (v: number) => {
    const n = Number(v.toPrecision(3));
    return String(n).length > 6 ? n.toExponential(1).replace('e+', 'e') : String(n);
  };
  const gutter = 10 + 8 * Math.max(short(min).length, short(max).length, 2);
  const width = (w - gutter - 5) / values.length;
  const X = (i: number) => gutter + (i + 0.5) * width;
  const Y = (v: number) => 130 - (110 * (v - min)) / span;
  const r = Math.max(1.8, Math.min(5, width * 0.32));
  const labels: { l: number; r: number; i: number; x: number; v: string }[] = [];
  const last = t.rows.length - 1;
  for (const i of [index, 0, last, Math.floor(last / 2), ...values.keys()]) {
    const v = traceValue(t.rows[i]![0]!);
    const half = 4.5 * v.length + 3;
    const x = Math.min(w - half, Math.max(gutter + half, X(i)));
    if (
      labels.some((a) => a.i === i || (x + half > a.l && x - half < a.r)) ||
      Math.abs(X(i) - x) > half + 1
    )
      continue;
    labels.push({ l: x - half, r: x + half, i, x, v });
  }
  return (
    <div className="trace-plot">
      <div
        className="trace-canvas"
        ref={plot}
        role="img"
        aria-label={
          t.input[locale] +
          ' → ' +
          t.steps[step]!.label[locale] +
          '. ' +
          t.rows.map((r) => traceValue(r[0]!) + ' → ' + traceValue(r[col]!)).join(', ')
        }
      >
        <svg viewBox={`0 0 ${w} 166`} aria-hidden="true" focusable="false">
          {[0, 0.25, 0.5, 0.75, 1].map((f) => (
            <line
              key={f}
              x1={gutter}
              y1={Y(min + f * span)}
              x2={w - 5}
              y2={Y(min + f * span)}
              className="trace-rule"
            />
          ))}
          {[max, min, ...(min < 0 && max > 0 && Y(0) > 38 && Y(0) < 110 ? [0] : [])].map((z) => (
            <text key={z} x={gutter - 7} y={Y(z) + 4} className="trace-tick" textAnchor="end">
              {short(z)}
            </text>
          ))}
          <line x1={gutter} y1={Y(0)} x2={w - 5} y2={Y(0)} className="trace-zero" />
          {values.map((v, i) => (
            <g
              key={i}
              data-picked={i === index}
              className="trace-point"
              onClick={() => onSelect(i)}
            >
              <line
                x1={X(i)}
                x2={X(i)}
                y1={Y(0)}
                y2={Y(v)}
                strokeWidth={Math.min(13, width * 0.55)}
              />
              <circle cx={X(i)} cy={Y(v)} r={i === index ? r + 1.5 : r * 0.83} />
              <rect fill="transparent" x={X(i) - width / 2} width={width} y="0" height="166">
                <title>{traceValue(t.rows[i]![0]!) + ' → ' + traceValue(v)}</title>
              </rect>
            </g>
          ))}
          {labels.map(({ x, v, i }) => (
            <text
              x={x}
              key={i}
              y="156"
              textAnchor="middle"
              pointerEvents="none"
              className="trace-tick"
              data-current={i === index}
            >
              {v}
            </text>
          ))}
        </svg>
      </div>
      <div className="trace-scale">
        <span>{zh ? '每列对应一个输入，间距相同。' : 'One column per input, evenly spaced.'}</span>
        <b>
          {t.input[locale]} = {traceValue(t.rows[index]![0]!)}
        </b>
      </div>
    </div>
  );
}
