import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { testKnobs, sales, temperatures } from '../../lib/lesson-drinks';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { MeterCup, PyLine } from './DrinkDays';
import Playback from './Playback';
import '../../styles/lessons.css';

const results = testKnobs();
const top = Math.max(...results.map((r) => r.miss));
const largest = Math.max(...results.flatMap((r) => r.rows.map((x) => x.miss)));

/** One function called again and again, while two boxes remember the best result. */
function KnobSearch({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [tried, setTried] = useState(0);
  const [day, setDay] = useState(0);
  useBoardState('search', { tried, day }, (s) => {
    if (integer(s.tried, results.length) && integer(s.day, sales.length - 1)) {
      setTried(s.tried);
      setDay(s.day);
    }
  });
  const seen = results.slice(0, tried);
  const best = seen.reduce((a, b) => (b.miss < a.miss ? b : a), results[0]!);
  const now = seen.at(-1);
  const latest = now?.rows[day];
  return (
    <div className="knob day-call">
      <div className="call-path">
        <PyLine line={`average_miss(${now?.knob ?? '?'})`} />
        <span>→</span>
        <div>
          {now ? (
            <Formula
              tex={String.raw`\dfrac{${now.rows.map((r) => r.miss).join('+')}}{${sales.length}}`}
            />
          ) : zh ? (
            '五天的差相加，再除以 5'
          ) : (
            'Add five misses and divide by 5'
          )}
        </div>
        <span>→</span>
        <PyLine line={`return ${now?.miss ?? '?'}`} />
      </div>
      <div
        className="drink-shelf"
        role="group"
        aria-label={zh ? '查看单日的计算' : 'Inspect a day'}
      >
        {temperatures.map((t, i) => (
          <button
            type="button"
            key={i}
            data-glass={i}
            aria-pressed={i === day}
            onClick={() => setDay(i)}
            aria-label={
              (zh
                ? `第 ${i + 1} 天，温度 ${t}，卖出 ${sales[i]} 杯`
                : `Day ${i + 1}, temperature ${t}, sold ${sales[i]}`) +
              (now ? ' · ' + now.rows[i]!.miss : '')
            }
          >
            <MeterCup
              value={now?.rows[i]!.miss}
              title={zh ? `第 ${i + 1} 天` : `Day ${i + 1}`}
              limit={largest}
            />
          </button>
        ))}
      </div>
      <p className="knob-score call-single" aria-live="polite">
        {zh ? `第 ${day + 1} 天` : `Day ${day + 1}`} ·{' '}
        {latest && now ? (
          <>
            <PyLine line={`guess(${now.knob}, ${temperatures[day]})`} /> ={' '}
            {now.knob * temperatures[day]!}
            {' · '}
            <Formula
              tex={String.raw`\lvert ${now.knob * temperatures[day]!}-${sales[day]}\rvert=${latest.miss}`}
            />
          </>
        ) : zh ? (
          `气温 ${temperatures[day]} 度，卖出 ${sales[day]} 杯。试一个旋钮，算出每天差几杯。`
        ) : (
          `${temperatures[day]}°, ${sales[day]} cups sold. Try a knob to calculate each day’s miss.`
        )}
      </p>
      <table className="call-results">
        <thead>
          <tr>
            <th>knob</th>
            <th>{zh ? '平均差' : 'Mean miss'}</th>
            <th>{zh ? '差越小越好' : 'Smaller wins'}</th>
          </tr>
        </thead>
        <tbody>
          {results.map((r, i) => (
            <tr key={i} data-selected={r === now} data-best={r === best && tried > 0}>
              <td>{r.knob}</td>
              <td>{i < tried ? r.miss : '?'}</td>
              <td>
                {i < tried && (
                  <span className="knob-share">
                    <i style={{ width: (100 * r.miss) / top + '%' }} />
                  </span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="knob-score" aria-live="polite">
        {!now
          ? zh
            ? `先用旋钮 1 的结果做比较标准。best_knob = 1，best_miss = ${best.miss}。`
            : `Start with the result for knob 1. Set best_knob = 1 and best_miss = ${best.miss}.`
          : now === best && tried > 1
            ? zh
              ? `${now.miss} 是目前最小的平均差。更新记录，best_knob = ${now.knob}，best_miss = ${now.miss}。`
              : `${now.miss} is the smallest average miss so far. Set best_knob = ${now.knob} and best_miss = ${now.miss}.`
            : zh
              ? `${now.miss} 没有比 ${best.miss} 小。记录仍然是 best_knob = ${best.knob}。`
              : `${now.miss} fails the test “less than ${best.miss}”. Keep best_knob = ${best.knob}.`}
      </p>
      <Playback
        reset
        locale={locale}
        at={tried}
        seek={setTried}
        last={results.length}
        counter={`${tried} / ${results.length}`}
        names={[
          zh ? '还没试' : 'Before the first call',
          ...results.map((r) => `average_miss(${r.knob})`),
        ]}
        nextLabel={zh ? '试下一个旋钮' : 'Try the next knob'}
      />
    </div>
  );
}

export default withReadyControls(KnobSearch);
