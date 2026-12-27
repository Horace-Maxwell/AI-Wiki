import { withReadyControls } from '../withReadyControls';
import Formula, { texNumber as num } from './Formula';
import { useState } from 'react';
import { RotateCcw } from 'lucide-react';
import { leastAbsolute, leastSquares, sales } from '../../lib/drink-fit';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import SalesChart, { DayErrors } from './SalesChart';

const start = { w: 2, b: 10 };
function LineFit({
  locale,
  squares = false,
}: {
  locale: Locale;
  squares?: boolean;
}) {
  const zh = locale === 'zh';
  const [{ w, b }, set] = useState(start);
  const [day, select] = useState(2);
  const [key, reset] = useState(0);
  const { mae, mse, rows, absSum, squareSum } = sales(w, b);
  const selected = rows[day]!;
  const average = (
    <span>
      {zh ? '平均差' : 'Average miss'} <b>{show(mae, 3)}</b>
      {zh ? ' 杯' : ' cups'}
    </span>
  );
  const square = (
    <span>
      {zh ? '平方的平均（损失）' : 'Average square (loss)'} <b>{show(mse, 5)}</b>
      {zh ? ' 杯²' : ' cups²'}
    </span>
  );
  return (
    <div className="knob math-view sales-view">
      <SalesChart
        key={key}
        locale={locale}
        w={w}
        b={b}
        extended
        squares={squares}
        day={day}
        select={select}
      />
      <div className="lesson-math-read">
        <Formula
          tex={String.raw`\hat y=${num(w)}\cdot${selected.temp}${b < 0 ? '-' : '+'}${num(Math.abs(b))}=${num(selected.guess)}`}
        />
        <Formula
          tex={
            squares
              ? String.raw`\mathrm{MSE}=\frac{${num(squareSum)}}5=${num(mse)}`
              : String.raw`\mathrm{MAE}=\frac{${num(absSum)}}5=${num(mae)}`
          }
        />
      </div>
      <div className="sales-sliders">
        <Slider
          name={zh ? '权重 w（每升高 1 度）' : 'Weight w (cups per °C)'}
          value={w}
          min={0}
          max={4}
          step={0.02}
          digits={2}
          onChange={(v) => set({ w: v, b })}
        />
        <Slider
          name={zh ? '偏置 b（0 度时几杯）' : 'Bias b (cups at 0 °C)'}
          value={b}
          min={-20}
          max={40}
          step={0.2}
          onChange={(v) => set({ w, b: v })}
        />
      </div>
      <div className="sale-result">
        <div className="knob-score">{squares ? square : average}</div>
        {squares ? average : square}
      </div>
      <div className="sales-actions">
        <button type="button" className="is-main" onClick={() => set(leastSquares)}>
          {zh ? '看看最好的位置' : 'Show the best setting'} · {zh ? '平方' : 'squares'}
        </button>
        <button type="button" onClick={() => set(leastAbsolute)}>
          {zh ? '让平均差最小' : 'Minimize average miss'}
        </button>
        {squares && (
          <button type="button" onClick={() => set({ w: 3, b: 0 })}>
            w = 3, b = 0
          </button>
        )}
        <button
          type="button"
          onClick={() => {
            set(start);
            select(2);
            reset((k) => k + 1);
          }}
        >
          <RotateCcw />
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <div className="knob-note">
        {zh
          ? '用平方打分，大差距的影响更大。平方的平均值最低时，平均差是 1.52 杯。换个目标，滑块上有两组设置能把平均差降到 1.32 杯。'
          : 'Squaring gives large misses more weight. The best line for squares misses by 1.52 cups on average. Two settings on these sliders cut the average miss to 1.32 cups.'}
      </div>
      <DayErrors locale={locale} w={w} b={b} day={day} select={select} squares={squares} />
    </div>
  );
}

export default withReadyControls(LineFit);
