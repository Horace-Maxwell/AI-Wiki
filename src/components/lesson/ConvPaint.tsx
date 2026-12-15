import { useState } from 'react';
import { convolve, maxPool } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';

const windows = {
  upright: [
    [-1, 0, 1],
    [-1, 0, 1],
    [-1, 0, 1],
  ],
  flat: [
    [-1, -1, -1],
    [0, 0, 0],
    [1, 1, 1],
  ],
  blur: [
    [1, 1, 1],
    [1, 1, 1],
    [1, 1, 1],
  ],
};
const start = Array.from({ length: 6 }, () => [0, 0, 0, 1, 1, 1]);

/** Paint a 6 × 6 picture; a 3 × 3 window turns it into a 4 × 4 map. */
export default function ConvPaint({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [picture, setPicture] = useState(start);
  const [kind, setKind] = useState<keyof typeof windows>('upright');
  const [[r, c], pick] = useState([1, 1]);
  const map = convolve(picture, windows[kind]);
  const pooled = maxPool(map);
  const win = windows[kind];
  const inside = (i: number, j: number) => i >= r && i < r + 3 && j >= c && j < c + 3;
  const colour = (v: number) =>
    v > 0
      ? `rgb(7 85 255 / ${Math.min(1, v / 9) * 0.75 + 0.08})`
      : v < 0
        ? `rgb(217 115 13 / ${Math.min(1, -v / 9) * 0.75 + 0.08})`
        : undefined;
  return (
    <div className="knob">
      <Choice
        name={zh ? '窗口' : 'Window'}
        options={[
          ['upright', zh ? '找竖边' : 'Find upright edges'],
          ['flat', zh ? '找横边' : 'Find flat edges'],
          ['blur', zh ? '数亮格' : 'Count bright squares'],
        ]}
        value={kind}
        onChange={setKind}
      />
      <div className="knob-grids">
        <figure>
          <figcaption>{zh ? '图片（点格子涂色）' : 'Picture (press to paint)'}</figcaption>
          <div className="knob-cells" style={{ gridTemplateColumns: 'repeat(6, 1fr)' }}>
            {picture.flatMap((row, i) =>
              row.map((v, j) => (
                <button
                  key={`${i},${j}`}
                  type="button"
                  aria-label={zh ? `第 ${i + 1} 行第 ${j + 1} 列` : `Row ${i + 1}, column ${j + 1}`}
                  aria-pressed={v === 1}
                  className={`${v ? 'is-bright' : ''} ${inside(i, j) ? 'is-inside' : ''}`}
                  onClick={() =>
                    setPicture(
                      picture.map((old, a) => old.map((x, b) => (a === i && b === j ? 1 - x : x))),
                    )
                  }
                >
                  {v}
                </button>
              )),
            )}
          </div>
        </figure>
        <figure>
          <figcaption>{zh ? '3 × 3 窗口' : '3 × 3 window'}</figcaption>
          <div className="knob-cells" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
            {win.flatMap((row, i) =>
              row.map((v, j) => (
                <span key={`${i},${j}`} className="is-inside">
                  {show(v)}
                </span>
              )),
            )}
          </div>
        </figure>
        <figure>
          <figcaption>{zh ? '结果（点一格看算法）' : 'Result (press to see the sum)'}</figcaption>
          <div className="knob-cells" style={{ gridTemplateColumns: 'repeat(4, 1fr)' }}>
            {map.flatMap((row, i) =>
              row.map((v, j) => (
                <button
                  key={`${i},${j}`}
                  type="button"
                  aria-pressed={i === r && j === c}
                  className={i === r && j === c ? 'is-inside' : ''}
                  style={{ background: colour(v) }}
                  onClick={() => pick([i, j])}
                >
                  {show(v)}
                </button>
              )),
            )}
          </div>
        </figure>
        <figure>
          <figcaption>{zh ? '每四格留最大的' : 'Keep the largest of each four'}</figcaption>
          <div className="knob-cells" style={{ gridTemplateColumns: 'repeat(2, 1fr)' }}>
            {pooled.flatMap((row, i) =>
              row.map((v, j) => (
                <span key={`${i},${j}`} style={{ background: colour(v) }}>
                  {show(v)}
                </span>
              )),
            )}
          </div>
        </figure>
      </div>
      <p className="knob-score" aria-live="polite">
        {win
          .flatMap((row, i) => row.map((w, j) => [picture[r + i]![c + j]!, w] as const))
          .filter(([v, w]) => v && w)
          .map(([v, w]) => `${v} × ${w < 0 ? `(${show(w)})` : w}`)
          .join(' + ') || 0}{' '}
        = <b>{show(map[r]![c]!)}</b>
        <br />
        <span className="is-muted">
          {zh ? '乘以 0 的格子没有写出来。' : 'Squares multiplied by 0 are left out.'}
        </span>
      </p>
      <div className="pycell-bar">
        <button type="button" onClick={() => setPicture(start)}>
          {zh ? '还原图片' : 'Restore the picture'}
        </button>
        <button type="button" onClick={() => setPicture(start.map((row) => row.map(() => 0)))}>
          {zh ? '清空图片' : 'Clear the picture'}
        </button>
      </div>
    </div>
  );
}
