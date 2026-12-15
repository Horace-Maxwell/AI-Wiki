import { useEffect, useState } from 'react';
import { averageMiss, days, guess, turn } from '../lib/one-knob';
import type { Locale } from '../lib/types';
import { Plot } from './lesson/kit';

const copy = {
  en: {
    knob: 'Knob',
    miss: 'Average miss',
    cups: 'cups',
    auto: 'Let the computer turn it',
    pause: 'Pause',
    again: 'Start over',
    best: 'Neither direction makes the miss smaller, so the computer stops here.',
    x: 'Temperature (°C)',
    y: 'Cups sold',
    plot: (k: string, m: string) =>
      `Five days of sales and the line of guesses for knob ${k}. Average miss ${m} cups.`,
  },
  zh: {
    knob: '旋钮',
    miss: '平均差',
    cups: '杯',
    auto: '让电脑自己拧',
    pause: '暂停',
    again: '重新开始',
    best: '往哪边拧都不会更准，所以电脑停在这里。',
    x: '气温（°C）',
    y: '卖出杯数',
    plot: (k: string, m: string) => `五天的销量，以及旋钮为 ${k} 时的猜测线。平均差 ${m} 杯。`,
  },
};
export default function OneKnob({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [knob, setKnob] = useState(1);
  const [auto, setAuto] = useState(false);
  const done = turn(knob) === knob;
  useEffect(() => {
    if (!auto) return;
    if (done) return setAuto(false);
    const timer = setTimeout(() => setKnob(turn(knob)), 220);
    return () => clearTimeout(timer);
  }, [auto, knob, done]);
  const miss = averageMiss(knob).toFixed(1);
  return (
    <div className="knob">
      <Plot
        x={[0, 35]}
        y={[0, 140]}
        xTicks={[0, 10, 20, 30]}
        yTicks={[0, 50, 100]}
        xLabel={t.x}
        yLabel={t.y}
        label={t.plot(knob.toFixed(1), miss)}
      >
        {(x, y) => (
          <>
            {days.map((d) => (
              <path
                key={d.temp}
                d={`M${x(d.temp)} ${y(d.cups)}V${y(guess(knob, d.temp))}`}
                className="knob-miss"
              />
            ))}
            <path d={`M${x(0)} ${y(0)}L${x(35)} ${y(guess(knob, 35))}`} className="knob-line" />
            {days.map((d) => (
              <circle key={d.temp} cx={x(d.temp)} cy={y(d.cups)} r="6" />
            ))}
          </>
        )}
      </Plot>
      <label>
        <span>
          {t.knob} <b>{knob.toFixed(1)}</b>
        </span>
        <input
          type="range"
          min="0"
          max="4"
          step="0.1"
          value={knob}
          onChange={(e) => {
            setAuto(false);
            setKnob(Number(e.target.value));
          }}
        />
      </label>
      <p className="knob-score">
        {t.miss} <b>{miss}</b> {t.cups}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={done && !auto}
          onClick={() => setAuto(!auto)}
        >
          {auto ? t.pause : t.auto}
        </button>
        <button
          type="button"
          onClick={() => {
            setAuto(false);
            setKnob(1);
          }}
        >
          {t.again}
        </button>
      </div>
      <p className="knob-note" aria-live="polite">
        {done && t.best}
      </p>
    </div>
  );
}
