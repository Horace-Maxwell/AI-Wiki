import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texProbability } from './Formula';
import { mix } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import { softmax } from '../../lib/lesson-nets';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';
import { probabilityLabel as p } from '../../lib/sampling-strip';
import './mix-lab.css';

const WORDS = ['cat', 'sat', 'because'];
const VALUES = [
  [1, 0],
  [0, 1],
  [1, 1],
];

/** "it" looks back at three words: scores → shares → one blended list. */
function AttentionMix({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [scores, setScores] = useState([2, 1, 0]);
  const weights = softmax(scores);
  const [mute, zero] = useState(-1);
  const values = VALUES.map((v, i) => (i === mute ? [0, 0] : v));
  const out = mix(weights, values);
  const prior = mix(weights, VALUES);
  return (
    <div className="knob mix-lab">
      <div className="mix-top">
        <svg
          viewBox="0 0 590 176"
          role="img"
          aria-label={WORDS.map((w, i) => `it → ${w} ${p(weights[i]!)}`).join(', ')}
        >
          <defs>
            {['#2eddff', '#aa99ff', '#ffbf45'].map((v, i) => (
              <linearGradient key={i} id={`mix-${i}`} x2=".9" y2=".2">
                <stop stopColor={v} />
                <stop offset="1" stopColor={v} stopOpacity=".55" />
              </linearGradient>
            ))}
          </defs>
          {WORDS.map((w, i) => {
            const x = 70 + 145 * i;
            const y = 29 + i * 25;
            const d = `M${x} 129V${y + 20}Q${x} ${y} ${x + 20} ${y}H${464 + 13 * i}Q${510 + 13 * i} ${y} ${510 + 13 * i} ${y + 35}V125`;
            return (
              <g key={w}>
                <path
                  d={d}
                  stroke={`url(#mix-${i})`}
                  strokeWidth={(1 + weights[i]! * 15).toFixed(1)}
                  className="mix-arc"
                  strokeLinecap="round"
                  fill="none"
                />
                <path
                  key={scores.join()}
                  d={d}
                  className="mix-pulse"
                  strokeWidth={2 + weights[i]! * 7}
                  strokeDasharray="4 110"
                  pathLength="100"
                  strokeLinecap="round"
                  fill="none"
                  stroke="#fff"
                />
                <rect
                  x={x - 42}
                  y={y - 17}
                  width="84"
                  height="32"
                  rx="11"
                  fill="#13284d"
                  stroke={`url(#mix-${i})`}
                />
                <text x={x} y={y + 6} className="mix-share" textAnchor="middle">
                  {weights[i]! < 0.0005
                    ? '<0.1'
                    : weights[i]! > 0.9995
                      ? '>99.9'
                      : show(weights[i]! * 100, 1)}
                  %
                </text>
                <rect
                  x={x - 59}
                  y="125"
                  width="118"
                  height="44"
                  rx="12"
                  fill="#13284d"
                  stroke={`url(#mix-${i})`}
                  strokeWidth="1.8"
                />
                <text x={x} y="154" textAnchor="middle" className="mix-word">
                  {w}
                </text>
              </g>
            );
          })}
          <rect
            x="467"
            y="125"
            width="113"
            height="44"
            rx="13"
            stroke="#80dfff"
            fill="#1456c8"
            strokeWidth="2"
          />
          <text x="523" y="154" textAnchor="middle" className="mix-word">
            it
          </text>
        </svg>
        <div className="mix-summary">
          <strong>{zh ? '混合结果' : 'Blended value'}</strong>
          <output>[{out.map(p).join(', ')}]</output>
          {[0, 1].map((k) => (
            <div className="mix-sum" key={k} aria-hidden="true">
              {values.map((v, j) => (
                <span key={j} style={{ width: `${100 * weights[j]! * v[k]!}%` }} />
              ))}
            </div>
          ))}
          <div className="pycell-bar">
            <button onClick={() => setScores([1, 1, 1])} type="button">
              {zh ? '同分' : 'Tie scores'}
            </button>
            <button
              onClick={() => {
                setScores([2, 1, 0]);
                zero(-1);
              }}
              type="button"
            >
              {zh ? '重置' : 'Reset'}
            </button>
          </div>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>{zh ? '看哪个词' : 'Looks at'}</th>
            <th>{zh ? '得分' : 'Score'}</th>
            <th>{zh ? '权重（占比）' : 'Weight (share)'}</th>
            <th>{zh ? '这个词给出的数' : 'What it gives'}</th>
          </tr>
        </thead>
        <tbody>
          {WORDS.map((w, i) => (
            <tr key={w} data-removed={mute === i}>
              <td>{w}</td>
              <td>{show(scores[i]!)}</td>
              <td>{p(weights[i]!)}</td>
              <td>
                <button
                  type="button"
                  aria-pressed={mute === i}
                  onClick={() => zero(mute === i ? -1 : i)}
                  aria-label={(zh ? '把值设为零 · ' : 'Zero value for ') + w}
                >
                  [{values[i]!.join(', ')}]
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="mix-sliders">
        {WORDS.map((w, i) => (
          <Slider
            key={w}
            name={zh ? `${w} 的得分` : `Score for ${w}`}
            value={scores[i]!}
            min={-3}
            max={5}
            step={0.5}
            onChange={(v) => setScores(scores.map((s, j) => (i === j ? v : s)))}
          />
        ))}
      </div>
      <p className="knob-score">
        {[0, 1].map((k) => (
          <span key={k} className="knob-line-break">
            {k ? (zh ? '第二个数' : 'Second number') : zh ? '第一个数' : 'First number'} ={' '}
            {WORDS.map((_, i) => (
              <Formula
                key={i}
                tex={String.raw`${i > 0 ? '+' : ''}(${texProbability(weights[i]!)})\cdot${values[i]![k]}`}
              />
            ))}{' '}
            ≈ <b>{p(out[k]!)}</b>
          </span>
        ))}
      </p>
      <div className="mix-change">
        <span>{zh ? '只改值，权重会变吗？' : 'Does changing a value change its weight?'}</span>
        {mute < 0 ? (
          <div>
            {zh
              ? '点表中任意一对数，把它换成 [0, 0]。再点一次恢复。'
              : 'Click a pair in the table to replace it with [0, 0]. Click it again to restore it.'}
          </div>
        ) : (
          <>
            <div>
              {zh ? '保持得分不变。把' : 'Keep scores fixed. Set'} <b>{WORDS[mute]}</b>{' '}
              {zh ? '的值换成 [0, 0]，它的权重仍为' : 'to [0, 0]. Its weight stays at'}{' '}
              <b>{p(weights[mute]!)}</b>.
            </div>
            <div>
              [{prior.map(p).join(', ')}] → <b>[{out.map(p).join(', ')}]</b>
            </div>
            <button type="button" onClick={() => zero(-1)}>
              {zh ? '恢复所有值' : 'Restore values'}
            </button>
          </>
        )}
      </div>
    </div>
  );
}

export default withReadyControls(AttentionMix);
