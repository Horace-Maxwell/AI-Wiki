import { useRef, type KeyboardEvent } from 'react';
import { sales } from '../../lib/lesson-drinks';
import type { Locale } from '../../lib/types';
import Formula from './Formula';

type Pairs = {
  locale: Locale;
  knob: number;
  guess: number[];
  row: number;
  col: number;
  select: (row: number, col: number) => void;
};

/** numpy.abs(predicted[:, None] - sold).mean() vs the matched vector. */
export default function ArrayPairs({ locale, knob, guess, row, col, select }: Pairs) {
  const zh = locale === 'zh';
  const grid = useRef<HTMLTableElement>(null);
  const n = sales.length;
  const delta = guess.map((prediction) => sales.map((observation) => prediction - observation));
  const total = delta.flat().reduce((s, d) => s + Math.abs(d), 0);
  const matched = delta.reduce((s, values, i) => s + Math.abs(values[i]!), 0);
  const scale = Math.max(1, ...delta.flat().map(Math.abs));
  const day = (index: number) => (zh ? `第 ${index + 1} 天` : `Day ${index + 1}`);

  function move(e: KeyboardEvent<HTMLButtonElement>, i: number, j: number) {
    let a = i,
      b = j;
    switch (e.key) {
      case 'ArrowUp':
        a--;
        break;
      case 'ArrowDown':
        a++;
        break;
      case 'ArrowRight':
        b++;
        break;
      case 'ArrowLeft':
        b--;
        break;
      case 'Home':
        b = 0;
        if (e.ctrlKey) a = 0;
        break;
      case 'End':
        b = n - 1;
        if (e.ctrlKey) a = n - 1;
        break;
      default:
        return;
    }
    e.preventDefault();
    if (a < 0 || b < 0 || a >= n || b >= n) return;
    select(a, b);
    grid.current?.querySelectorAll('button')[a * n + b]?.focus({ preventScroll: true });
  }
  return (
    <div className="array-pairs">
      <code>temps[:, None] * {knob} - sold</code>
      <div className="array-pair-lens">
        <div>
          <table ref={grid}>
            <caption>
              {zh
                ? '每行是一天的预测，每列是一天的销量。选一格或用方向键。'
                : 'One prediction per row, one day’s sales per column. Choose a cell or use the arrow keys.'}
            </caption>
            <thead>
              <tr>
                <th scope="col">{zh ? '销量 →' : 'Sold →'}</th>
                {sales.map((s, j) => (
                  <th key={j} scope="col" data-active={col === j}>
                    {s}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {delta.map((ds, i) => (
                <tr key={i}>
                  <th scope="row" data-active={row === i}>
                    {guess[i]}
                  </th>
                  {ds.map((d, j) => {
                    const selected = i === row && j === col;
                    return (
                      <td key={j}>
                        <button
                          type="button"
                          data-match={i === j}
                          tabIndex={selected ? 0 : -1}
                          aria-pressed={selected}
                          aria-label={
                            zh
                              ? `${day(i)}预测 ${guess[i]} 减${day(j)}销量 ${sales[j]}，差值 ${d}`
                              : `${day(i)} prediction ${guess[i]} minus ${day(j)} sales ${sales[j]} gives ${d}`
                          }
                          style={{
                            backgroundColor: `rgb(47 122 224 / ${0.09 + (0.48 * Math.abs(d)) / scale})`,
                          }}
                          onClick={() => select(i, j)}
                          onKeyDown={(e) => move(e, i, j)}
                        >
                          {String(d).replace('-', '−')}
                        </button>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
          <small className="array-key">
            {zh
              ? '青框是同一天。蓝色越深，差得越多。'
              : 'Teal outlines pair the same day. Stronger blue means further apart.'}
          </small>
        </div>
        <div className="array-result">
          <div aria-live="polite" aria-atomic="true">
            <b>
              {day(row)} · {zh ? '预测' : 'guess'}
              <br />
              {day(col)} · {zh ? '销量' : 'sold'}
            </b>
            <Formula tex={String.raw`${guess[row]}-${sales[col]}=${delta[row]![col]}`} />
            <small>
              {row === col
                ? zh
                  ? '这格在对角线上。日期对得上。'
                  : 'On the diagonal, the dates match.'
                : zh
                  ? '这格拿两天的数据相减。'
                  : 'This cell compares two different days.'}
            </small>
          </div>
          <button type="button" onClick={() => select(row, row === col ? (row + 1) % n : row)}>
            {row === col
              ? zh
                ? '改用另一天的销量'
                : 'Try another sale date'
              : zh
                ? '对齐日期'
                : 'Match the dates'}
          </button>
        </div>
      </div>
      <div className="array-means">
        <div>
          <small>{zh ? '全部 25 格平均差距' : 'Mean absolute gap · all 25'}</small>
          <Formula
            tex={String.raw`\dfrac{${total}}{${n * n}}=${Number((total / (n * n)).toFixed(2))}`}
          />
        </div>
        <div>
          <small>{zh ? '同一天的 5 格才是 MAE' : 'MAE · 5 matching days'}</small>
          <Formula tex={String.raw`\dfrac{${matched}}{${n}}=${matched / n}`} />
        </div>
      </div>
    </div>
  );
}
