import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber as num } from './Formula';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import '../../styles/lessons.css';

import { sales } from '../../lib/lesson-drinks';
import { MeterCup } from './DrinkDays';
const START = [...sales];
const MOST = 9;

/** A list as a row of places: press a place to read it, add to the end, see the sum change. */
function ListShelf({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [sold, setSold] = useState<number[]>(START);
  const [at, setAt] = useState(2);
  const [extra, setExtra] = useState(84);
  useBoardState('list', { sold, at, extra }, (s) => {
    const items: unknown = s.sold;
    if (
      Array.isArray(items) &&
      items.length >= START.length &&
      items.length <= MOST &&
      items.every((v, i) => (i < START.length ? v === START[i] : integer(v, 100))) &&
      integer(s.at, items.length, -1) &&
      integer(s.extra, 100)
    ) {
      setSold(items);
      setAt(s.at);
      setExtra(s.extra);
    }
  });
  const n = sold.length;
  const real = at < 0 ? at + n : at;
  const value = sold[real];
  const total = sold.reduce((a, b) => a + b, 0);
  const tall = Math.max(...sold, 100);
  return (
    <div className="knob day-list">
      <div
        className="drink-shelf"
        data-long={sold.length > 6}
        style={{ gridTemplateColumns: `repeat(${n + 1}, minmax(0, 1fr))` }}
        role="group"
        aria-label={zh ? '列表 sold 的每个位置' : 'Every position in the list sold'}
      >
        {sold.map((v, i) => (
          <button
            key={i}
            type="button"
            data-glass={i}
            aria-pressed={i === real}
            onClick={() => setAt(i)}
            aria-label={`sold[${i}]`}
          >
            <MeterCup
              value={v}
              title={zh ? '第 ' + (i + 1) + ' 天' : 'Day ' + (i + 1)}
              limit={tall}
            />
            <small>{i}</small>
          </button>
        ))}
        <button
          type="button"
          className="is-missing"
          aria-pressed={at === n}
          onClick={() => setAt(n)}
          aria-label={`sold[${n}]`}
        >
          <span aria-hidden className="empty-cup">
            ?
          </span>
          <small>{n}</small>
        </button>
      </div>
      <p className="is-muted">
        {zh
          ? '下面的小数字是位置，从 0 开始。点一个位置。'
          : 'The small numbers are positions, starting at 0. Press a place.'}
      </p>
      <p className="knob-score" aria-live="polite">
        <code>sold[{at}]</code> →{' '}
        {value === undefined ? (
          <b className="is-up">
            {zh ? `出错：没有位置 ${at}` : `Error: there is no position ${at}`}
          </b>
        ) : (
          <b>{value}</b>
        )}
        {at < 0 &&
          (zh
            ? `（-1 表示最后一个，现在是位置 ${real}）`
            : ` (-1 means the last one, now position ${real})`)}
      </p>
      <div className="pycell-bar">
        <button type="button" onClick={() => setAt(-1)}>
          sold[-1]
        </button>
        <button
          type="button"
          className="is-main"
          disabled={n >= MOST}
          onClick={() => setSold([...sold, extra])}
        >
          sold.append({extra})
        </button>
        <button
          type="button"
          onClick={() => {
            setSold(START);
            setAt(2);
            setExtra(84);
          }}
        >
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <Slider
        name={zh ? '要加进去的数' : 'Number to add'}
        value={extra}
        min={0}
        max={100}
        step={1}
        onChange={setExtra}
      />
      {sold.length === MOST && (
        <p>
          {zh
            ? '演示架最多放九个数，Python 列表还能继续加。'
            : 'The display holds nine entries. A Python list can keep growing.'}
        </p>
      )}
      <p className="knob-score list-summary">
        <code>len(sold)</code> = {n}
        <br />
        <code>sum(sold)</code> = {sold.join(' + ')} = {total}
        <br />
        <span className="shelf-mean">
          <code>sum(sold) / len(sold)</code>
          <Formula
            tex={String.raw`\bar x=\dfrac{${total}}{${n}}${Number.isInteger((total * 100) / n) ? '=' : '\\approx '}${num(total / n, 2)}`}
          />
        </span>
      </p>
    </div>
  );
}

export default withReadyControls(ListShelf);
