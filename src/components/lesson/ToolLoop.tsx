import { useState } from 'react';
import type { Locale } from '../../lib/types';
import '../../styles/lessons.css';

/** Model and program take turns; everything passes through one growing piece of text. */
export default function ToolLoop({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [text, setText] = useState('32 43 62 74 91');
  const [step, setStep] = useState(0);
  const parts = text.split(/[\s,，、]+/).filter(Boolean);
  const numbers = parts
    .map(Number)
    .filter((n) => Number.isFinite(n))
    .slice(0, 12);
  const total = numbers.reduce((a, b) => a + b, 0);
  const shown = Math.round(total * 1e6) / 1e6;
  const stages = [
    {
      who: 'ask',
      button: zh ? '模型读提示词，写出请求' : 'The model reads the prompt and writes a request',
      line: zh
        ? `User: 这几天一共卖了多少杯？${numbers.join('、')}`
        : `User: How many cups in total? ${numbers.join(', ')}`,
    },
    {
      who: 'model',
      button: zh ? '程序照着请求去算' : 'The program does what it asks',
      line: `CALL sum ${numbers.join(' ')}`,
    },
    {
      who: 'tool',
      button: zh ? '模型再读一遍，写出回答' : 'The model reads it all again and answers',
      line: `RESULT ${shown}`,
    },
    {
      who: 'model',
      button: '',
      line: zh ? `Assistant: 一共卖了 ${shown} 杯。` : `Assistant: ${shown} cups in total.`,
    },
  ];
  const turn = step === 0 ? 'ask' : stages[step]!.who;
  const boxes = [
    ['model', zh ? '模型' : 'The model', zh ? '只会写文字' : 'only writes text'],
    ['tool', zh ? '程序 sum' : 'The program sum', zh ? '真的去加' : 'really adds'],
  ] as const;
  return (
    <div className="knob">
      <div className="knob-loop">
        {boxes.map(([id, name, what]) => (
          <div key={id} className={id === turn ? 'is-on' : ''}>
            <b>{name}</b>
            <small>{what}</small>
          </div>
        ))}
      </div>
      <ol
        className="knob-prompt"
        aria-live="polite"
        aria-label={zh ? '提示词，越来越长' : 'The prompt, growing'}
      >
        {stages.slice(0, step + 1).map((s, i) => (
          <li
            key={i}
            className={`${i === step ? 'is-on' : ''} ${s.who === 'tool' ? 'is-tool' : ''}`}
          >
            {s.line}
          </li>
        ))}
      </ol>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={step === 3 || !numbers.length}
          onClick={() => setStep(step + 1)}
        >
          {stages[step]!.button || (zh ? '完成' : 'Done')}
        </button>
        <button type="button" disabled={!step} onClick={() => setStep(0)}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <label>
        <span>{zh ? '换几个数（用空格隔开）' : 'Other numbers (with spaces between)'}</span>
        <input
          type="text"
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            setStep(0);
          }}
        />
      </label>
      {numbers.length < parts.length && (
        <p>{zh ? '只用纯数字，最多 12 个。' : 'Only plain numbers are used, 12 at most.'}</p>
      )}
      <p className="is-muted">
        {zh
          ? '模型的话是为这一课写好的，加法是真的在算。'
          : 'The model’s lines were written for this lesson; the adding is real.'}
      </p>
    </div>
  );
}
