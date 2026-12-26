import { useState } from 'react';
import { GraphPaper, PlotHandle, graphFrame } from './GraphPaper';
import { closestDay, residualBox, sales } from '../../lib/drink-fit';
import { days } from '../../lib/one-knob';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { useMotionValue } from './useMotionValue';
import LemonMeter from './LemonMeter';
import './sales.css';

/** The learner picks an observation. Both glasses and the plot share the
 * same interpolated line. Text equations keep exact, settled numbers. */
export default function SalesChart({
  locale,
  w,
  b = 0,
  extended = false,
  squares = false,
  day,
  select,
}: {
  locale: Locale;
  w: number;
  b?: number;
  extended?: boolean;
  squares?: boolean;
  day: number;
  select: (n: number) => void;
}) {
  const zh = locale === 'zh';
  const [alone, isolate] = useState(false);
  const u = useMotionValue(w, extended ? 280 : 168),
    v = useMotionValue(b, extended ? 280 : 168);
  const { rows } = sales(u, v);
  const active = rows[day]!;
  const d = sales(w, b).rows[day]!;
  const unit = zh ? ' 杯' : ' cups';
  const formula = `${show(w)} × ${d.temp}${extended ? (b < 0 ? ' − ' : ' + ') + show(Math.abs(b)) : ''} = ${show(d.guess)}`;
  const label = zh
    ? `选择第 ${day + 1} 天，气温 ${d.temp} 度，售出 ${d.cups} 杯，预测 ${show(d.guess)} 杯，差 ${show(d.miss)} 杯。`
    : `Day ${day + 1} selected. At ${d.temp} °C, sold ${d.cups} cups. Predicted ${show(d.guess)}. Miss ${show(d.miss)}. `;
  return (
    <div className="math-split sales-chart">
      <div className="math-plane">
        <GraphPaper
          x={[0, 35]}
          y={extended ? [-20, 180] : [0, 140]}
          horizontal={zh ? '气温（°C）' : 'Temperature (°C)'}
          vertical={zh ? '卖出杯数' : 'Cups sold'}
          label={label}
          onInput={(temp) => select(closestDay(temp))}
          resolution={0.1}
          ticks={[
            [0, 5, 10, 15, 20, 25, 30, 35],
            extended ? [-20, 0, 40, 80, 120, 160, 180] : [0, 20, 40, 60, 80, 100, 120, 140],
          ]}
        >
          {({ X, Y }) => (
            <>
              <path
                d={`M${X(d.temp)} ${Y(extended ? -20 : 0)}V${Y(Math.max(d.cups, active.guess))}`}
                className="sale-guide"
              />
              {squares &&
                rows.map((r, i) =>
                  !alone || i === day ? (
                    <rect
                      className="sale-square"
                      data-focus={i === day}
                      key={r.temp}
                      {...residualBox(
                        X(r.temp),
                        Y(r.guess),
                        Y(r.cups),
                        graphFrame.left,
                        graphFrame.w,
                      )}
                    />
                  ) : null,
                )}
              <path d={`M${X(0)} ${Y(v)}L${X(35)} ${Y(u * 35 + v)}`} className="paper-curve" />
              {rows.map((r, i) => (
                <g key={r.temp} data-focus={i === day}>
                  <path d={`M${X(r.temp)} ${Y(r.cups)}V${Y(r.guess)}`} className="sale-miss" />
                  <circle cx={X(r.temp)} cy={Y(r.guess)} className="sale-point" r={3.25} />
                  {i === day ? (
                    <PlotHandle cx={X(r.temp)} cy={Y(r.cups)} selected />
                  ) : (
                    <circle cx={X(r.temp)} cy={Y(r.cups)} className="sale-dot" r={6.4} />
                  )}
                  <text
                    x={X(r.temp)}
                    y={Y(r.cups) - (i === day ? 22 : 15)}
                    textAnchor="middle"
                    className="sale-count"
                  >
                    {r.cups}
                  </text>
                </g>
              ))}
            </>
          )}
        </GraphPaper>
        <div className="sale-key">
          <span>{zh ? '实售' : 'Sold'}</span>
          <span>{zh ? '预测' : 'Guess'}</span>
          <span>{zh ? '差距' : 'Miss'}</span>
          {squares && (
            <button type="button" aria-pressed={alone} onClick={() => isolate(!alone)}>
              {alone
                ? zh
                  ? '看全部面积'
                  : 'Show all squares'
                : zh
                  ? '只看这一天的面积'
                  : 'Isolate this square'}
            </button>
          )}
        </div>
      </div>
      <div className="math-inspect">
        <div className="sales-picker" role="group" aria-label={zh ? '选择一天' : 'Pick a day'}>
          <span>{zh ? '天数' : 'Day'}</span>
          {days.map((r, i) => (
            <button
              type="button"
              key={r.temp}
              aria-label={zh ? `第 ${i + 1} 天，${r.temp} °C` : `Day ${i + 1}, ${r.temp} °C`}
              aria-pressed={day === i}
              onClick={() => select(i)}
            >
              {i + 1}
            </button>
          ))}
        </div>
        <div className="lemon-pair">
          <div>
            <LemonMeter value={active.cups} extended={extended} />
            <span>
              {zh ? '实售' : 'Sold'} <b>{d.cups}</b>
            </span>
          </div>
          <div>
            <LemonMeter value={active.guess} extended={extended} />
            <span>
              {zh ? '预测' : 'Guess'} <b>{show(d.guess)}</b>
            </span>
          </div>
        </div>
        <div className="lemon-diff">
          {squares ? (
            <span>
              {zh ? '面积' : 'Area'} {show(d.miss)}² = <b>{show(d.square, 4)}</b>
            </span>
          ) : (
            <span>
              {zh ? '相差' : 'Miss'} <b>{show(d.miss)}</b>
              {unit}
            </span>
          )}
        </div>
        <div className="sale-eq">
          {formula}
          {unit}
        </div>
        {d.guess < 0 && (
          <div className="sales-warning">
            {zh
              ? '负数是这条直线的输出。实际销量不可能小于零。'
              : 'The line predicts a negative sale. A stand cannot sell fewer than zero cups.'}
          </div>
        )}
      </div>
    </div>
  );
}
export function DayErrors({
  w,
  b = 0,
  locale,
  day,
  select,
  squares = false,
}: {
  w: number;
  b?: number;
  locale: Locale;
  day: number;
  select: (i: number) => void;
  squares?: boolean;
}) {
  const zh = locale === 'zh';
  const fit = sales(w, b);
  const value = squares ? fit.mse : fit.mae;
  const precision = squares ? 5 : 3;
  return (
    <details className="sale-table">
      <summary>{zh ? '把五天的账摊开看' : 'Check all five days'}</summary>
      <table>
        <thead>
          <tr>
            <th>°C</th>
            <th>{zh ? '实售' : 'Sold'}</th>
            <th>{zh ? '预测' : 'Guess'}</th>
            <th>{zh ? '差距' : 'Miss'}</th>
            {squares && <th>{zh ? '差距²' : 'Miss²'}</th>}
          </tr>
        </thead>
        <tbody>
          {fit.rows.map((r, i) => (
            <tr key={i} data-focus={i === day}>
              <td>
                <button type="button" onClick={() => select(i)} aria-pressed={i === day}>
                  {r.temp}
                </button>
              </td>
              <td>{r.cups}</td>
              <td>{show(r.guess)}</td>
              <td>{show(r.miss)}</td>
              {squares && <td>{show(r.square, 4)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
      <div>
        {zh ? '平均值' : 'Mean'} = {show(squares ? fit.squareSum : fit.absSum, 4)} ÷ 5 ={' '}
        <b>{show(value, precision)}</b>
      </div>
    </details>
  );
}
