import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { xorNet } from '../../lib/lesson-nets';
import type { Locale } from '../../lib/types';
import XorCircuit from './XorCircuit';
import Playback from './Playback';
import { Choice } from './kit';

const rows = Array.from({ length: 4 }, (_, n) => {
  const a = n >> 1,
    b = n & 1;
  return { a, b, ...xorNet(a, b) };
});

function XorNet({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [input, set] = useState(2);
  const [at, seek] = useState(0);
  const [revision, stop] = useState(0);
  const { a, b, h1, h2, out } = rows[input]!;
  const choose = (v: number) => {
    set(v);
    stop((r) => r + 1);
  };
  const titles = zh
    ? ['试试两个开关', '数一数', '找出例外', '减去多余的亮度', '检查四种情况']
    : [
        'Flip either switch',
        'Count the ones',
        'Spot the exception',
        'Cancel the double',
        'Check every case',
      ];
  const captions = zh
    ? [
        `按一下开关 A 或 B，灯就会换个状态。现在 A 是 ${a}，B 是 ${b}，灯${out ? '亮' : '灭'}。能猜出它的规则吗？`,
        `两条输入线的权重都是 1。h₁ 把两数相加，负数才会被 ReLU 截成 0。这次有 ${h1} 个开关打开。`,
        `h₂ 在相同的和上减去 1。ReLU 把小于 0 的结果变成 0。只有 A 和 B 都打开时，h₂ 才是 1。现在它是 ${h2}。`,
        `输出层保留 h₁，再减去两倍的 h₂。这里得到 ${h1} − ${2 * h2} = ${out}。${h2 ? '两个开关同时打开，2 被完全抵消。' : '试试把两个开关都打开，观察第二个神经元。'}`,
        '逐行试试表里的四组输入。对角的两个正例与两个负例各自连成一条线段，它们在正中央相交，所以用一条直线分不开。',
      ]
    : [
        `Flip A or B and the light changes. A is ${a} and B is ${b}. The lamp is ${out ? 'on' : 'off'}. Can you predict what will happen if you flip both?`,
        `Each input has weight 1. The first unit adds the inputs. ReLU keeps positive numbers and clips negatives to 0. Here h₁ counts ${h1} ${h1 === 1 ? 'switch' : 'switches'} turned on.`,
        `The second unit subtracts 1 from the same sum before ReLU. It can only fire if both switches are on. Here h₂ is ${h2}.`,
        `The last layer keeps h₁ and subtracts twice h₂. We get ${h1} − ${2 * h2} = ${out}. ${h2 ? 'The second unit exactly cancels the double count.' : 'Switch both on and watch the second unit.'}`,
        'Try all four input pairs. In the input square, joining the two on cases and joining the two off cases gives two diagonals. They meet at the centre, so no straight boundary can separate them.',
      ];
  return (
    <div className="knob xor-demo">
      <div className="xor-layout">
        <div className="xor-main">
          <XorCircuit
            a={a}
            b={b}
            locale={locale}
            step={at}
            flip={(i) => choose(input ^ (i ? 1 : 2))}
          />
          <Choice
            name={zh ? '两个开关' : 'Two switches'}
            options={rows.map(({ a, b }, i) => [i, `${a}${zh ? '，' : ', '}${b}`])}
            value={input}
            onChange={choose}
          />
        </div>
        <div className="xor-aside">
          <div className="xor-lines">
            <span data-spot={at === 1}>
              <Formula tex={String.raw`h_1=\operatorname{ReLU}(${a}+${b})`} /> = <b>{h1}</b>
            </span>
            <span data-spot={at === 2}>
              <Formula tex={String.raw`h_2=\operatorname{ReLU}(${a}+${b}-1)`} /> = <b>{h2}</b>
            </span>
            <span data-spot={at === 3}>
              <Formula tex={String.raw`o=${h1}-2\cdot${h2}`} /> = <b>{out}</b>
            </span>
          </div>
          <table className="xor-table" aria-label={zh ? '异或真值表' : 'XOR truth table'}>
            <thead>
              <tr>
                {['A', 'B', 'h₁', 'h₂', zh ? '输出' : 'Out'].map((v) => (
                  <th key={v} scope="col">
                    {v}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(({ a, b, h1, h2, out }, i) => (
                <tr key={i} data-current={input === i} onClick={() => choose(i)}>
                  <td>
                    <button
                      type="button"
                      aria-pressed={input === i}
                      aria-label={`A = ${a}, B = ${b}`}
                      onClick={(e) => {
                        e.stopPropagation();
                        choose(i);
                      }}
                    >
                      {a}
                    </button>
                  </td>
                  <td>{b}</td>
                  <td>{h1}</td>
                  <td>{h2}</td>
                  <td>{out}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <div className="xor-steps" aria-live="polite">
        <span>
          <i>{at + 1}</i>
          {titles[at]}
        </span>
        <div>{captions[at]}</div>
      </div>
      <Playback
        locale={locale}
        at={at}
        seek={seek}
        last={4}
        revision={revision}
        names={titles}
        delay={7200}
      />
      <details className="xor-check">
        <summary>{zh ? '为什么画一条直线做不到？' : 'Why can’t one line do this?'}</summary>
        <div>
          <svg viewBox="0 0 250 200" aria-hidden>
            <path
              d="M45 20V170H195V20Z"
              stroke="#7a93c1"
              strokeWidth="1.5"
              strokeDasharray="5 4"
              fill="#0b2346"
            />
            <path d="M45 170L195 20" stroke="#b69aff" strokeWidth="3.5" />
            <path d="M45 20L195 170" stroke="#ffe295" strokeWidth="3.5" />
            {rows.map(({ a, b, out }, i) => (
              <g key={i} transform={`translate(${45 + a * 150} ${170 - b * 150})`}>
                <ellipse
                  rx={13}
                  ry={13}
                  strokeWidth="2"
                  fill={out ? '#ffbb38' : '#a18fff'}
                  stroke={input === i ? '#fff' : 'transparent'}
                />
                <text textAnchor="middle" y={6}>
                  {out}
                </text>
              </g>
            ))}
            <ellipse cx={120} cy={95} rx={4.5} ry={4.5} fill="white" />
            <text x="215" y="176">
              A
            </text>
            <text x="13" y="25">
              B
            </text>
          </svg>
          <p>
            {zh
              ? '如果把输出 1 的两个角放在一条直线的同一侧，它们的中点也得在那一侧。输出 0 的两个角同理。可两个中点都是 (0.5, 0.5)，没法落在相反的两侧。中间层让我们改用 h₁ 和 h₂ 这两个数。'
              : 'A straight boundary that puts both 1s on one side must put their midpoint there too. The same applies to the two 0s. Both midpoints are (0.5, 0.5), so they cannot be on opposite sides. The hidden layer gives us two different coordinates, h₁ and h₂.'}
          </p>
        </div>
      </details>
    </div>
  );
}

export default withReadyControls(XorNet);
