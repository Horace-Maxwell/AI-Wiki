import { useState } from 'react';
import { line } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import { days } from '../../lib/one-knob';
import type { Locale } from '../../lib/types';
import { Plot, Slider } from './kit';

/** Two knobs, w and b. With `squares`, each miss is drawn as a square. */
export default function LineFit({
  locale,
  squares = false,
}: {
  locale: Locale;
  squares?: boolean;
}) {
  const zh = locale === 'zh';
  const [w, setW] = useState(2);
  const [b, setB] = useState(10);
  const guess = (t: number) => line.guess(w, b, t);
  const loss = line.squares(w, b);
  const average = days.reduce((s, d) => s + Math.abs(guess(d.temp) - d.cups), 0) / days.length;
  return (
    <div className="knob">
      <Plot
        x={[0, 48]}
        y={[0, 120]}
        even={false}
        xTicks={[0, 10, 20, 30, 40]}
        yTicks={[0, 40, 80, 120]}
        xLabel={zh ? '气温（°C）' : 'Temperature (°C)'}
        yLabel={zh ? '卖出杯数' : 'Cups sold'}
        label={
          zh
            ? `w = ${show(w)}，b = ${show(b)}，平均差 ${show(average)} 杯。`
            : `w = ${show(w)}, b = ${show(b)}, average miss ${show(average)} cups.`
        }
      >
        {(X, Y) => (
          <>
            {days.map((d) => {
              const top = Math.min(Y(guess(d.temp)), Y(d.cups));
              const side = Math.abs(Y(guess(d.temp)) - Y(d.cups));
              return squares ? (
                <rect
                  key={d.temp}
                  x={X(d.temp)}
                  y={top}
                  width={side}
                  height={side}
                  className="knob-square"
                />
              ) : (
                <path
                  key={d.temp}
                  d={`M${X(d.temp)} ${Y(d.cups)}V${Y(guess(d.temp))}`}
                  className="knob-miss"
                />
              );
            })}
            <path d={`M${X(0)} ${Y(b)}L${X(35)} ${Y(guess(35))}`} className="knob-line" />
            {days.map((d) => (
              <circle key={d.temp} cx={X(d.temp)} cy={Y(d.cups)} r="6" />
            ))}
          </>
        )}
      </Plot>
      <Slider
        name={zh ? '权重 w（每热 1 度加几杯）' : 'Weight w (cups added per degree)'}
        value={w}
        min={0}
        max={4}
        step={0.02}
        digits={2}
        onChange={setW}
      />
      <Slider
        name={zh ? '偏置 b（0 度时几杯）' : 'Bias b (cups at 0 °C)'}
        value={b}
        min={-20}
        max={40}
        step={0.2}
        onChange={setB}
      />
      <p className="knob-score">
        {squares
          ? zh
            ? '平方的平均（损失）'
            : 'Average square (loss)'
          : zh
            ? '平均差'
            : 'Average miss'}{' '}
        <b>{show(squares ? loss : average, 2)}</b>
        {!squares && (zh ? ' 杯' : ' cups')}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          onClick={() => {
            setW(2.98);
            setB(0.8);
          }}
        >
          {zh ? '看看最好的位置' : 'Show the best setting'}
        </button>
        <button
          type="button"
          onClick={() => {
            setW(2);
            setB(10);
          }}
        >
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
