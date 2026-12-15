import { useState } from 'react';
import { mix } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import { softmax } from '../../lib/lesson-nets';
import type { Locale } from '../../lib/types';
import { Slider } from './kit';

const WORDS = ['cat', 'sat', 'because'];
const VALUES = [
  [1, 0],
  [0, 1],
  [1, 1],
];

/** "it" looks back at three words: scores → shares → one blended list. */
export default function AttentionMix({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [scores, setScores] = useState([2, 1, 0]);
  const weights = softmax(scores);
  const out = mix(weights, VALUES);
  return (
    <div className="knob">
      <svg
        viewBox="0 0 560 190"
        role="img"
        aria-label={WORDS.map((w, i) => `it → ${w} ${show(weights[i]!, 3)}`).join(', ')}
      >
        {WORDS.map((w, i) => {
          const x = 80 + i * 130;
          return (
            <g key={w}>
              <path
                d={`M480 140C480 ${30 + i * 18} ${x} ${30 + i * 18} ${x} 140`}
                className="knob-look"
                strokeWidth={(1 + weights[i]! * 14).toFixed(1)}
              />
              <text x={x} y="170" textAnchor="middle" className="knob-value">
                {w}
              </text>
            </g>
          );
        })}
        <text x="480" y="170" textAnchor="middle" className="knob-value">
          it
        </text>
      </svg>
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
            <tr key={w}>
              <td>{w}</td>
              <td>{show(scores[i]!)}</td>
              <td>{show(weights[i]!, 3)}</td>
              <td>[{VALUES[i]!.join(', ')}]</td>
            </tr>
          ))}
        </tbody>
      </table>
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
      <p className="knob-score">
        {[0, 1].map((k) => (
          <span key={k} className="knob-line-break">
            {k ? (zh ? '第二个数' : 'Second number') : zh ? '第一个数' : 'First number'} ={' '}
            {WORDS.map((_, i) => `${show(weights[i]!, 3)} × ${VALUES[i]![k]}`).join(' + ')} ={' '}
            <b>{show(out[k]!, 3)}</b>
          </span>
        ))}
      </p>
    </div>
  );
}
