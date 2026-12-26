import { useState } from 'react';
import { countPairs } from '../../lib/training-examples';
import type { TrainingLens } from './training-lens';
import type { Data } from '../../lib/tiny-gpt';

/** Counts endpoints as a quick data audit, even on edited user corpora. */
export default function DataPairs({
  data,
  zh,
  selection,
}: {
  data: Data;
  zh: boolean;
  selection?: TrainingLens;
}) {
  const [selected, select] = useState(0);
  const lines = [...data.train, ...data.test];
  const i = Math.min(lines.length - 1, selection?.which ?? selected);
  const line = lines[i]!;
  const first = line[1]!,
    answer = line.at(-2)!;
  const counts = countPairs(data, first, answer);
  const unique = [...new Set(lines.filter((r) => r[1] === first).map((r) => r.at(-2)!))];
  return (
    <div className="pair-study">
      <div className="pair-controls">
        <h3>{zh ? '第一个词能猜中结尾吗？' : 'Can the first word give away the ending?'}</h3>
        <label>
          {zh ? '选一句' : 'Choose a line'}
          <select
            value={i}
            onChange={(e) =>
              selection ? selection.setWhich(+e.target.value) : select(+e.target.value)
            }
          >
            {lines.map((tokens, j) => (
              <option key={j} value={j}>
                {j < data.train.length ? (zh ? '训练' : 'Train') : zh ? '验证' : 'Held out'}{' '}
                {j < data.train.length ? j + 1 : j + 1 - data.train.length} ·{' '}
                {data.vocab[tokens[1]!]} … {data.vocab[tokens.at(-2)!]}
              </option>
            ))}
          </select>
        </label>
        <div className="pair-example">
          {line.slice(1, -1).map((id, k) => (
            <span key={k}>{data.vocab[id]}</span>
          ))}
        </div>
      </div>
      <div>
        <div className="pair-tally">
          <b>{data.vocab[first]} →</b>
          <b>{zh ? '训练' : 'Train'}</b>
          <b>{zh ? '验证' : 'Held out'}</b>
        </div>
        {unique.map((id) => {
          const { train, held } = countPairs(data, first, id);
          return (
            <div key={id} data-current={id === answer} className="pair-tally">
              <span>{data.vocab[id]}</span>
              {[train, held].map((n, j) => (
                <span key={j}>
                  <i
                    aria-hidden
                    style={{ width: `${(n / (j ? data.test.length : data.train.length)) * 100}%` }}
                  />
                  {n}
                </span>
              ))}
            </div>
          );
        })}
        <p>
          {zh
            ? `「${data.vocab[first]} … ${data.vocab[answer]}」在训练集里出现 ${counts.train} 次，验证集里出现 ${counts.held} 次。这里按整句计数，中间的词都忽略了。`
            : `“${data.vocab[first]} … ${data.vocab[answer]}” occurs ${counts.train} time${counts.train === 1 ? '' : 's'} in training and ${counts.held} in the held-out set. We count lines and ignore the words in between.`}
        </p>
      </div>
    </div>
  );
}
