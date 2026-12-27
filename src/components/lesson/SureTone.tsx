import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { RotateCcw, Check, Search } from 'lucide-react';
import type { Locale } from '../../lib/types';
import { sales } from '../../lib/lesson-drinks';
import { MeterCup } from './DrinkDays';
import { Slider } from './kit';
import './conversation.css';
const total = sales.reduce((a, b) => a + b, 0);

function SureTone({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [claim, setClaim] = useState(312);
  const [open, reveal] = useState(false);
  const gap = claim - total;
  const difference = Math.abs(gap);
  const maximum = 360;
  const mean = (n: number) => (n / sales.length).toFixed(1);
  return (
    <div className="knob conversation">
      <div className="claim-text">
        <img src="/illustrations/coach.webp" width="84" height="84" alt="" />
        <div>
          {zh ? (
            <>
              根据这五天的记录，总销量为 <b>{claim}</b> 杯，日均 <b>{mean(claim)}</b>{' '}
              杯，数据准确无误。
            </>
          ) : (
            <>
              Based on five days of records, sales were exactly <b>{claim}</b> cups, averaging{' '}
              <b>{mean(claim)}</b> cups per day.
            </>
          )}
        </div>
      </div>
      <div className="claim-check">
        <div className="claim-days">
          {sales.map((v, i) => (
            <div key={i} data-glass={i}>
              <MeterCup
                title={zh ? '第' + (i + 1) + '天' : 'Day ' + (i + 1)}
                value={v}
                limit={100}
              />
              <span>{v}</span>
            </div>
          ))}
        </div>
        {open && (
          <div className="check-reveal">
            <div className="claim-readout">
              <b>
                <Formula tex={sales.join('+') + '=' + total} />
              </b>
              <span>
                <Formula
                  tex={String.raw`\bar x=\dfrac{${total}}{${sales.length}}=${mean(total)}`}
                />
              </span>
            </div>
            <div className="claim-track" aria-hidden>
              {sales.map((v, i) => (
                <i key={i} data-glass={i} style={{ width: (100 * v) / maximum + '%' }}>
                  {v}
                </i>
              ))}
              <span data-hit={!gap} style={{ left: (claim / maximum) * 100 + '%' }} />
            </div>
            <div className="lesson-math-read">
              <Formula tex={String.raw`\Delta S=${claim}-${total}=${gap}`} />
              <Formula
                tex={String.raw`\Delta\bar x=\dfrac{${gap}}{${sales.length}}=${mean(gap)}`}
              />
            </div>
            <div className="claim-diff" role="status" data-hit={!gap}>
              {!gap ? (
                <>
                  <Check />
                  {zh ? '总数和平均数都对得上。' : 'The total and the mean both match.'}
                </>
              ) : zh ? (
                `橙线标出原句的总数，比实际销量${gap > 0 ? '多' : '少'} ${difference} 杯，日均相差 ${mean(difference)} 杯。`
              ) : (
                `The orange mark puts the total ${difference} ${difference === 1 ? 'cup' : 'cups'} too ${gap > 0 ? 'high' : 'low'}. The daily mean is off by ${mean(difference)}.`
              )}
            </div>
          </div>
        )}
      </div>
      <Slider
        name={zh ? '换掉句子里的数' : 'Change the number in the sentence'}
        value={claim}
        min={240}
        max={maximum}
        step={1}
        onChange={setClaim}
      />
      <div className="fact-turn">
        <button
          type="button"
          className="is-main"
          onClick={() => reveal(!open)}
          aria-expanded={open}
        >
          <Search />
          {open ? (zh ? '收起' : 'Hide the check') : zh ? '自己加一遍' : 'Add it up yourself'}
        </button>
        {open && (
          <button type="button" onClick={() => setClaim(total)}>
            {zh ? '用实际总数' : 'Use the measured total'}
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            setClaim(312);
            reveal(false);
          }}
        >
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <div className="conversation-note">
        {zh
          ? '两个数字总能互相对上，因为平均数是用句子里的总数算的。请用五天的原始记录核实。'
          : 'The two numbers always agree with each other because the mean comes from the claimed total. Only the five daily records give you an independent check.'}
      </div>
    </div>
  );
}

export default withReadyControls(SureTone);
