import { useState } from 'react';
import { runningTotals } from '../../lib/lesson-code';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import '../../styles/lessons.css';

const TEMPS = [10, 15, 20, 25, 30];
const SOLD = [32, 43, 62, 74, 91];

/** A running total, built one turn at a time, with total = 0 above or inside the loop. */
export default function TotalStack({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [knob, setKnob] = useState(3);
  const [inside, setInside] = useState(false);
  const [turn, setTurn] = useState(0);
  const rows = runningTotals(TEMPS, SOLD, knob, inside);
  const kept = inside ? rows.slice(Math.max(0, turn - 1), turn) : rows.slice(0, turn);
  const total = rows[turn - 1]?.total ?? 0;
  const now = rows[turn - 1];
  const full = Math.max(...runningTotals(TEMPS, SOLD, knob, false).map((r) => r.total), 1);
  const lines = inside
    ? ['for i in range(5):', '    total = 0', '    total = total + miss']
    : ['total = 0', 'for i in range(5):', '    total = total + miss'];
  return (
    <div className="knob">
      <Choice
        name={zh ? 'total = 0 写在哪里' : 'Where total = 0 goes'}
        options={[
          [0, zh ? 'total = 0 在循环上面' : 'total = 0 above the loop'],
          [1, zh ? 'total = 0 在循环里面' : 'total = 0 inside the loop'],
        ]}
        value={inside ? 1 : 0}
        onChange={(v) => {
          setInside(v === 1);
          setTurn(0);
        }}
      />
      <pre className="knob-raw">{lines.join('\n')}</pre>
      <div className="knob-days">
        {rows.map((r, i) => (
          <span key={i} className={i === turn - 1 ? 'is-on' : i < turn ? 'is-done' : ''}>
            <small>i = {i}</small>
            <span>
              |{knob} × {TEMPS[i]} − {SOLD[i]}|
            </span>
            <b>{i < turn ? r.miss : '?'}</b>
          </span>
        ))}
      </div>
      <div
        className="knob-stack"
        role="img"
        aria-label={zh ? `total 现在是 ${total}` : `total is now ${total}`}
      >
        {kept.map((r, i) => (
          <i
            key={r.i}
            className={i === kept.length - 1 ? 'is-new' : ''}
            style={{ width: `${((r.miss / full) * 100).toFixed(2)}%` }}
          >
            {r.miss / full > 0.04 ? r.miss : ''}
          </i>
        ))}
      </div>
      <p className="knob-score" aria-live="polite">
        {now
          ? inside
            ? zh
              ? `先清零，再加上 ${now.miss}：total = 0 + ${now.miss} = `
              : `First back to zero, then add ${now.miss}: total = 0 + ${now.miss} = `
            : `total = ${now.total - now.miss} + ${now.miss} = `
          : 'total = '}
        <b>{total}</b>
        {turn === 5 &&
          (inside
            ? zh
              ? '。前四天的差都没了，只剩最后一天的。'
              : '. The first four misses are gone; only the last day is left.'
            : zh
              ? `。平均差 ${total} ÷ 5 = ${total / 5}`
              : `. Average miss: ${total} ÷ 5 = ${total / 5}`)}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={turn === 5}
          onClick={() => setTurn(turn + 1)}
        >
          {zh ? '再转一圈' : 'One more turn'}
        </button>
        <button type="button" disabled={turn === 0} onClick={() => setTurn(0)}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <Slider
        name={zh ? '旋钮 knob' : 'knob'}
        value={knob}
        min={1}
        max={5}
        step={1}
        onChange={setKnob}
      />
    </div>
  );
}
