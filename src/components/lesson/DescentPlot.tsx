import { useState } from 'react';
import { oneWeight } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, curvePath } from './kit';

const xr = [-2, 8] as const;
const yr = [0, 12000] as const;

/** The loss for every setting of one knob, and a ball that steps against the slope. */
export default function DescentPlot({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [path, setPath] = useState([0]);
  const [rate, setRate] = useState(0.001);
  const w = path.at(-1)!;
  const slope = oneWeight.slope(w);
  const loss = oneWeight.loss(w);
  const out = w < xr[0] || w > xr[1];
  const there = Math.abs(slope) < 0.5;
  return (
    <div className="knob">
      <Plot
        x={xr}
        y={yr}
        xTicks={[-2, 0, 2, 4, 6, 8]}
        yTicks={[0, 4000, 8000, 12000]}
        xLabel={zh ? '旋钮 w' : 'knob w'}
        yLabel={zh ? '损失（越低越好）' : 'loss (lower is better)'}
        label={
          zh
            ? `w = ${show(w, 4)}，损失 ${show(loss)}，斜率 ${show(slope)}。`
            : `w = ${show(w, 4)}, loss ${show(loss)}, slope ${show(slope)}.`
        }
      >
        {(X, Y) => (
          <>
            <path d={curvePath(oneWeight.loss, xr, yr, X, Y)} className="knob-line" />
            <path
              d={`M${path
                .filter((v) => v >= xr[0] && v <= xr[1])
                .map((v) => `${X(v)} ${Y(Math.min(yr[1], oneWeight.loss(v)))}`)
                .join('L')}`}
              className="knob-guide"
            />
            {path
              .filter((v) => v >= xr[0] && v <= xr[1])
              .map((v, i, all) => (
                <circle
                  key={i}
                  cx={X(v)}
                  cy={Y(Math.min(yr[1], oneWeight.loss(v)))}
                  r={i === all.length - 1 ? 8 : 4}
                />
              ))}
          </>
        )}
      </Plot>
      <Choice
        name={zh ? '学习率' : 'Learning rate'}
        options={[0.0002, 0.001, 0.003].map(
          (r) => [r, `${zh ? '学习率' : 'Learning rate'} ${r}`] as const,
        )}
        value={rate}
        onChange={(r) => {
          setRate(r);
          setPath([0]);
        }}
      />
      <p className="knob-score">
        w = <b>{show(w, 4)}</b>
        {zh ? '，斜率 ' : ', slope '}
        <b>{show(slope, 1)}</b>
        {zh ? '，损失 ' : ', loss '}
        <b>{show(loss, 1)}</b>
        <br />
        {zh ? '下一步' : 'Next step'}: {show(w, 4)} − {rate} × ({show(slope, 1)}) ={' '}
        <b>{show(w - rate * slope, 4)}</b>
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={out || there}
          onClick={() => setPath([...path, w - rate * slope])}
        >
          {zh ? '走一步' : 'Take a step'}
        </button>
        <button type="button" onClick={() => setPath([0])}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <p className="knob-note" aria-live="polite">
        {out &&
          (zh
            ? '步子太大，越走越远，跑到图外面去了。'
            : 'The steps are too big. It has jumped off the chart.')}
        {there &&
          (zh
            ? `走了 ${path.length - 1} 步，斜率快到 0，到谷底了。`
            : `${path.length - 1} steps. The slope is almost 0, so this is the bottom.`)}
      </p>
    </div>
  );
}
