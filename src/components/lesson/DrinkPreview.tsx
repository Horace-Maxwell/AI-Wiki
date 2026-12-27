import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { RotateCcw } from 'lucide-react';
import { averageMiss, days, guess } from '../../lib/one-knob';
import type { Locale } from '../../lib/types';

/** A prediction before lesson one. All three candidate rules use the lesson's
 * five days of observations. Tomorrow's 28 °C is deliberately absent. */
function DrinkPreview({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [choice, choose] = useState<number>();
  const miss = choice === undefined ? null : averageMiss(choice);
  const scale = (v: number) => `${(100 * v) / 124}%`;
  return (
    <div className="drink-preview">
      <div>
        <h3>{zh ? '冷饮摊开张了' : 'Try it at the drink stand'}</h3>
        <p>
          {zh
            ? '每升高 1 °C，你打算多备几杯？先选一个数，把每天的气温乘以它。'
            : 'How many more drinks per extra degree? Pick a number. Multiply each day’s temperature by it.'}
        </p>
        <div
          className="rule-options"
          role="group"
          aria-label={zh ? '每度增加的杯数' : 'Extra cups per degree'}
        >
          {[2, 3, 4].map((w) => (
            <button key={w} type="button" aria-pressed={choice === w} onClick={() => choose(w)}>
              {zh ? `${w} 杯` : `${w} cups`}
            </button>
          ))}
          <button
            type="button"
            disabled={!choice}
            onClick={() => choose(undefined)}
            aria-label={zh ? '重来' : 'Reset'}
          >
            <RotateCcw size={18} aria-hidden="true" />
          </button>
        </div>
        <p className="drink-error" role="status">
          {choice === undefined || miss === null
            ? zh
              ? '先看前 5 天的实际销量。'
              : 'Start with the five days of sales.'
            : zh
              ? `平均每天差 ${miss.toFixed(1)} 杯。明天预计卖 ${choice} × 28 = ${guess(choice, 28)} 杯。`
              : `Off by ${miss.toFixed(1)} cups per day on average. Tomorrow’s guess is ${choice} × 28 = ${guess(choice, 28)} cups.`}
        </p>
      </div>
      <div className="drink-days">
        <div>
          <span>{zh ? '气温' : 'Temp'}</span>
          <span>{zh ? '已售' : 'Sold'}</span>
          <span>{zh ? '预测' : 'Guess'}</span>
        </div>
        {days.map((d) => (
          <div key={d.temp}>
            <b>{d.temp} °C</b>
            <span aria-hidden="true">
              <i style={{ width: scale(d.cups) }} />
              <i style={{ width: scale(choice ? guess(choice, d.temp) : 0) }} />
            </span>
            <b>{d.cups}</b>
            <b>{choice ? guess(choice, d.temp) : '–'}</b>
          </div>
        ))}
      </div>
    </div>
  );
}

export default withReadyControls(DrinkPreview);
