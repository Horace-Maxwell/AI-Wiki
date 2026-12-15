import { useState } from 'react';
import { attend, qkv } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';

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
  ];
  const seen = [1, 3, 4, 5, 6, 6][step]!;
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
      <p className="knob-flow" aria-live="polite">
        {zh ? '问题 Q' : 'Query Q'} <b>{step > 0 ? list(a.q) : '?'}</b>
      </p>
      <div className="knob-scroll">
        <table>
          <thead>
            <tr>
              <td />
              {columns.map(([name]) => (
                <th key={name}>{name}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {WORDS.map((w, i) => (
              <tr key={w}>
                <th scope="row">{w}</th>
                {columns.map(([name, value], c) => (
                  <td key={name}>{c < seen ? value(i) : ''}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="knob-note" aria-live="polite">
        {notes[step]}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={step === 5}
          onClick={() => setStep(step + 1)}
        >
          {zh ? '下一步' : 'Next step'}
        </button>
        <button type="button" disabled={step === 0} onClick={() => setStep(step - 1)}>
          {zh ? '上一步' : 'Back'}
        </button>
      </div>
    </div>
  );
}
