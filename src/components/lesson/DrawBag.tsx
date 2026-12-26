import { useState } from 'react';
import { drawBag, show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { percent } from './kit';

const chances = [0.5, 0.3, 0.2];

/** Draw balls, put them back, and compare the shares with the chances. */
export default function DrawBag({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [counts, setCounts] = useState([0, 0, 0]);
  const [last, setLast] = useState('');
  const total = counts.reduce((a, b) => a + b, 0);
  const names = zh ? ['红', '蓝', '绿'] : ['Red', 'Blue', 'Green'];
  const draw = (times: number) => {
    const drawn = drawBag(chances, times);
    setCounts(counts.map((c, i) => c + drawn[i]!));
    setLast(times === 1 ? names[drawn.indexOf(1)]! : '');
  };
  return (
    <div className="knob">
      <div className="knob-balls" aria-hidden="true">
        {[0, 0, 0, 0, 0, 1, 1, 1, 2, 2].map((c, i) => (
          <i key={i} className={`ball-${c}`} />
        ))}
      </div>
      <div className="pycell-bar">
        {[1, 10, 1000].map((n) => (
          <button
            key={n}
            type="button"
            className={n === 1 ? 'is-main' : ''}
            onClick={() => draw(n)}
          >
            {zh ? `摸 ${n} 次` : n === 1 ? 'Draw once' : `Draw ${n} times`}
          </button>
        ))}
        <button
          type="button"
          onClick={() => {
            setCounts([0, 0, 0]);
            setLast('');
          }}
        >
          {zh ? '清空' : 'Clear'}
        </button>
      </div>
      <table className="draw-table">
        <thead>
          <tr>
            <th>{zh ? '颜色' : 'Colour'}</th>
            <th>{zh ? '应占' : 'Expected'}</th>
            <th>{zh ? '次数' : 'Drawn'}</th>
            <th>{zh ? '实际占比' : 'Actual share'}</th>
          </tr>
        </thead>
        <tbody>
          {names.map((name, i) => {
            const share = total ? counts[i]! / total : 0;
            return (
              <tr key={name}>
                <td>
                  <i className={`ball-${i}`} aria-hidden="true" /> {name}
                </td>
                <td>{chances[i]}</td>
                <td>{counts[i]}</td>
                <td>
                  <span className="knob-share">
                    <i className={`ball-${i}`} style={{ width: percent(share) }} />
                    <i style={{ left: percent(chances[i]!) }} />
                  </span>
                  {total ? show(share, 3) : '—'}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="knob-note" aria-live="polite">
        {last &&
          (zh ? `这次摸到${last}球，已放回。` : `You drew ${last.toLowerCase()} and put it back.`)}
        {!last && total > 0 && (zh ? `一共摸了 ${total} 次。` : `${total} draws so far.`)}
      </p>
    </div>
  );
}
