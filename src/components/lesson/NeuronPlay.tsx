import { useState } from 'react';
import { relu } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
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
    <div className="knob">
      <div className="knob-neuron">
        <div>
          {rows.map(([name, value, weight]) => (
            <p key={name}>
              <span className="knob-box">
                {name} <b>{show(value)}</b>
              </span>
              <span className="knob-link">× {show(weight)}</span>
              <span>= {show(value * weight)}</span>
            </p>
          ))}
          <p>
            <span className="knob-box">
              {zh ? '偏置' : 'Bias'} <b>{show(b)}</b>
            </span>
          </p>
        </div>
        <span aria-hidden="true">→</span>
        <p className="knob-chain">
          <span className="knob-box">
            {zh ? '加起来' : 'Add up'}
            <b>{show(out)}</b>
            {zh ? '杯' : 'cups'}
          </span>
        </p>
      </div>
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
      <p className="knob-score">
        {show(temp)} × {show(w1)} + {weekend} × {show(w2)} + {show(b)} = <b>{show(out)}</b>
        {out < 0 &&
          (zh ? `。再过一道 ReLU，就是 ${relu(out)}。` : `. After ReLU it would be ${relu(out)}.`)}
      </p>
    </div>
  );
}
