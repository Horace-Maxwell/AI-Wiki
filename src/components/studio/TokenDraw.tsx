import { MathLine, probTex, numberTex as num } from './MathLine';
import { useState } from 'react';
import { Dice5 } from 'lucide-react';
import { choose } from '../../lib/tiny-gpt';
import { tokenIntervals } from '../../lib/training-examples';
import { pct } from './StudioSteps';

export default function TokenDraw({
  p,
  scores,
  temperature,
  vocab,
  zh,
  onPick,
}: {
  p: Float64Array;
  scores: Float64Array;
  temperature: number;
  vocab: string[];
  zh: boolean;
  onPick: (i: number) => void;
}) {
  const [draw, move] = useState(0.372);
  const intervals = tokenIntervals(p);
  const i = choose(p, draw);
  const focus = intervals[i]!;
  const m = Math.max(...scores);
  const denom =
    temperature > 0 ? scores.reduce((s, v) => s + Math.exp((v - m) / temperature), 0) : null;
  return (
    <div className="draw-station">
      <h3>{zh ? '随机采样怎么选中一个词？' : 'How does a random draw pick a word?'}</h3>
      <p>
        {zh
          ? '把 0 到 1 这段线分给每个词。一个词的概率越高，它分到的那段就越长。拖动指针，看看它落在哪一段。'
          : 'Split the interval from 0 to 1 between the words. Each gets a length equal to its probability. Move the pointer and see which word it lands on.'}
      </p>
      <div className="draw-range" aria-hidden="true">
        <div>
          {intervals.map((r) => (
            <i
              key={r.id}
              data-id={r.id % 3}
              data-pick={r.id === i}
              style={{ width: `${r.p * 100}%` }}
            >
              {r.p > 0.16 ? <span>{vocab[r.id]}</span> : null}
            </i>
          ))}
        </div>
        <b style={{ left: `${100 * draw}%` }} />
      </div>
      <label>
        <span>
          {zh ? '取值' : 'Draw'} <strong>{draw.toFixed(3)}</strong>
        </span>
        <input
          type="range"
          aria-label={zh ? '取值' : 'Draw'}
          min={0}
          max={0.999}
          step={0.001}
          value={draw}
          onChange={(e) => move(+e.currentTarget.value)}
        />
      </label>
      <p aria-live="polite" className="draw-choice">
        <b>{vocab[i]}</b> · {pct(focus.p)}
        <br />
        {zh ? '区间约为' : 'Interval ≈'} [{focus.start.toFixed(4)}, {focus.end.toFixed(4)})
      </p>
      <details className="draw-equation">
        <summary>
          {zh ? '温度怎么改变这一段的长度？' : 'How does temperature change this interval?'}
        </summary>
        {denom !== null ? (
          <>
            <small>
              {zh
                ? 'z 是分数，m 是最高分，T 是温度。分子只取指针指向的词，分母要算上整个词表。'
                : 'z is a score, m the highest score and T the temperature. The numerator uses the selected token. The denominator uses the full vocabulary.'}
            </small>
            <MathLine
              zh={zh}
              label={zh ? '所选区间长度' : 'Selected interval length'}
              compact
              rule={String.raw`p_i=\dfrac{e^{(z_i-m)/T}}{\sum_j e^{(z_j-m)/T}}`}
              value={String.raw`\dfrac{e^{${num(scores[i]! - m, 5, true)}/${temperature}}}{${num(denom, 5)}}\approx ${probTex(focus.p, 6)}`}
            />
          </>
        ) : (
          <>
            <small>
              {zh
                ? '零温度在这里是单独一条规则。选分数最高的词。打平时按词元编号取第一个。'
                : 'Zero has its own rule. Take the highest score and break ties by the smallest token ID.'}
            </small>
            <MathLine
              zh={zh}
              label={zh ? '贪心选择' : 'Greedy choice'}
              compact
              rule={String.raw`i=\min\arg\max_j z_j`}
              value={String.raw`i=${i},\quad p_i=1`}
            />
          </>
        )}
      </details>
      <div className="studio-row">
        <button
          type="button"
          className="studio-button"
          onClick={() => move(Math.floor(Math.random() * 1000) / 1000)}
        >
          <Dice5 size={19} />
          {zh ? '再抽一次' : 'New draw'}
        </button>
        <button type="button" className="studio-button main" onClick={() => onPick(i)}>
          {zh ? '写下' : 'Append'} “{vocab[i]}”
        </button>
      </div>
      <small>
        {zh
          ? '色条按词元编号排列，概率表按概率排序。指针步长 0.001。右端点不包含在区间里。极短的区间可在概率表里直接点选。'
          : 'The strip uses token ID order. The table ranks by probability. The pointer moves in increments of 0.001 and the right endpoint is excluded. Choose tiny intervals directly from the table.'}
      </small>
    </div>
  );
}
