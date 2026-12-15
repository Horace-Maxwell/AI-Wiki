import { useState } from 'react';
import { xorNet } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';

/** Four inputs through two hidden neurons, every number visible. */
export default function XorNet({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [[a, b], set] = useState([1, 0] as [number, number]);
  const { h1, h2, out } = xorNet(a, b);
  const circle = (x: number, y: number, name: string, value: number, strong = false) => (
    <g>
      <circle cx={x} cy={y} r="34" className={strong ? 'knob-node is-out' : 'knob-node'} />
      <text x={x} y={y + 7} textAnchor="middle" className="knob-value">
        {show(value)}
      </text>
      <text x={x} y={y + 56} textAnchor="middle">
        {name}
      </text>
    </g>
  );
  const wire = (
    x1: number,
    y1: number,
    x2: number,
    y2: number,
    w: number,
    on: boolean,
    at = 0.5,
  ) => (
    <g>
      <path d={`M${x1} ${y1}L${x2} ${y2}`} className={on ? 'knob-wire is-on' : 'knob-wire'} />
      <text x={x1 + (x2 - x1) * at} y={y1 + (y2 - y1) * at - 6} textAnchor="middle">
        × {show(w)}
      </text>
    </g>
  );
  return (
    <div className="knob">
      <Choice
        name={zh ? '两个开关' : 'Two switches'}
        options={[0, 1, 2, 3].map((i) => [i, `${i >> 1}${zh ? '，' : ', '}${i & 1}`] as const)}
        value={a * 2 + b}
        onChange={(i) => set([i >> 1, i & 1])}
      />
      <svg
        viewBox="0 0 560 300"
        role="img"
        aria-label={
          zh
            ? `输入 ${a} 和 ${b}，中间 ${h1} 和 ${h2}，输出 ${out}`
            : `Inputs ${a} and ${b}, hidden ${h1} and ${h2}, output ${out}`
        }
      >
        {wire(94, 70, 246, 70, 1, a > 0)}
        {wire(94, 78, 246, 206, 1, a > 0, 0.25)}
        {wire(94, 206, 246, 78, 1, b > 0, 0.25)}
        {wire(94, 214, 246, 214, 1, b > 0)}
        {wire(314, 78, 446, 138, 1, h1 > 0)}
        {wire(314, 206, 446, 148, -2, h2 > 0)}
        {circle(60, 70, zh ? '开关甲' : 'switch A', a)}
        {circle(60, 214, zh ? '开关乙' : 'switch B', b)}
        {circle(280, 70, zh ? '神经元 1' : 'neuron 1', h1)}
        {circle(280, 214, zh ? '神经元 2' : 'neuron 2', h2)}
        {circle(480, 142, zh ? '输出' : 'output', out, true)}
      </svg>
      <p className="knob-score">
        {zh ? '神经元 1' : 'Neuron 1'} = ReLU({a} + {b}) = <b>{h1}</b>
        <br />
        {zh ? '神经元 2' : 'Neuron 2'} = ReLU({a} + {b} − 1) = <b>{h2}</b>
        <br />
        {zh ? '输出' : 'Output'} = {h1} − 2 × {h2} = <b>{show(out)}</b>
      </p>
    </div>
  );
}
