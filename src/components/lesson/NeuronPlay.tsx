import { useState } from 'react';
import { relu } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import './learning-traces.css';
import { Choice, Slider } from './kit';

/** One neuron: inputs times weights, added up, plus a bias. */
export default function NeuronPlay({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [temp, setTemp] = useState(28);
  const [weekend, setWeekend] = useState(1);
  const [w1, setW1] = useState(3);
  const [w2, setW2] = useState(10);
  const [b, setB] = useState(1);
  const out = temp * w1 + weekend * w2 + b;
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
        {show(temp)} × {show(w1)} + {weekend} × {show(w2)} + {show(b)} = <b>{show(out)}</b>
        {out < 0 &&
          (zh
            ? `。销量不可能是负数。用 ReLU 可以把这个预测截到 ${relu(out)}。`
            : `. Negative sales make no sense. A ReLU would clip this prediction to ${relu(out)}.`)}
      </p>
    </div>
  );
}
