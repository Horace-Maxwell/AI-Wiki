import { useState } from 'react';
import { lossLog } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Plot, Slider } from './kit';

/** The real training record of the site's small model. */
export default function LossCurve({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [at, setAt] = useState(0);
  const loss = lossLog[at]!;
  const chance = Math.exp(-loss);
  return (
    <div className="knob">
      <Plot
        x={[0, 14]}
        y={[3, 8]}
        xTicks={[0, 2, 4, 6, 8, 10, 12, 14]}
        yTicks={[3, 4, 5, 6, 7, 8]}
        xLabel={zh ? '训练步数（千步）' : 'training steps (thousands)'}
        yLabel={zh ? '损失（没见过的文字）' : 'loss (text it has not seen)'}
        label={
          zh
            ? `${at * 1000} 步时损失 ${show(loss, 3)}`
            : `Loss ${show(loss, 3)} after ${at * 1000} steps`
        }
      >
        {(X, Y) => (
          <>
            <path
              d={`M${lossLog.map((v, i) => `${X(i)} ${Y(v)}`).join('L')}`}
              className="knob-line"
            />
            <circle cx={X(at)} cy={Y(loss)} r="8" />
          </>
        )}
      </Plot>
      <Slider
        name={zh ? '看第几千步' : 'Thousands of steps'}
        value={at}
        min={0}
        max={14}
        step={1}
        onChange={setAt}
      />
      <p className="knob-score">
        {zh ? '损失' : 'Loss'} <b>{show(loss, 3)}</b>
        <br />
        {zh
          ? '相当于给正确的下一块大约'
          : 'That is like giving the right next piece a chance of about'}{' '}
        exp(−{show(loss, 3)}) = <b>{show(chance, 5)}</b>
        {zh
          ? `，也就是约 ${Math.round(1 / chance)} 分之一。`
          : `, or 1 in ${Math.round(1 / chance)}.`}
      </p>
    </div>
  );
}
