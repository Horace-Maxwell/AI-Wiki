import { useMemo, useState } from 'react';
import { dot, show, type Pair } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, Slider, percent } from './kit';
import { useMini } from './useMini';

const WORDS = ['cat', 'dog', 'car'];
const ASK = [' two', ' can', ' before', ' smaller', ' network', ' error'];

/** Three toy words on a plane, then real neighbours from the small model. */
export default function EmbeddingMap({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const { model } = useMini();
  const [places, setPlaces] = useState<Pair[]>([
    [4, 1],
    [4, 2],
    [1, 5],
  ]);
  const [held, setHeld] = useState(0);
  const [ask, setAsk] = useState(ASK[0]!);
  const near = useMemo(() => model?.neighbours(ask, 5) ?? [], [model, ask]);
  return (
    <div className="knob">
      <div className="knob-narrow">
        <Plot
          even
          x={[0, 6]}
          y={[0, 6]}
          xTicks={[0, 1, 2, 3, 4, 5, 6]}
          yTicks={[0, 1, 2, 3, 4, 5, 6]}
          xLabel={zh ? '第一个数' : 'first number'}
          yLabel={zh ? '第二个数' : 'second number'}
          label={WORDS.map((w, i) => `${w} [${places[i]!.join(', ')}]`).join('; ')}
        >
          {(X, Y) =>
            places.map((p, i) => (
              <g key={i}>
                <path
                  d={`M${X(0)} ${Y(0)}L${X(p[0])} ${Y(p[1])}`}
                  className={i === held ? 'knob-line' : 'knob-guide'}
                />
                <circle cx={X(p[0])} cy={Y(p[1])} r="7" />
                <text x={X(p[0]) + 12} y={Y(p[1]) + 5} className="knob-value">
                  {WORDS[i]}
                </text>
              </g>
            ))
          }
        </Plot>
      </div>
      <Choice
        name={zh ? '移动哪个词' : 'Word to move'}
        options={WORDS.map((w, i) => [i, w] as const)}
        value={held}
        onChange={setHeld}
      />
      {([0, 1] as const).map((k) => (
        <Slider
          key={k}
          name={`${WORDS[held]} ${k ? (zh ? '的第二个数' : 'second number') : zh ? '的第一个数' : 'first number'}`}
          value={places[held]![k]}
          min={0}
          max={5}
          step={1}
          onChange={(v) =>
            setPlaces(
              places.map((p, i) =>
                i === held ? (k ? ([p[0], v] as Pair) : ([v, p[1]] as Pair)) : p,
              ),
            )
          }
        />
      ))}
      <p className="knob-score">
        {[
          [0, 1],
          [0, 2],
          [1, 2],
        ].map(([a, b]) => (
          <span key={`${a}${b}`} className="knob-line-break">
            {WORDS[a!]} · {WORDS[b!]}: {places[a!]![0]} × {places[b!]![0]} + {places[a!]![1]} ×{' '}
            {places[b!]![1]} = <b>{show(dot(places[a!]!, places[b!]!))}</b>
          </span>
        ))}
      </p>
      <p>
        <b>
          {zh
            ? '本站小模型学到的表：每个 token 有 96 个数。选一个词，看谁离它最近。'
            : 'The table this site’s small model learned: 96 numbers per token. Choose a word to see its neighbours.'}
        </b>
      </p>
      <Choice
        name={zh ? '选一个词' : 'Choose a word'}
        options={ASK.map((w) => [w, w.trim()] as const)}
        value={ask}
        onChange={setAsk}
      />
      <table>
        <tbody>
          {near.map((n) => (
            <tr key={n.id}>
              <td>
                <code>{model!.token(n.id).trim()}</code>
              </td>
              <td>
                <span className="knob-share">
                  <i style={{ width: percent(n.close), background: 'var(--blue)' }} />
                </span>
                {show(n.close)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="is-muted">
        {model
          ? zh
            ? '1 表示方向完全相同，0 表示成直角。'
            : '1 means exactly the same direction, 0 means a right angle.'
          : zh
            ? '正在下载小模型……'
            : 'Downloading the small model…'}
      </p>
    </div>
  );
}
