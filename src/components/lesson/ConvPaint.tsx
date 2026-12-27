import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { convolve, maxPool } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import Playback from './Playback';
import './transformations.css';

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
function ConvPaint({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [picture, setPicture] = useState(start);
  const [kind, setKind] = useState<keyof typeof windows>('upright');
  const [at, seek] = useState(1);
  const [revision, end] = useState(0);
  const stop = () => end((i) => i + 1);
  const [r, c] = [Math.floor(at / 4), at % 4];
  const map = convolve(picture, windows[kind]);
  const pooled = maxPool(map);
  const win = windows[kind];
  const subtotals = win.map((weights, i) =>
    weights.reduce((s, w, j) => s + w * picture[r + i]![c + j]!, 0),
  );
  const inside = (i: number, j: number) => i >= r && i < r + 3 && j >= c && j < c + 3;
  const colour = (v: number) =>
    v > 0
      ? `rgb(7 85 255 / ${Math.min(1, v / 9) * 0.75 + 0.08})`
      : v < 0
        ? `rgb(217 115 13 / ${Math.min(1, -v / 9) * 0.75 + 0.08})`
        : undefined;
  return (
    <div className="knob conv-demo">
      <Choice
        name={zh ? '窗口' : 'Window'}
        options={[
          ['upright', zh ? '找竖边' : 'Find upright edges'],
          ['flat', zh ? '找横边' : 'Find flat edges'],
          ['blur', zh ? '数亮格' : 'Count bright squares'],
        ]}
        value={kind}
        onChange={(value) => {
          stop();
          setKind(value);
        }}
      />
      <div className="knob-grids">
        <figure>
          <figcaption>{zh ? '图片（点格子涂色）' : 'Picture (press to paint)'}</figcaption>
          <div className="knob-cells" style={{ gridTemplateColumns: 'repeat(6, 1fr)' }}>
            <i
              aria-hidden="true"
              className="conv-window"
              style={{
                transform: `translate(calc(${(c * 100) / 3}% + ${c}px),calc(${(r * 100) / 3}% + ${r}px))`,
              }}
            />
            {picture.flatMap((row, i) =>
              row.map((v, j) => (
                <button
                  key={`${i},${j}`}
                  type="button"
                  aria-label={zh ? `第 ${i + 1} 行第 ${j + 1} 列` : `Row ${i + 1}, column ${j + 1}`}
                  aria-pressed={v === 1}
                  className={`${v ? 'is-bright' : ''} ${inside(i, j) ? 'is-inside' : ''}`}
                  onClick={() => {
                    stop();
                    setPicture(
                      picture.map((old, a) => old.map((x, b) => (a === i && b === j ? 1 - x : x))),
                    );
                  }}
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
                  aria-label={
                    zh
                      ? `输出第 ${i + 1} 行第 ${j + 1} 列，${show(v)}`
                      : `Output row ${i + 1}, column ${j + 1}, ${show(v)}`
                  }
                  className={i === r && j === c ? 'is-inside' : ''}
                  style={{ background: colour(v) }}
                  onClick={() => {
                    stop();
                    seek(4 * i + j);
                  }}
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
                <span
                  key={`${i},${j}`}
                  className={i === Math.floor(r / 2) && j === Math.floor(c / 2) ? 'pool-hit' : ''}
                  style={{ background: colour(v) }}
                >
                  {show(v)}
                </span>
              )),
            )}
          </div>
        </figure>
      </div>
      <div className="conv-products">
        {win.map((row, i) => {
          const terms = row.map((w, j) => w * picture[r + i]![c + j]!);
          return (
            <div key={i}>
              <span>{zh ? `第 ${i + 1} 行` : `Row ${i + 1}`}</span>
              <div>
                {row.map((w, j) => (
                  <span key={j} data-nonzero={!!terms[j]}>
                    {picture[r + i]![c + j]} × {w < 0 ? '(−1)' : w}
                  </span>
                ))}
              </div>
              <b>{show(terms.reduce((a, b) => a + b, 0))}</b>
            </div>
          );
        })}
      </div>
      <p className="knob-score" aria-live="polite">
        <Formula
          tex={String.raw`Y_{${r},${c}}=${subtotals.map((v, i) => (i === 0 ? v : (v < 0 ? '-' : '+') + Math.abs(v))).join('')}`}
        />{' '}
        = <b>{show(map[r]![c]!)}</b>
        <br />
        <span className="is-muted">
          {zh
            ? '这里加的是三行小计，行列从 0 编号。对应 2 × 2 区域的最大值'
            : 'Add the three row totals. Indices start at 0. Max in the matching 2 × 2 block'}
          {' = '}
          {show(pooled[Math.floor(r / 2)]![Math.floor(c / 2)]!)}
        </span>
      </p>
      <Playback
        locale={locale}
        at={at}
        last={15}
        seek={seek}
        key={revision}
        delay={1150}
        nextLabel={zh ? '移到下一格' : 'Slide window'}
      />
      <div className="pycell-bar conv-buttons">
        <button
          type="button"
          onClick={() => {
            stop();
            setPicture(start);
            seek(1);
            setKind('upright');
          }}
        >
          {zh ? '还原图片' : 'Restore the picture'}
        </button>
        <button
          type="button"
          onClick={() => {
            stop();
            setPicture(start.map((row) => row.map(() => 0)));
          }}
        >
          {zh ? '清空图片' : 'Clear the picture'}
        </button>
      </div>
    </div>
  );
}

export default withReadyControls(ConvPaint);
