import { useState } from 'react';
import { errorCases } from '../../lib/lesson-code';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import '../../styles/lessons.css';

/** Read an error in order: last line, line number, boxes, then choose the repair. */
export default function ErrorReader({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [pick, setPick] = useState(0);
  const [step, setStep] = useState(0);
  const [fix, setFix] = useState<number>();
  const c = errorCases[pick]!;
  const say = c.say[locale];
  const [name, reason] = [
    c.error.slice(0, c.error.indexOf(':')),
    c.error.slice(c.error.indexOf(':')),
  ];
  const asks = zh
    ? ['1. 看最后一行', '2. 找行号', '3. 看那一行的盒子']
    : ['1. Read the last line', '2. Find the line number', '3. Look in the boxes on that line'];
  return (
    <div className="knob">
      <Choice
        name={zh ? '选一个报错' : 'Choose an error'}
        options={errorCases.map((e, i) => [i, e.error.split(':')[0]!] as const)}
        value={pick}
        onChange={(i) => {
          setPick(i);
          setStep(0);
          setFix(undefined);
        }}
      />
      <ol className="step-code">
        {c.code.split('\n').map((line, i) => (
          <li key={i} className={step > 1 && i + 1 === c.line ? 'is-on is-bad' : ''}>
            <code>{line}</code>
          </li>
        ))}
      </ol>
      <pre className="knob-raw knob-error">
        {'File "lesson.py", '}
        {step > 1 ? <mark>line {c.line}</mark> : `line ${c.line}`}
        {'\n'}
        {step > 0 ? <mark>{name}</mark> : name}
        {reason}
      </pre>
      <div className="knob-chat" aria-live="polite">
        {say.slice(0, step).map((s, i) => (
          <p key={i}>{s}</p>
        ))}
      </div>
      {step < 3 ? (
        <div className="pycell-bar">
          <button type="button" className="is-main" onClick={() => setStep(step + 1)}>
            {asks[step]}
          </button>
        </div>
      ) : (
        <>
          <p>
            <b>{zh ? '怎么改？' : 'How would you fix it?'}</b>
          </p>
          <div className="pycell-bar">
            {c.fixes.map((f, i) => (
              <button key={i} type="button" aria-pressed={fix === i} onClick={() => setFix(i)}>
                <code>{f.code}</code>
              </button>
            ))}
          </div>
          <p className="knob-note" aria-live="polite">
            {fix !== undefined && `${fix === c.right ? '✓ ' : '✗ '}${c.fixes[fix]!.why[locale]}`}
          </p>
        </>
      )}
    </div>
  );
}
