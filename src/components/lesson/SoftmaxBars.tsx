import { useState } from 'react';
import { softmax } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Slider, percent } from './kit';

/** Scores → exp → shares. With `temperature`, the scores are divided first. */
export default function SoftmaxBars({
  locale,
  names,
  temperature = false,
}: {
  locale: Locale;
  names?: string[];
  temperature?: boolean;
}) {
  const zh = locale === 'zh';
  const start = [2, 1, 0];
  const [scores, setScores] = useState(start);
  const [heat, setHeat] = useState(1);
  const label = names ?? (zh ? ['柠檬水', '可乐', '茶'] : ['Lemonade', 'Cola', 'Tea']);
  const shares = softmax(scores, heat);
  return (
    <div className="knob">
      {temperature && (
        <Slider
          name={zh ? '温度' : 'Temperature'}
          value={heat}
          min={0.2}
          max={3}
          step={0.1}
          onChange={setHeat}
        />
      )}
      <table className="compact-cards">
        <thead>
          <tr>
            <th>{zh ? '选项' : 'Option'}</th>
            <th>{zh ? '得分' : 'Score'}</th>
            <th>
              {temperature
                ? zh
                  ? 'exp(得分 ÷ 温度)'
                  : 'exp(score ÷ temperature)'
                : zh
                  ? 'exp(得分)'
                  : 'exp(score)'}
            </th>
            <th>{zh ? '占比' : 'Share'}</th>
          </tr>
        </thead>
        <tbody>
          {label.map((name, i) => (
            <tr key={name}>
              <td>{name}</td>
              <td data-key={zh ? '得分' : 'Score'}>{show(scores[i]!)}</td>
              <td
                data-key={
                  temperature
                    ? zh
                      ? 'exp(得分 ÷ 温度)'
                      : 'exp(score ÷ temperature)'
                    : zh
                      ? 'exp(得分)'
                      : 'exp(score)'
                }
              >
                {show(Math.exp(scores[i]! / heat), 3)}
              </td>
              <td data-key={zh ? '占比' : 'Share'}>
                <span className="knob-share">
                  <i style={{ width: percent(shares[i]!), background: 'var(--blue)' }} />
                </span>
                <b>{show(shares[i]!, 3)}</b>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {label.map((name, i) => (
        <Slider
          key={name}
          name={`${name}${zh ? '的得分' : ' score'}`}
          value={scores[i]!}
          min={-3}
          max={5}
          step={0.5}
          onChange={(v) => setScores(scores.map((s, j) => (i === j ? v : s)))}
        />
      ))}
      <div className="pycell-bar">
        <button
          type="button"
          onClick={() => {
            setScores(start);
            setHeat(1);
          }}
        >
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}
