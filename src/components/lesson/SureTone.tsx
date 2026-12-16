import { useState } from 'react';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import '../../styles/lessons.css';

const SOLD = [32, 43, 62, 74, 91];
const REAL = SOLD.reduce((a, b) => a + b, 0);

/** The sentence sounds equally sure whatever number it contains; only adding up settles it. */
export default function SureTone({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [claim, setClaim] = useState(312);
  const [open, setOpen] = useState(false);
  const full = 360;
  return (
    <div className="knob">
      <div className="knob-chat">
        <p>
          {zh ? (
            <>
              根据这五天的记录，总销量为 <b>{claim}</b> 杯，数据准确无误。
            </>
          ) : (
            <>
              Based on the five days of records, total sales were exactly <b>{claim}</b> cups.
            </>
          )}
        </p>
      </div>
      <Slider
        name={zh ? '换掉句子里的数' : 'Change the number in the sentence'}
        value={claim}
        min={240}
        max={360}
        step={1}
        onChange={setClaim}
      />
      <div className="pycell-bar">
        <button type="button" className="is-main" onClick={() => setOpen(!open)}>
          {open ? (zh ? '收起' : 'Hide the check') : zh ? '自己加一遍' : 'Add it up yourself'}
        </button>
      </div>
      {open && (
        <>
          <div
            className="knob-stack knob-claim"
            role="img"
            aria-label={
              zh
                ? `真实总数 ${REAL}，句子里说 ${claim}`
                : `Real total ${REAL}, the sentence says ${claim}`
            }
          >
            {SOLD.map((v, i) => (
              <i key={i} style={{ width: `${((v / full) * 100).toFixed(2)}%` }}>
                {v}
              </i>
            ))}
            <span style={{ left: `${((claim / full) * 100).toFixed(2)}%` }} />
          </div>
          <p className="knob-score" aria-live="polite">
            {SOLD.join(' + ')} = <b>{REAL}</b>
            {zh ? '，句子里说 ' : ', and the sentence says '}
            <b>{claim}</b>
            {claim === REAL
              ? zh
                ? '。这次对了。'
                : '. This time it is right.'
              : zh
                ? `，差了 ${Math.abs(claim - REAL)}。橙色线是句子说的位置。`
                : `. It is off by ${Math.abs(claim - REAL)}. The orange mark is where the sentence puts it.`}
          </p>
        </>
      )}
      {!open && (
        <p className="knob-note">
          {zh
            ? '不管换成哪个数，这句话听起来都一样肯定。'
            : 'Whatever number you put in, the sentence sounds equally sure.'}
        </p>
      )}
    </div>
  );
}
