import { useState } from 'react';
import { bendy, bendyFit } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Plot, Slider, curvePath } from './kit';

const fits = [1, 2, 3, 4, 5, 6].map(bendyFit);

/** More bend fits the known days better and the new days worse. */
export default function BendyFit({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [bend, setBend] = useState(1);
  const [reveal, setReveal] = useState(false);
  const fit = fits[bend - 1]!;
  return (
    <div className="knob">
      <Plot
        x={[6, 34]}
        y={[0, 120]}
        xTicks={[10, 15, 20, 25, 30]}
        yTicks={[0, 40, 80, 120]}
        xLabel={zh ? '气温（°C）' : 'Temperature (°C)'}
        yLabel={zh ? '卖出杯数' : 'Cups sold'}
        label={
          zh
            ? `弯曲程度 ${bend}。见过的日子平均差 ${show(fit.train)} 杯。`
            : `Bend ${bend}. Average miss on known days ${show(fit.train)} cups.`
        }
      >
        {(X, Y) => (
          <>
            <path d={curvePath(fit.f, [8, 32], [0, 120], X, Y)} className="knob-line" />
            {bendy.train.map(([t, c]) => (
              <circle key={t} cx={X(t)} cy={Y(c)} r="6" />
            ))}
            {reveal &&
              bendy.test.map(([t, c]) => (
                <g key={t}>
                  <path d={`M${X(t)} ${Y(c)}V${Y(fit.f(t))}`} className="knob-miss" />
                  <circle cx={X(t)} cy={Y(c)} r="6" className="knob-new" />
                </g>
              ))}
          </>
        )}
      </Plot>
      <Slider
        name={zh ? '允许线弯几次' : 'How much the line may bend'}
        value={bend}
        min={1}
        max={6}
        step={1}
        onChange={setBend}
      />
      <p className="knob-score">
        {zh ? '见过的日子，平均差' : 'Known days, average miss'} <b>{show(fit.train)}</b>{' '}
        {zh ? '杯' : 'cups'}
        <br />
        {zh ? '没见过的日子，平均差' : 'New days, average miss'}{' '}
        <b className="is-up">{reveal ? show(fit.test) : '?'}</b> {reveal && (zh ? '杯' : 'cups')}
      </p>
      <div className="pycell-bar">
        <button type="button" className="is-main" onClick={() => setReveal(!reveal)}>
          {reveal
            ? zh
              ? '藏起新日子'
              : 'Hide the new days'
            : zh
              ? '用新日子检验'
              : 'Test it on new days'}
        </button>
      </div>
    </div>
  );
}
