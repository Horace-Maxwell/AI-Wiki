import { useState } from 'react';
import { runningTotals } from '../../lib/lesson-code';
import type { Locale } from '../../lib/types';
import '../../styles/lessons.css';

const TEMPS = [10, 15, 20, 25, 30];
const SOLD = [32, 43, 62, 74, 91];
const KNOBS = [1, 2, 3, 4, 5];
const averageMiss = (knob: number) => runningTotals(TEMPS, SOLD, knob, false).at(-1)!.total / 5;

/** One function called again and again, while two boxes remember the best result. */
export default function KnobSearch({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [tried, setTried] = useState(0);
  const results = KNOBS.map((knob) => ({ knob, miss: averageMiss(knob) }));
  const seen = results.slice(0, tried);
  const best = seen.reduce((a, b) => (b.miss < a.miss ? b : a), results[0]!);
  const now = seen.at(-1);
  const top = Math.max(...results.map((r) => r.miss));
  return (
    <div className="knob">
      <ol className="knob-belt">
        <li>
          <small>{zh ? '放进去' : 'In'}</small>
          <b>knob = {now?.knob ?? '?'}</b>
        </li>
        <li>
          <small>average_miss</small>
          <span>{zh ? '里面算完五天，再求平均' : 'works through five days, then averages'}</span>
        </li>
        <li className="is-screen">
          <small>return</small>
          <b>{now?.miss ?? '?'}</b>
        </li>
      </ol>
      <table>
        <thead>
          <tr>
            <th>knob</th>
            <th>average_miss(knob)</th>
            <th aria-hidden="true" />
          </tr>
        </thead>
        <tbody>
          {results.map((r, i) => (
            <tr key={r.knob} className={r === best ? 'is-on' : ''}>
              <td>{r.knob}</td>
              <td>{i < tried ? r.miss : '?'}</td>
              <td style={{ width: '55%' }}>
                {i < tried && (
                  <span className="knob-share" style={{ margin: 0 }}>
                    <i
                      style={{
                        width: `${((r.miss / top) * 100).toFixed(1)}%`,
                        background: r === best ? 'var(--blue)' : 'var(--line-strong)',
                      }}
                    />
                  </span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="knob-score" aria-live="polite">
        {now
          ? now === best && tried > 1
            ? zh
              ? `${now.miss} 是目前最小的，所以记录改成 best_knob = ${now.knob}，best_miss = ${now.miss}。`
              : `${now.miss} is the smallest so far, so the record becomes best_knob = ${now.knob}, best_miss = ${now.miss}.`
            : zh
              ? `${now.miss} 不比 ${best.miss} 小，记录不变：best_knob = ${best.knob}。`
              : `${now.miss} is not smaller than ${best.miss}, so the record stays: best_knob = ${best.knob}.`
          : zh
            ? `记录先从旋钮 1 开始：best_knob = 1，best_miss = ${best.miss}。`
            : `The record starts with knob 1: best_knob = 1, best_miss = ${best.miss}.`}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={tried === KNOBS.length}
          onClick={() => setTried(tried + 1)}
        >
          {zh ? '试下一个旋钮' : 'Try the next knob'}
        </button>
        <button type="button" disabled={!tried} onClick={() => setTried(0)}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
