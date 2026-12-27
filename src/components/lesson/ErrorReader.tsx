import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { errorCases } from '../../lib/lesson-code';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import { PyTrace, PyLine } from './DrinkDays';
import PythonCell from '../PythonCell';
import '../../styles/lessons.css';

/** Read an error in order: last line, line number, boxes, then choose the repair. */
function ErrorReader({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [pick, setPick] = useState(0);
  const [step, setStep] = useState(0);
  const [fix, setFix] = useState<number>();
  useBoardState('error', { pick, step, fix }, (s) => {
    if (
      integer(s.pick, errorCases.length - 1) &&
      integer(s.step, 3) &&
      (s.fix === undefined ||
        (s.step === 3 && integer(s.fix, errorCases[s.pick]!.fixes.length - 1)))
    ) {
      setPick(s.pick);
      setStep(s.step);
      setFix(s.fix);
    }
  });
  const c = errorCases[pick]!;
  const say = c.say[locale];
  const [name, reason] = [
    c.error.slice(0, c.error.indexOf(':')),
    c.error.slice(c.error.indexOf(':')),
  ];
  const repair = fix === undefined ? undefined : c.fixes[fix];
  const changed = c.code
    .split('\n')
    .map((line, i) => (repair && repair.at === i + 1 ? repair.code : line));
  const asks = zh
    ? ['1. 看最后一行', '2. 找行号', '3. 看那一行的盒子']
    : ['1. Read the last line', '2. Find the line number', '3. Look in the boxes on that line'];
  return (
    <div className="knob day-error">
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
      <PyTrace locale={locale} lines={c.code.split('\n')} active={step > 1 ? c.line - 1 : -1} />
      <div className="error-path" aria-hidden>
        {asks.map((s, i) => (
          <span data-found={step > i} key={i}>
            {s}
          </span>
        ))}
      </div>
      <pre className="knob-raw knob-error">
        {'File "lesson.py", '}
        {step > 1 ? <mark>line {c.line}</mark> : `line ${c.line}`}
        {'\n'}
        {step > 0 ? <mark>{name}</mark> : name}
        {reason}
      </pre>
      <div className="error-sequence" aria-live="polite">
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
                <PyLine line={f.code} />
              </button>
            ))}
          </div>
          <p className="knob-note" aria-live="polite">
            {fix !== undefined && `${fix === c.right ? '✓ ' : '✗ '}${c.fixes[fix]!.why[locale]}`}
          </p>
          {repair && (
            <div className="repair-test">
              <strong>
                {zh
                  ? `试跑改过第 ${repair.at} 行的程序`
                  : `Try the program with line ${repair.at} changed`}
              </strong>
              <PythonCell locale={locale} key={pick + ':' + fix} code={changed.join('\n')} />
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default withReadyControls(ErrorReader);
