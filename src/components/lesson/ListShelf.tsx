import { useState } from 'react';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import '../../styles/lessons.css';

const START = [32, 43, 62, 74, 91];
const MOST = 9;

/** A list as a row of places: press a place to read it, add to the end, see the sum change. */
export default function ListShelf({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [sold, setSold] = useState(START);
  const [at, setAt] = useState(2);
  const [extra, setExtra] = useState(84);
  const n = sold.length;
  const real = at < 0 ? at + n : at;
  const value = sold[real];
  const total = sold.reduce((a, b) => a + b, 0);
  const tall = Math.max(...sold, 100);
  return (
    <div className="knob">
      <div
        className="knob-shelf"
        role="group"
        aria-label={zh ? '列表 sold 的每个位置' : 'Every position in the list sold'}
      >
        {sold.map((v, i) => (
          <button
            key={i}
            type="button"
            aria-pressed={i === real}
            onClick={() => setAt(i)}
            aria-label={`sold[${i}]`}
          >
            <i style={{ height: `${Math.round((v / tall) * 90)}px` }} />
            <b>{v}</b>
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
          <b>?</b>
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
      <p className="knob-score">
        <code>len(sold)</code> = {n}
        <br />
        <code>sum(sold)</code> = {sold.join(' + ')} = {total}
        <br />
        <code>sum(sold) / len(sold)</code> = {total} ÷ {n}{' '}
        {Number.isInteger((total * 100) / n) ? '=' : '≈'} <b>{show(total / n, 2)}</b>
      </p>
    </div>
  );
}
