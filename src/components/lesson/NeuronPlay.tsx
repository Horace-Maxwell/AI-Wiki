import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber as num } from './Formula';
import { relu } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import './learning-traces.css';
import './compare-neuron.css';
import { RotateCcw } from 'lucide-react';
import { Choice, Slider } from './kit';

/** One neuron: inputs times weights, added up, plus a bias. */
function NeuronPlay({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [temp, setTemp] = useState(28);
  const [weekend, setWeekend] = useState(1);
  const [w1, setW1] = useState(3);
  const [w2, setW2] = useState(10);
  const [b, setB] = useState(1);
  const out = temp * w1 + weekend * w2 + b;
  const sameDay = temp * w1 + b;
  const peak = Math.max(1, Math.abs(sameDay), Math.abs(sameDay + w2));
  const reset = () => {
    setTemp(28);
    setWeekend(1);
    setW1(3);
    setW2(10);
    setB(1);
  };
  const factor = (n: number) => (n < 0 ? '(' + show(n) + ')' : show(n));
  const rows = [
    [zh ? '气温' : 'Temperature', temp, w1],
    [zh ? '周末（是 1，否 0）' : 'Weekend (yes 1, no 0)', weekend, w2],
  ] as const;
  return (
    <div className="knob neuron-demo">
      <div className="neuron-sum">
        <div>
          {rows.map(([name, value, weight]) => (
            <p key={name}>
              <span>
                {name}
                <b>{show(value)}</b>
              </span>
              <span>× {show(weight)}</span>
              <strong>{show(value * weight)}</strong>
            </p>
          ))}
          <p>
            <span>{zh ? '偏置' : 'Bias'}</span>
            <span>+</span>
            <strong>{show(b)}</strong>
          </p>
        </div>
        <svg viewBox="0 0 120 200" preserveAspectRatio="none" aria-hidden="true">
          {[32, 100, 168].map((y, i) => (
            <g key={i}>
              <path
                d={`M0 ${y} C66 ${y} 57 100 118 100`}
                stroke={['#85ecff', '#c2afff', '#ffd462'][i]}
                fill="none"
                strokeWidth="2.5"
              />
              <path
                className="sum-transfer"
                key={[temp * w1, weekend * w2, b][i]}
                d={`M0 ${y} C66 ${y} 57 100 118 100`}
                stroke="#fff"
                fill="none"
                strokeWidth="4"
                pathLength="100"
                strokeDasharray="18 103"
              />
            </g>
          ))}
        </svg>
        <div className="neuron-out" aria-live="polite">
          <span>{zh ? '加起来' : 'Add up'}</span>
          <b>{show(out)}</b>
          <span>{out < 0 ? (zh ? '线性输出' : 'Linear output') : zh ? '杯' : 'cups'}</span>
        </div>
      </div>
      <div className="neuron-sliders">
        <Slider
          name={zh ? '气温' : 'Temperature'}
          value={temp}
          min={0}
          max={35}
          step={1}
          onChange={setTemp}
        />
        <Choice
          name={zh ? '是不是周末' : 'Is it the weekend?'}
          options={[
            [0, zh ? '平日' : 'Weekday'],
            [1, zh ? '周末' : 'Weekend'],
          ]}
          value={weekend}
          onChange={setWeekend}
        />
        <Slider
          name={zh ? '气温的权重' : 'Weight for temperature'}
          value={w1}
          min={-5}
          max={5}
          step={0.5}
          onChange={setW1}
        />
        <Slider
          name={zh ? '周末的权重' : 'Weight for the weekend'}
          value={w2}
          min={-20}
          max={20}
          step={1}
          onChange={setW2}
        />
        <Slider name={zh ? '偏置' : 'Bias'} value={b} min={-20} max={20} step={1} onChange={setB} />
      </div>
      <p className="knob-score">
        <Formula
          tex={String.raw`z=${temp}\cdot${num(w1, 2, true)}+${weekend}\cdot${num(w2, 2, true)}${b < 0 ? '-' : '+'}${Math.abs(b)}`}
        />{' '}
        = <b>{show(out)}</b>
        {out < 0 &&
          (zh
            ? `。销量不可能是负数。用 ReLU 可以把这个预测截到 ${relu(out)}。`
            : `. Negative sales make no sense. A ReLU would clip this prediction to ${relu(out)}.`)}
      </p>
      <div className="neuron-compare">
        <section>
          <div className="neuron-heading">
            <b>{zh ? '同样的气温，换一天' : 'Same temperature, different day'}</b>
            <button type="button" onClick={reset}>
              <RotateCcw />
              {zh ? '重置' : 'Reset'}
            </button>
          </div>
          {[sameDay, sameDay + w2].map((v, i) => (
            <button
              key={i}
              type="button"
              className="neuron-compare-row"
              onClick={() => setWeekend(i)}
              aria-pressed={weekend === i}
            >
              <span>
                {i ? (zh ? '周末' : 'Weekend') : zh ? '平日' : 'Weekday'} · {temp} °C
              </span>
              <span aria-hidden>
                <i data-negative={v < 0} style={{ width: (Math.abs(v) / peak) * 50 + '%' }} />
              </span>
              <b>{show(v)}</b>
            </button>
          ))}
          <div>
            {zh ? '周末减平日' : 'Weekend minus weekday'} = {show(sameDay + w2)} − {factor(sameDay)}{' '}
            = <b>{show(w2)}</b>
          </div>
        </section>
        <div>
          <b>{zh ? '试试这个变化' : 'Try a change'}</b>
          <p>
            {weekend
              ? zh
                ? '切回平日，改动周末的权重，观察哪条预测不动。'
                : 'Switch to a weekday. Change the weekend weight. Which prediction stays put?'
              : zh
                ? '平日的周末输入是 0。权重无论取多少，乘以 0 后都没有贡献。'
                : 'The weekend input is 0 on a weekday. Whatever weight you choose, multiplying it by 0 contributes nothing.'}
          </p>
          <p>
            {zh
              ? '给偏置加 1，两天的线性输出都会增加 1。'
              : 'Add 1 to the bias and both linear outputs rise by 1.'}
          </p>
        </div>
      </div>
    </div>
  );
}

export default withReadyControls(NeuronPlay);
