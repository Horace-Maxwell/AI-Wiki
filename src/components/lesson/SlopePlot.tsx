import { useState } from 'react';
import { curves, show, stepSlope } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, Slider, curvePath } from './kit';

/** Slope as "up divided by across": first on a line, then on x² with a shrinking step. */
export default function SlopePlot({
  locale,
  mode = 'line',
}: {
  locale: Locale;
  mode?: 'line' | 'curve';
}) {
  const zh = locale === 'zh';
  const curve = mode === 'curve';
  const [steep, setSteep] = useState(3);
  const [x, setX] = useState(curve ? 3 : 1);
  const [step, setStep] = useState(1);
  const f = curve ? curves.square.f : (v: number) => steep * v;
  const slope = stepSlope(f, x, step);
  const xr = curve ? ([0, 5] as const) : ([0, 4] as const);
  const yr = curve ? ([0, 25] as const) : ([-12, 12] as const);
  const far = x + step;
  return (
    <div className="knob">
      <Plot
        x={xr}
        y={yr}
        xTicks={curve ? [0, 1, 2, 3, 4, 5] : [0, 1, 2, 3, 4]}
        yTicks={curve ? [0, 5, 10, 15, 20, 25] : [-12, -6, 0, 6, 12]}
        xLabel="x"
        yLabel={curve ? 'x²' : zh ? '高度' : 'height'}
        label={
          zh
            ? `横走 ${show(step)}，高度变了 ${show(f(far) - f(x), 4)}，斜率 ${show(slope, 2)}。`
            : `Across ${show(step)}, height changes by ${show(f(far) - f(x), 4)}, slope ${show(slope, 2)}.`
        }
      >
        {(X, Y) => (
          <>
            <path d={curvePath(f, xr, yr, X, Y)} className="knob-line" />
            {curve && (
              <path
                d={curvePath((v) => f(x) + slope * (v - x), xr, yr, X, Y)}
                className="knob-guide"
              />
            )}
            <path d={`M${X(x)} ${Y(f(x))}H${X(far)}`} className="knob-across" />
            <path d={`M${X(far)} ${Y(f(x))}V${Y(f(far))}`} className="knob-miss" />
            <circle cx={X(x)} cy={Y(f(x))} r="7" />
            <circle cx={X(far)} cy={Y(f(far))} r={step < 0.1 ? 3 : 5} />
          </>
        )}
      </Plot>
      {curve ? (
        <>
          <Slider
            name={zh ? '站在 x =' : 'Stand at x ='}
            value={x}
            min={0}
            max={4}
            step={0.5}
            onChange={setX}
          />
          <Choice
            name={zh ? '横走多远' : 'How far across'}
            options={[1, 0.5, 0.1, 0.01].map((s) => [s, `${zh ? '横走' : 'Across'} ${s}`] as const)}
            value={step}
            onChange={setStep}
          />
        </>
      ) : (
        <Slider
          name={zh ? '把线变陡或变平' : 'Make the line steeper or flatter'}
          value={steep}
          min={-3}
          max={3}
          step={0.5}
          onChange={setSteep}
        />
      )}
      <p className="knob-score">
        <span className="is-across">
          {zh ? '横走' : 'across'} {show(step)}
        </span>
        {zh ? '，' : ', '}
        <span className="is-up">
          {zh ? '高度变化' : 'height changes by'} {show(f(far) - f(x), 4)}
        </span>
        {zh ? '。' : '. '}
        {zh ? '斜率' : 'Slope'} = {show(f(far) - f(x), 4)} ÷ {show(step)} = <b>{show(slope, 2)}</b>
      </p>
    </div>
  );
}
