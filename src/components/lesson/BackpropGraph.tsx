import { withReadyControls } from '../withReadyControls';
import { useEffect, useState } from 'react';
import Formula from './Formula';
import { ArrowRight, Pause, Play, RotateCcw, SkipBack } from 'lucide-react';
import { backprop } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import './backprop.css';
import GradientInspector from './GradientInspector';

interface Box {
  x: number;
  y: number;
  name: string;
  value: number;
  horizontal?: boolean;
}
const flow = [
  'M114 91H216',
  'M326 91H428',
  'M538 91H640',
  'M220 213C270 213 272 195 272 142',
  'M432 213C482 213 484 195 484 142',
];
const reverse = [
  { path: 'M684 45C668 -4 512 -4 496 45', x: 590, y: 15 },
  { path: 'M462 139C440 168 377 149 377 189', x: 418, y: 164 },
  { path: 'M472 45C456 -4 300 -4 284 45', x: 378, y: 15 },
  { path: 'M250 139C228 168 165 149 165 189', x: 206, y: 164 },
];

/** Forward signals propagate left to right. The two branches out of
 * each multiply have different derivatives but share the output adjoint. */
function BackpropGraph({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [w1, setW1] = useState(3);
  const [w2, setW2] = useState(4);
  const [step, seek] = useState(0);
  const [playing, play] = useState(false);
  const [revision, rerun] = useState(0);
  const [x, target] = [2, 20];
  const n = backprop(x, w1, w2, target);
  const boxes: Box[] = [
    { x: 61, y: 91, name: 'x', value: x },
    { x: 273, y: 91, name: 'h', value: n.h },
    { x: 485, y: 91, name: 'out', value: n.out },
    { x: 697, y: 91, name: zh ? '损失' : 'loss', value: n.loss },
    { x: 155, y: 215, name: 'w₁', value: w1, horizontal: true },
    { x: 367, y: 215, name: 'w₂', value: w2, horizontal: true },
  ];
  const slopes = [n.dOut, n.dW2, n.dH, n.dW1];
  const notes = zh
    ? [
        `先向右算。${x} × ${w1} = ${n.h}，再乘 ${w2} 得到 ${n.out}。目标是 ${target}，损失为 (${n.out} − ${target})² = ${n.loss}。`,
        `从损失回到 out。平方误差的斜率是 2 × (${n.out} − ${target}) = ${show(n.dOut)}。`,
        `沿支路走到 w₂。它每增加 1，out 就增加 h。损失对 w₂ 的斜率为 ${show(n.dOut)} × ${show(n.h)} = ${show(n.dW2)}。`,
        `再看通往 h 的支路。out 对 h 的斜率是 w₂。沿途相乘得到 ${show(n.dOut)} × ${w2} = ${show(n.dH)}。`,
        `最后到 w₁。h 对 w₁ 的斜率是 x。损失对 w₁ 的斜率为 ${show(n.dH)} × ${x} = ${show(n.dW1)}。`,
      ]
    : [
        `Go right first. ${x} × ${w1} gives ${n.h}. Multiply by ${w2} to get ${n.out}. With a target of ${target}, the loss is (${n.out} − ${target})² = ${n.loss}.`,
        `From loss back to out. The slope of the squared error is 2 × (${n.out} − ${target}) = ${show(n.dOut)}.`,
        `Follow the branch to w₂. Each extra unit of w₂ adds h to out. The loss slope is ${show(n.dOut)} × ${show(n.h)} = ${show(n.dW2)}.`,
        `Go back to out and take the branch to h. Its multiplier is w₂. The slope becomes ${show(n.dOut)} × ${w2} = ${show(n.dH)}.`,
        `Finish at w₁. Its multiplier on the way to h is x. The loss slope is ${show(n.dH)} × ${x} = ${show(n.dW1)}.`,
      ];
  const equations = [
    [
      String.raw`h=${x}\cdot${w1}=${n.h}`,
      String.raw`o=${w2}\cdot${n.h}=${n.out}`,
      String.raw`L=(${n.out}-${target})^2=${n.loss}`,
    ],
    [
      String.raw`\dfrac{\partial L}{\partial o}=2(o-${target})`,
      String.raw`2(${n.out}-${target})=${n.dOut}`,
    ],
    [
      String.raw`\dfrac{\partial L}{\partial w_2}=\dfrac{\partial L}{\partial o}\,h`,
      String.raw`${n.dOut}\cdot${n.h}=${n.dW2}`,
    ],
    [
      String.raw`\dfrac{\partial L}{\partial h}=\dfrac{\partial L}{\partial o}\,w_2`,
      String.raw`${n.dOut}\cdot${w2}=${n.dH}`,
    ],
    [
      String.raw`\dfrac{\partial L}{\partial w_1}=\dfrac{\partial L}{\partial h}\,x`,
      String.raw`${n.dH}\cdot${x}=${n.dW1}`,
    ],
  ];
  const explain = zh
    ? [
        '从左向右算，先记住中间值。目标是 20。',
        '误差平方后，斜率等于带符号的误差乘二。',
        '先固定 h。第二个权重每增大一，输出就增加 h。',
        '回到输出，这次固定第二个权重。两条支路从同一个斜率出发。',
        '把传到 h 的斜率再乘以输入 x，就得到了第一个权重的梯度。',
      ]
    : [
        'Read left to right. Keep the intermediate values. The target is 20.',
        'For a squared error, double the signed miss to get the slope.',
        'Hold h fixed. Each extra unit of the second weight adds h to the output.',
        'Start from the output again. This time keep the second weight fixed.',
        'Take the slope at h and multiply by the input x to reach the first weight.',
      ];
  const actions = zh
    ? ['前向计算', '损失对 out 的斜率', '损失对 w₂ 的斜率', '损失对 h 的斜率', '损失对 w₁ 的斜率']
    : ['Forward pass', 'Slope for out', 'Slope for w₂', 'Slope for h', 'Slope for w₁'];
  const jump = (n: number) => {
    seek(n);
    play(false);
  };
  const next = () => jump(step === 4 ? 0 : step + 1);
  useEffect(() => {
    if (!playing) return;
    const timer = window.setTimeout(() => {
      if (step < 4) seek(step + 1);
      if (step >= 3) play(false);
    }, 2750);
    return () => window.clearTimeout(timer);
  }, [step, playing]);
  const reset = () => {
    jump(0);
    setW1(3);
    setW2(4);
    rerun((x) => x + 1);
  };
  return (
    <div className="knob bp-trace" data-step-index={step}>
      <button
        type="button"
        className="bp-reset"
        aria-label={zh ? '重新开始' : 'Start over'}
        onClick={reset}
      >
        <RotateCcw size={17} />
        {zh ? '重置' : 'Reset'}
      </button>
      <div className="bp-grid">
        <svg role="img" viewBox="0 -5 760 253" aria-label={notes[step]}>
          <defs>
            <linearGradient id="bp-case" x2=".87" y2="1">
              <stop stopColor="#4372d4" />
              <stop offset=".07" stopColor="#384e93" />
              <stop offset=".35" stopColor="#182d65" />
              <stop offset=".66" stopColor="#111f52" />
              <stop offset="1" stopColor="#685bda" />
            </linearGradient>
            <linearGradient id="bp-glass" x2=".11" y2="1">
              <stop stopColor="#213877" />
              <stop offset=".5" stopColor="#0a397b" />
              <stop offset="1" stopColor="#2274a7" />
            </linearGradient>
            <linearGradient id="bp-bevel" x2=".89" y2=".56">
              <stop stopColor="#58e2ff" />
              <stop offset=".33" stopColor="#b7cdff" />
              <stop offset=".52" stopColor="#f6fdff" />
              <stop offset=".72" stopColor="#878afb" />
              <stop offset="1" stopColor="#d5adff" />
            </linearGradient>
            <marker
              id="bp-in"
              orient="auto"
              refX="8"
              refY="5"
              markerWidth="5"
              markerHeight="5"
              viewBox="0 0 10 10"
            >
              <path d="M0 0 10 5 0 10 2.5 5Z" fill="#77efff" />
            </marker>
            <marker
              id="bp-out"
              orient="auto"
              refX="8"
              refY="5"
              markerWidth="5"
              markerHeight="5"
              viewBox="0 0 10 10"
            >
              <path d="M0 0 10 5 0 10 2.5 5Z" fill="#ffbc47" />
            </marker>
          </defs>
          <g className="bp-forward" key={revision}>
            {flow.map((d, i) => (
              <g key={d}>
                <path d={d} stroke="#1d68ff" strokeWidth="5" opacity=".65" fill="none" />
                <path
                  d={d}
                  stroke="#6abaff"
                  strokeWidth="2.8"
                  fill="none"
                  markerEnd="url(#bp-in)"
                />
                <path
                  className="bp-signal"
                  style={{ animationDelay: `${[0.03, 0.48, 0.95, 0.03, 0.48][i]}s` }}
                  pathLength="100"
                  strokeDasharray="21 101"
                  d={d}
                  fill="none"
                  stroke="#fff"
                  strokeWidth="3"
                />
              </g>
            ))}
          </g>
          {boxes.map(({ x, y, name, value, horizontal: small }) => (
            <g key={name} transform={`translate(${x} ${y})`}>
              <rect
                className="bp-shell"
                x={small ? -64 : -51}
                y={small ? -23 : -44}
                width={small ? 128 : 102}
                height={small ? 46 : 88}
                rx="13"
                fill="url(#bp-case)"
                stroke="url(#bp-bevel)"
                strokeWidth="2"
              />
              <rect
                x={small ? -62 : -49}
                y={small ? -21 : -42}
                width={small ? 124 : 98}
                height={small ? 42 : 84}
                rx="11"
                fill="none"
                stroke="#d4f1ff"
                opacity=".37"
              />
              <rect
                x={small ? 0 : -47}
                y={small ? -20 : -3}
                width={small ? 60 : 94}
                height={small ? 40 : 43}
                rx="9"
                fill="url(#bp-glass)"
                stroke="#95deff"
                strokeWidth="1.2"
              />
              <text
                className="bp-label"
                textAnchor="middle"
                x={small ? -31 : 0}
                y={small ? 8 : -15}
              >
                {name}
              </text>
              <text className="bp-number" textAnchor="middle" x={small ? 30 : 0} y={small ? 9 : 29}>
                {show(value)}
              </text>
            </g>
          ))}
          <text x="697" y="163" textAnchor="middle" className="bp-target">
            {zh ? '目标 20' : 'Target 20'}
          </text>
          {reverse.slice(0, step).map(({ path, x, y }, i) => (
            <g key={i} className={`bp-return ${i + 1 === step ? 'bp-now' : ''}`}>
              <path
                d={path}
                fill="none"
                stroke="#ffc249"
                strokeWidth="3"
                markerEnd="url(#bp-out)"
                pathLength="100"
              />
              <g transform={`translate(${x} ${y})`}>
                <rect
                  x="-32"
                  y="-16"
                  width="64"
                  height="32"
                  rx="8"
                  fill="#482712"
                  stroke="#ffc952"
                  strokeWidth="1.4"
                />
                <text className="bp-gradient" y="7" textAnchor="middle">
                  {show(slopes[i]!)}
                </text>
              </g>
            </g>
          ))}
        </svg>
      </div>
      <div className="bp-caption" aria-live="polite">
        <div className="lesson-math-read bp-math">
          {equations[step]!.map((tex, i) => (
            <Formula key={i} tex={tex} />
          ))}
        </div>
        {explain[step]}
      </div>
      <div className="bp-track">
        <button
          type="button"
          className="is-main"
          aria-label={playing ? (zh ? '暂停' : 'Pause') : zh ? '播放步骤' : 'Play steps'}
          onClick={() => {
            if (step === 4) seek(0);
            play(!playing);
          }}
        >
          {playing ? (
            <Pause size={18} fill="currentColor" />
          ) : (
            <Play size={18} fill="currentColor" />
          )}
        </button>
        <button
          type="button"
          aria-label={zh ? '上一步' : 'Previous step'}
          disabled={!step}
          onClick={() => jump(step - 1)}
        >
          <SkipBack size={17} fill="currentColor" />
        </button>
        <div className="bp-ticks" role="group" aria-label={zh ? '计算步骤' : 'Calculation steps'}>
          {actions.map((action, i) => (
            <button
              type="button"
              key={action}
              aria-label={action}
              title={action}
              aria-pressed={step === i}
              data-past={i < step}
              onClick={() => jump(i)}
            >
              <span />
            </button>
          ))}
        </div>
        <button type="button" className="is-main bp-next" onClick={next}>
          {step === 4
            ? zh
              ? '回到前向计算'
              : 'Forward pass'
            : zh
              ? '往回退一格'
              : 'Go back one link'}
          <ArrowRight size={19} />
        </button>
      </div>
      <GradientInspector key={revision} locale={locale} w1={w1} w2={w2} index={step} />
      <div className="bp-weights">
        {(
          [
            ['w₁', w1, setW1],
            ['w₂', w2, setW2],
          ] as const
        ).map(([label, v, set], i) => (
          <label key={i}>
            <span>
              {label} = <b>{v.toFixed(1)}</b>
            </span>
            <input
              type="range"
              min="0"
              max="5"
              step=".5"
              aria-label={zh ? `权重 w${i + 1}` : `Weight w${i + 1}`}
              value={v}
              onChange={(e) => {
                play(false);
                set(Number(e.target.value));
              }}
            />
            <small>0 … 5</small>
          </label>
        ))}
      </div>
    </div>
  );
}

export default withReadyControls(BackpropGraph);
