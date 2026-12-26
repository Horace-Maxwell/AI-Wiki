import { useState } from 'react';
import { attend, qkv } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import Playback from './Playback';

const WORDS = ['the', 'cat'];
const list = (v: readonly number[], digits = 3) => `[${v.map((n) => show(n, digits)).join(', ')}]`;

/** One full attention calculation for two tokens, one step at a time. */
export default function QkvSteps({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [reader, setReader] = useState(1);
  const [step, setStep] = useState(0);
  const a = attend(reader);
  const columns: [string, (i: number) => string][] = [
    [zh ? 'token 的数' : 'token numbers', (i) => list(qkv.x[i]!)],
    [zh ? '键 K' : 'key K', (i) => list(a.k[i]!)],
    [zh ? '值 V' : 'value V', (i) => list(a.v[i]!)],
    ['Q · K', (i) => show(a.scores[i]!)],
    ['÷ √2', (i) => show(a.scaled[i]!, 3)],
    ['softmax', (i) => show(a.weights[i]!, 3)],
    [zh ? '取出的值' : 'Share × V', (i) => list(a.v[i]!.map((n) => n * a.weights[i]!))],
  ];
  const seen = [1, 3, 4, 5, 6, 7][step]!;
  const notes = zh
    ? [
        '每个 token 先有自己的一串数。',
        `“${WORDS[reader]}”拿出问题 Q = ${list(a.q)}。每个 token 都拿出 K 和 V。`,
        '拿 Q 和每个 K 做点积，得到得分。',
        '每串有 2 个数，所以除以 √2（约 1.414），免得得分太大。',
        'softmax 把得分变成占比，加起来是 1。',
        `按占比混合 V，得到 ${list(a.out)}。`,
      ]
    : [
        'Each token starts with its own list of numbers.',
        `“${WORDS[reader]}” asks with Q = ${list(a.q)}. Every token offers a K and a V.`,
        'Take the dot product of Q with each K to get the scores.',
        'Each list has 2 numbers, so divide by √2 (about 1.414) to keep scores from growing too big.',
        'softmax turns the scores into shares that add up to 1.',
        `Blend the V lists by those shares to get ${list(a.out)}.`,
      ];
  return (
    <div className="knob">
      <Choice
        name={zh ? '谁在提问' : 'Which token is asking'}
        options={WORDS.map((w, i) => [i, zh ? `“${w}”提问` : `“${w}” asks`] as const)}
        value={reader}
        onChange={setReader}
      />
      <div className="qkv-view">
        <div className="qkv-origin">
          <strong>
            <span>{WORDS[reader]}</span> <span>Q</span>
          </strong>
          <output>{step ? list(a.q) : '?'}</output>
          <div className="qkv-trails" aria-hidden="true">
            <svg viewBox="0 0 160 140" preserveAspectRatio="none">
              {[0, 1].map((i) => (
                <g key={i}>
                  <path
                    d={`M0 70C76 70 73 ${i ? 118 : 22} 160 ${i ? 118 : 22}`}
                    stroke={step >= 4 ? 'var(--azure)' : 'var(--line-strong)'}
                    strokeWidth={step >= 4 ? 1 + 7 * a.weights[i]! : 2}
                    fill="none"
                  />
                  {!!step && (
                    <path
                      key={step}
                      className="qkv-travel"
                      d={`M0 70C76 70 73 ${i ? 118 : 22} 160 ${i ? 118 : 22}`}
                      pathLength="100"
                      strokeDasharray="12 110"
                      fill="none"
                      stroke="#ffcd6b"
                      strokeWidth="4"
                    />
                  )}
                </g>
              ))}
            </svg>
          </div>
        </div>
        <table aria-label={zh ? '两组键和值' : 'Two sets of keys and values'}>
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
            {columns.map(([title, value], c) => (
              <tr key={title} className={c === seen - 1 || (step === 1 && c === 1) ? 'is-on' : ''}>
                <th scope="row">{title}</th>
                {WORDS.map((w, i) => (
                  <td key={w}>
                    {c < seen ? <span key={value(i)}>{value(i)}</span> : '·'}
                    {c === 5 && step >= 4 && <i style={{ width: `${100 * a.weights[i]!}%` }} />}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="knob-note" aria-live="polite">
        {notes[step]}
      </p>
      <Playback locale={locale} at={step} last={5} seek={setStep} />
    </div>
  );
}
