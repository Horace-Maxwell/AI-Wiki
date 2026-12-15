import { useMemo, useState } from 'react';
import { followers, pickFrom } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { percent } from './kit';

const START = 'the cat sat on the mat the cat ran';

/** The smallest language model: count what follows each word, then draw. */
export default function NextWordCount({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [text, setText] = useState(START);
  const [written, setWritten] = useState(['the']);
  const table = useMemo(() => followers(text), [text]);
  const last = written.at(-1)!;
  const row = table.get(last);
  const total = row ? [...row.values()].reduce((a, b) => a + b, 0) : 0;
  return (
    <div className="knob">
      <label>
        <span>
          {zh ? '它读过的全部文字（可以改）' : 'All the text it has read (you can edit it)'}
        </span>
        <textarea
          rows={2}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            setWritten([followers(e.target.value).keys().next().value ?? 'the']);
          }}
        />
      </label>
      <p className="knob-written">
        {written.slice(0, -1).join(' ')} <b>{last}</b> …
      </p>
      <table>
        <thead>
          <tr>
            <th>{zh ? `“${last}”后面的词` : `After “${last}”`}</th>
            <th>{zh ? '次数' : 'Count'}</th>
            <th>{zh ? '占比' : 'Share'}</th>
          </tr>
        </thead>
        <tbody>
          {[...(row ?? [])].map(([word, count]) => (
            <tr key={word}>
              <td>{word}</td>
              <td>{count}</td>
              <td>
                <span className="knob-share">
                  <i style={{ width: percent(count / total), background: 'var(--blue)' }} />
                </span>
                {count} ÷ {total} = {show(count / total, 3)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={!row || written.length > 40}
          onClick={() => setWritten([...written, pickFrom(row!)])}
        >
          {zh ? '抽下一个词' : 'Draw the next word'}
        </button>
        <button type="button" onClick={() => setWritten([written[0]!])}>
          {zh ? '重写一句' : 'Start a new sentence'}
        </button>
      </div>
      <p className="knob-note" aria-live="polite">
        {!row &&
          (zh
            ? `它没见过“${last}”后面接什么，只好停下。`
            : `It has never seen anything after “${last}”, so it has to stop.`)}
      </p>
    </div>
  );
}
