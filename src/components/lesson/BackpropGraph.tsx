import { useState } from 'react';
import { backprop } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';

/** Forward numbers first, then slopes revealed one at a time from the end. */
export default function BackpropGraph({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [w1, setW1] = useState(3);
  const [w2, setW2] = useState(4);
  const [step, setStep] = useState(0);
  const [x, target] = [2, 20];
  const n = backprop(x, w1, w2, target);
  const boxes: [number, number, string, number, number | null, number][] = [
    [66, 70, 'x', x, null, 9],
    [66, 220, 'w1', w1, n.dW1, 4],
    [206, 70, 'h = x × w1', n.h, n.dH, 3],
    [206, 220, 'w2', w2, n.dW2, 2],
    [346, 70, 'out = h × w2', n.out, n.dOut, 1],
    [488, 70, zh ? '损失' : 'loss', n.loss, null, 9],
  ];
  const notes = zh
    ? [
        '先从左往右算，得到损失。',
        `离损失最近的是 out。斜率是 2 × (${show(n.out)} − ${target}) = ${show(n.dOut)}。`,
        `w2 每多 1，out 多 h = ${show(n.h)}。所以 ${show(n.dOut)} × ${show(n.h)} = ${show(n.dW2)}。`,
        `h 每多 1，out 多 w2 = ${show(w2)}。所以 ${show(n.dOut)} × ${show(w2)} = ${show(n.dH)}。`,
        `w1 每多 1，h 多 x = ${x}。所以 ${show(n.dH)} × ${x} = ${show(n.dW1)}。`,
      ]
    : [
        'First work from left to right, up to the loss.',
        `The closest to the loss is out. Its slope is 2 × (${show(n.out)} − ${target}) = ${show(n.dOut)}.`,
        `1 more on w2 adds h = ${show(n.h)} to out. So ${show(n.dOut)} × ${show(n.h)} = ${show(n.dW2)}.`,
        `1 more on h adds w2 = ${show(w2)} to out. So ${show(n.dOut)} × ${show(w2)} = ${show(n.dH)}.`,
        `1 more on w1 adds x = ${x} to h. So ${show(n.dH)} × ${x} = ${show(n.dW1)}.`,
      ];
  return (
    <div className="knob">
      <svg viewBox="0 0 560 290" role="img" aria-label={notes[step]}>
        <path
          d="M116 70H156M256 70H296M396 70H438M116 205L176 108M256 205L316 108"
          className="knob-wire is-on"
        />
        {boxes.map(([cx, cy, name, value, slope, at]) => (
          <g key={name}>
            <rect
              x={cx - 50}
              y={cy - 38}
              width="100"
              height="76"
              rx="6"
              className={at === step ? 'knob-node is-out' : 'knob-node'}
            />
            <text x={cx} y={cy + 8} textAnchor="middle" className="knob-value">
              {show(value)}
            </text>
            <text x={cx} y={cy - 48} textAnchor="middle" className="knob-small">
              {name}
            </text>
            {slope !== null && step >= at && (
              <text x={cx} y={cy + 60} textAnchor="middle" className="knob-slope">
                {show(slope)}
              </text>
            )}
          </g>
        ))}
        <text x="488" y="130" textAnchor="middle" className="knob-small">
          {zh ? `目标 ${target}` : `target ${target}`}
        </text>
      </svg>
      <p className="knob-note" aria-live="polite">
        {notes[step]}
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={step === 4}
          onClick={() => setStep(step + 1)}
        >
          {zh ? '往回退一格' : 'Go back one link'}
        </button>
        <button
          type="button"
          onClick={() => {
            setStep(0);
            setW1(3);
            setW2(4);
          }}
        >
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <Slider name="w1 =" value={w1} min={0} max={5} step={0.5} onChange={setW1} />
      <Slider name="w2 =" value={w2} min={0} max={5} step={0.5} onChange={setW2} />
    </div>
  );
}
