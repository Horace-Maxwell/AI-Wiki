import { useRef, useState, type PointerEvent } from 'react';
import { add, dot, length, show, type Pair } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Plot, Slider, evenHeight, frame } from './kit';

const xr = [-6, 10] as const;
const yr = [-5, 7] as const;
const tall = evenHeight(xr, yr);
const clamp = (v: number, [low, high]: readonly [number, number]) =>
  Math.min(high, Math.max(low, Math.round(v)));

/** Two arrows on a grid. Drag a tip or use the sliders. */
export default function VectorPlane({
  locale,
  mode = 'add',
  names,
}: {
  locale: Locale;
  mode?: 'add' | 'dot';
  names?: [string, string];
}) {
  const zh = locale === 'zh';
  const [vectors, setVectors] = useState<[Pair, Pair]>(
    mode === 'dot'
      ? [
          [2, 3],
          [5, 1],
        ]
      : [
          [2, 3],
          [4, 1],
        ],
  );
  const [a, b] = vectors;
  const held = useRef<0 | 1 | null>(null);
  const move = (which: 0 | 1, value: Pair) =>
    setVectors(which === 0 ? [value, vectors[1]] : [vectors[0], value]);
  const drag = (e: PointerEvent<SVGGElement>) => {
    if (held.current === null) return;
    // The viewport may letterbox the plot. Map through its actual screen transform.
    const transform = e.currentTarget.ownerSVGElement?.getScreenCTM();
    if (!transform) return;
    const { x: px, y: py } = new DOMPoint(e.clientX, e.clientY).matrixTransform(
      transform.inverse(),
    );
    const u = (px - frame.left) / (frame.width - frame.left - frame.right);
    const v = (tall - frame.bottom - py) / (tall - frame.top - frame.bottom);
    move(held.current, [
      clamp(xr[0] + u * (xr[1] - xr[0]), [-5, 5]),
      clamp(yr[0] + v * (yr[1] - yr[0]), [-5, 5]),
    ]);
  };
  const label = names ?? (zh ? ['箭头 a', '箭头 b'] : ['Arrow a', 'Arrow b']);
  const sum = add(a, b);
  const score = dot(a, b);
  const text = (v: Pair) => `[${show(v[0])}, ${show(v[1])}]`;
  return (
    <div className="knob">
      <Plot
        even
        x={xr}
        y={yr}
        xTicks={[-4, -2, 0, 2, 4, 6, 8, 10]}
        yTicks={[-4, -2, 0, 2, 4, 6]}
        xLabel={zh ? '第一个数' : 'first number'}
        yLabel={zh ? '第二个数' : 'second number'}
        label={`${label[0]} ${text(a)}, ${label[1]} ${text(b)}`}
      >
        {(X, Y) => (
          <>
            {mode === 'add' && (
              <>
                <path
                  d={`M${X(a[0])} ${Y(a[1])}L${X(sum[0])} ${Y(sum[1])}L${X(b[0])} ${Y(b[1])}`}
                  className="knob-guide"
                />
                <path d={`M${X(0)} ${Y(0)}L${X(sum[0])} ${Y(sum[1])}`} className="knob-sum" />
              </>
            )}
            {([a, b] as const).map((v, i) => (
              <g
                key={i}
                className={i === 0 ? 'knob-arrow' : 'knob-arrow is-second'}
                onPointerDown={(e) => {
                  held.current = i as 0 | 1;
                  e.currentTarget.setPointerCapture(e.pointerId);
                }}
                onPointerMove={drag}
                onPointerUp={() => (held.current = null)}
                onPointerCancel={() => (held.current = null)}
              >
                <path d={`M${X(0)} ${Y(0)}L${X(v[0])} ${Y(v[1])}`} />
                <circle cx={X(v[0])} cy={Y(v[1])} r="10" />
                <circle cx={X(v[0])} cy={Y(v[1])} r="26" className="knob-grab" />
              </g>
            ))}
          </>
        )}
      </Plot>
      <div className="knob-pair">
        {([a, b] as const).map((v, i) => (
          <div key={i}>
            <p className={i === 0 ? 'is-first' : 'is-second'}>
              {label[i]} <b>{text(v)}</b>
            </p>
            {([0, 1] as const).map((k) => (
              <Slider
                key={k}
                name={k === 0 ? (zh ? '第一个数' : 'First') : zh ? '第二个数' : 'Second'}
                value={v[k]}
                min={-5}
                max={5}
                step={1}
                onChange={(n) => move(i as 0 | 1, k === 0 ? [n, v[1]] : [v[0], n])}
              />
            ))}
          </div>
        ))}
      </div>
      {mode === 'add' ? (
        <p className="knob-score">
          {zh ? '相加' : 'Sum'} = [{show(a[0])} + {show(b[0])}, {show(a[1])} + {show(b[1])}] ={' '}
          <b>{text(sum)}</b>
          <br />
          {zh ? '长度：' : 'Lengths: '}
          {label[0]} {show(length(a))}
          {zh ? '，' : ', '}
          {label[1]} {show(length(b))}
        </p>
      ) : (
        <p className="knob-score" aria-live="polite">
          {zh ? '得分' : 'Score'} = {show(a[0])} × {show(b[0])} + {show(a[1])} × {show(b[1])} ={' '}
          <b>{show(score)}</b>
          <br />
          {score > 0
            ? zh
              ? '大于 0：两个箭头大致朝同一边。'
              : 'Above 0: the arrows point to roughly the same side.'
            : score < 0
              ? zh
                ? '小于 0：两个箭头大致朝相反的方向。'
                : 'Below 0: the arrows point to roughly opposite sides.'
              : zh
                ? '等于 0：两个箭头成直角，或其中一个长度为 0。'
                : 'Exactly 0: the arrows meet at a right angle, or one has no length.'}
        </p>
      )}
    </div>
  );
}
