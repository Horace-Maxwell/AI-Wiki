import Playback from './Playback';
import { useState } from 'react';
import { mix } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import { relu, softmax } from '../../lib/lesson-nets';
import type { Locale } from '../../lib/types';
import '../../styles/lessons.css';

const WORDS = ['the', 'cat', 'sat'];
const START = [
  [1, 0, 1, 0],
  [0, 2, 0, 1],
  [1, 1, 0, 2],
];
const even = (row: number[]) => {
  const mean = row.reduce((a, b) => a + b, 0) / row.length;
  const spread = Math.sqrt(row.reduce((a, b) => a + (b - mean) ** 2, 0) / row.length) || 1;
  return row.map((v) => (v - mean) / spread);
};
const plus = (a: number[][], b: number[][]) => a.map((r, i) => r.map((v, j) => v + b[i]![j]!));
/** Attention where each token's own (evened-out) numbers serve as Q, K and V. */
const talk = (x: number[][]) => {
  const n = x.map(even);
  return n.map((q, i) =>
    mix(
      softmax(n.map((k, j) => (j > i ? -Infinity : q.reduce((s, v, d) => s + v * k[d]!, 0) / 2))),
      n,
    ),
  );
};
/** A tiny network applied to each row on its own. */
const think = (x: number[][]) =>
  x.map(even).map((r) => r.map((v, d) => 0.5 * relu(v) - 0.5 * relu(r[(d + 1) % 4]!)));

const stages = (() => {
  const said = talk(START);
  const a = plus(START, said);
  const thought = think(a);
  return [START, said, a, thought, plus(a, thought)];
})();

/** Follow a 3 × 4 table through one block. Its size never changes. */
export default function BlockTour({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [step, setStep] = useState(0);
  const [[r, c], choose] = useState<[number, number]>([1, 0]);
  const names = zh
    ? ['进来', '注意力算出的改动', '加回去', '小网络算出的改动', '再加回去']
    : [
        'Coming in',
        'Change from attention',
        'Add it back',
        'Change from the small network',
        'Add it back again',
      ];
  const notes = zh
    ? [
        '3 个 token，每个 4 个数。一行是一个 token。',
        '先把每行的数调匀，再让各个 token 互相看。每行得到一份改动。',
        '把改动加到原来的数上。原来的内容还在。',
        '每行单独进同一个小网络，这一步不看别的 token。',
        '再加一次。出去的表还是 3 × 4，可以直接送进下一个块。',
      ]
    : [
        '3 tokens with 4 numbers each. One row is one token.',
        'Even out each row, then let the tokens look at each other. Each row gets a change.',
        'Add the change to the original numbers. The original is still in there.',
        'Each row goes through the same small network alone. No looking at other tokens here.',
        'Add once more. The table going out is still 3 × 4, ready for the next block.',
      ];
  return (
    <div className="knob block-tour">
      <ol className="knob-steps">
        {names.map((n, i) => (
          <li key={i}>
            <button type="button" aria-pressed={i === step} onClick={() => setStep(i)}>
              {i + 1}. {n}
            </button>
          </li>
        ))}
      </ol>
      <table className="knob-table">
        <tbody>
          {stages[step]!.map((row, i) => (
            <tr key={i}>
              <th scope="row">{WORDS[i]}</th>
              {row.map((v, j) => (
                <td
                  key={j}
                  style={{
                    backgroundColor: `rgb(${v < 0 ? '217 115 13' : '7 85 255'} / ${Math.min(0.6, Math.abs(v) / 5).toFixed(2)})`,
                  }}
                >
                  <button
                    type="button"
                    aria-label={`${WORDS[i]} · ${j + 1} → ${show(v)}`}
                    aria-pressed={i === r && j === c}
                    onClick={() => choose([i, j])}
                  >
                    <span key={step}>
                      {step % 2 && v > 0 ? '+' : ''}
                      {show(v)}
                    </span>
                  </button>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="block-trace">
        <div>
          <small>{zh ? '选一个数' : 'Select a number'}</small>
          <b>
            {WORDS[r]} · {zh ? `第 ${c + 1} 列` : `column ${c + 1}`}
          </b>
        </div>
        {([0, 1, 2, 3, 4] as const).map((k) => (
          <div key={k} data-current={k === step} data-later={k > step}>
            <small>
              {
                (zh
                  ? ['输入', '注意力', '相加', '小网络', '再相加']
                  : ['Input', 'Attention', 'Sum', 'Network', 'Sum'])[k]
              }
            </small>
            <b>{k > step ? '·' : show(stages[k]![r]![c]!, 3)}</b>
          </div>
        ))}
      </div>
      <p className="knob-note" aria-live="polite">
        {notes[step]}{' '}
        {step > 0 && (zh ? '表中数值经过四舍五入。' : 'Values are rounded for display.')}
      </p>
      <Playback locale={locale} at={step} last={4} seek={setStep} names={names} />
    </div>
  );
}
