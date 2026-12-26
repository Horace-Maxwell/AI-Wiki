import { useState } from 'react';
import { show } from '../../lib/lesson-math';
import { softmax } from '../../lib/lesson-nets';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';

const WORDS = ['the', 'cat', 'sat', 'down'];
const SCORES = [
  [1, 2, 0, 1],
  [2, 1, 1, 0],
  [0, 2, 1, 2],
  [1, 1, 2, 1],
];

/** Who may look at whom. Hidden scores become −∞, so their share is 0. */
export default function MaskGrid({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [masked, setMasked] = useState(0);
  const [row, setRow] = useState(1);
  const scores = SCORES.map((r, i) => r.map((s, j) => (masked && j > i ? -Infinity : s)));
  const shares = scores.map((r) => softmax(r));
  const grid = (values: number[][], digits: number, caption: string) => (
    <table>
      <caption>{caption}</caption>
      <thead>
        <tr>
          <td />
          {WORDS.map((w) => (
            <th key={w} scope="col">
              {w}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {WORDS.map((w, i) => (
          <tr key={w} className={i === row ? 'is-on' : ''}>
            <th scope="row">{w}</th>
            {values[i]!.map((v, j) => (
              <td
                key={j}
                className={masked && j > i ? 'is-hidden' : ''}
                style={
                  digits
                    ? { backgroundColor: `rgb(7 85 255 / ${(v * 0.6).toFixed(2)})` }
                    : undefined
                }
              >
                {v === -Infinity ? '−∞' : show(v, digits)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
  const allowed = WORDS.filter((_, j) => !masked || j <= row);
  return (
    <div className="knob">
      <Choice
        name={zh ? '遮挡' : 'Mask'}
        options={[
          [0, zh ? '不遮' : 'No mask'],
          [1, zh ? '遮住后面的词' : 'Hide later words'],
        ]}
        value={masked}
        onChange={setMasked}
      />
      <Choice
        name={zh ? '轮到哪个词' : 'Whose turn'}
        options={WORDS.map((w, i) => [i, w] as const)}
        value={row}
        onChange={setRow}
      />
      <div
        className="mask-flow"
        aria-label={zh ? '所选词的注意力权重' : 'Attention from selected word'}
      >
        {WORDS.map((w, i) => (
          <div key={w} data-active={i === row} data-cut={!!masked && i > row}>
            <span>{w}</span>
            <div>
              <i style={{ height: `${100 * shares[row]![i]!}%` }} />
            </div>
            <b>
              {masked && i > row
                ? zh
                  ? '不可见'
                  : 'Hidden'
                : show(shares[row]![i]! * 100, 1) + '%'}
            </b>
          </div>
        ))}
      </div>
      <div className="knob-matrices">
        {grid(scores, 0, zh ? '得分' : 'Scores')}
        {grid(shares, 2, zh ? '权重（每行加起来是 1）' : 'Weights (each row adds up to 1)')}
      </div>
      <p className="knob-note" aria-live="polite">
        {zh
          ? `“${WORDS[row]}”能看到：${allowed.join('、')}。它要猜的是后面的${row < 3 ? `“${WORDS[row + 1]}”` : '那个词'}。`
          : `“${WORDS[row]}” can look at: ${allowed.join(', ')}. It has to guess ${row < 3 ? `“${WORDS[row + 1]}”` : 'whatever comes next'}.`}
        {!masked &&
          row < 3 &&
          (zh
            ? '可答案就摆在眼前，这是作弊。'
            : ' But the answer is in plain sight. That is cheating.')}
      </p>
    </div>
  );
}
