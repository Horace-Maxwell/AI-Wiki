import { useState } from 'react';
import { curves, show, type CurveId } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, Slider, curvePath } from './kit';

const ticks: Record<CurveId, [number[], number[]]> = {
  triple: [
    [0, 1, 2, 3, 4, 5],
    [0, 5, 10, 15],
  ],
  line: [
    [0, 1, 2, 3, 4, 5],
    [0, 5, 10, 15],
  ],
  square: [
    [0, 1, 2, 3, 4],
    [0, 4, 8, 12, 16],
  ],
  exp: [
    [-2, -1, 0, 1, 2, 3],
    [0, 5, 10, 15, 20],
  ],
  log: [
    [1, 2, 4, 6, 8, 10],
    [-3, -2, -1, 0, 1, 2, 3],
  ],
};

/** Put a number in, see the number that comes out, and see the same pair as a dot. */
export default function FunctionPlot({
  locale,
  show: ids = ['triple', 'line', 'square'],
}: {
  locale: Locale;
  show?: CurveId[];
}) {
  const zh = locale === 'zh';
  const [id, setId] = useState<CurveId>(ids[0]!);
  const [x, setX] = useState(1);
  const c = curves[id];
  const out = c.f(x);
  const fine = id === 'exp' || id === 'log';
  return (
    <div className="knob">
      <Choice
        name={zh ? '选一台机器' : 'Choose a machine'}
        options={ids.map((i) => [i, curves[i].text] as const)}
        value={id}
        onChange={(next) => {
          setId(next);
          setX(1);
        }}
      />
      <p className="knob-flow">
        <span>
          {zh ? '放进去' : 'In'} <b>{show(x)}</b>
        </span>
        <span aria-hidden="true">→</span>
        <span className="knob-box">{c.text}</span>
        <span aria-hidden="true">→</span>
        <span>
          {zh ? '出来' : 'Out'} <b>{show(out, 3)}</b>
        </span>
      </p>
      <Slider
        name={zh ? '放进去的数 x' : 'Number in, x'}
        value={x}
        min={id === 'log' ? 0.1 : c.x[0]}
        max={c.x[1]}
        step={fine ? 0.1 : 0.5}
        onChange={setX}
      />
      <Plot
        x={c.x}
        y={c.y}
        xTicks={ticks[id][0]}
        yTicks={ticks[id][1]}
        xLabel={zh ? '放进去的数' : 'number in'}
        yLabel={zh ? '出来的数' : 'number out'}
        label={
          zh
            ? `${c.text} 的图。放进 ${show(x)}，出来 ${show(out, 3)}。`
            : `Graph of ${c.text}. In ${show(x)}, out ${show(out, 3)}.`
        }
      >
        {(X, Y) => (
          <>
            <path d={curvePath(c.f, c.x, c.y, X, Y)} className="knob-line" />
            <path
              d={`M${X(x)} ${Y(Math.max(0, c.y[0]))}V${Y(out)}H${X(c.x[0])}`}
              className="knob-guide"
            />
            <circle cx={X(x)} cy={Y(out)} r="8" />
          </>
        )}
      </Plot>
    </div>
  );
}
