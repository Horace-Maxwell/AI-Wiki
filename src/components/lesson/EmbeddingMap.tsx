import { withReadyControls } from '../withReadyControls';
import { useMemo, useState } from 'react';
import Formula from './Formula';
import { dot, show, type Pair } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Plot, Slider, percent } from './kit';
import { useMini } from './useMini';
import './learning-traces.css';
import CoordinatePairs from './CoordinatePairs';

const WORDS = ['cat', 'dog', 'car'];
const ASK = [' two', ' can', ' before', ' smaller', ' network', ' error'];

/** Three toy words on a plane, then real neighbours from the small model. */
function EmbeddingMap({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const { model, failed } = useMini();
  const [places, setPlaces] = useState<Pair[]>([
    [4, 1],
    [4, 2],
    [1, 5],
  ]);
  const [held, setHeld] = useState(0);
  const [compare, select] = useState(0);
  const [ask, setAsk] = useState(ASK[0]!);
  const [mode, scoring] = useState<'dot' | 'cos'>('dot');
  const similarity = (a: Pair, b: Pair) => {
    const length = Math.hypot(...a) * Math.hypot(...b);
    return length ? dot(a, b) / length : undefined;
  };
  const near = useMemo(() => model?.neighbours(ask, 5) ?? [], [model, ask]);
  return (
    <div className="knob embed-demo">
      <div className="embed-split">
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
                <g key={i} data-held={held === i}>
                  <path
                    d={`M${X(0)} ${Y(0)}L${X(p[0])} ${Y(p[1])}`}
                    className={i === held ? 'knob-line' : 'knob-guide'}
                  />
                  <circle cx={X(p[0])} cy={Y(p[1])} r="7" />
                  {places.findIndex(([x, y]) => p[0] === x && p[1] === y) === i && (
                    <text
                      x={X(p[0]) + (p[0] > 3 ? -14 : 14)}
                      textAnchor={p[0] > 3 ? 'end' : 'start'}
                      y={Y(p[1]) - 10}
                      className="knob-value"
                    >
                      {WORDS.filter(
                        (_, n) => places[n]![0] === p[0] && places[n]![1] === p[1],
                      ).join(' + ')}
                    </text>
                  )}
                </g>
              ))
            }
          </Plot>
        </div>
        <div className="embed-controls">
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
          <Choice
            name={zh ? '比较方式' : 'Compare by'}
            value={mode}
            onChange={scoring}
            options={[
              ['dot', zh ? '点积' : 'Dot product'],
              ['cos', zh ? '余弦相似度' : 'Cosine'],
            ]}
          />
          <p className="knob-score" aria-live="polite">
            {[
              [0, 1],
              [0, 2],
              [1, 2],
            ].map(([a, b]) => (
              <span key={`${a}${b}`} className="knob-line-break">
                {WORDS[a!]} · {WORDS[b!]}{' '}
                {mode === 'dot' ? (
                  <>
                    <Formula
                      tex={String.raw`${places[a!]![0]}\cdot${places[b!]![0]}+${places[a!]![1]}\cdot${places[b!]![1]}`}
                    />{' '}
                    = <b>{show(dot(places[a!]!, places[b!]!))}</b>
                  </>
                ) : (
                  <b>
                    {similarity(places[a!]!, places[b!]!) === undefined ? (
                      zh ? (
                        '零向量，方向未定义'
                      ) : (
                        'Undefined for a zero vector'
                      )
                    ) : (
                      <Formula
                        tex={String.raw`\frac{${dot(places[a!]!, places[b!]!)}}{\sqrt{${dot(places[a!]!, places[a!]!)}}\sqrt{${dot(places[b!]!, places[b!]!)}}}\approx${similarity(places[a!]!, places[b!]!)!.toFixed(3)}`}
                      />
                    )}
                  </b>
                )}
              </span>
            ))}
          </p>
          <p className="knob-note">
            {mode === 'dot'
              ? zh
                ? '点积会受向量长度影响。把 dog 的两个坐标都减半，再比较。'
                : 'Length matters to the dot product. Move dog from [4, 2] to [2, 1].'
              : zh
                ? '把点积除以两条向量长度的乘积。只要方向不变，长度减半也不会改变余弦值。'
                : 'Divide the dot product by the product of both lengths. Halving a nonzero vector leaves its direction and cosine unchanged.'}
          </p>
          <button
            type="button"
            onClick={() => {
              setPlaces([
                [4, 1],
                [4, 2],
                [1, 5],
              ]);
              setHeld(0);
              scoring('dot');
            }}
          >
            {zh ? '还原坐标' : 'Reset coordinates'}
          </button>
        </div>
      </div>
      <p>
        <b>
          {zh
            ? '再看本站小模型为每个 token 学到的 96 个数。选一个词，用余弦相似度找邻居。'
            : 'Now try the 96 numbers learned for each token by this site’s model. Choose a word to see its nearest neighbours by cosine.'}
        </b>
      </p>
      <Choice
        name={zh ? '选一个词' : 'Choose a word'}
        options={ASK.map((w) => [w, w.trim()] as const)}
        value={ask}
        onChange={(w) => {
          setAsk(w);
          select(0);
        }}
      />
      <table className="nearby-words">
        <tbody>
          {near.map((n, j) => (
            <tr key={n.id}>
              <td>
                <button type="button" onClick={() => select(j)} aria-pressed={j === compare}>
                  {model!.token(n.id).replaceAll(' ', '_')}
                </button>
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
      {model && near[compare] && (
        <CoordinatePairs locale={locale} model={model} left={ask} right={near[compare]!.id} />
      )}
      <p className="is-muted">
        {failed
          ? zh
            ? '小模型加载失败。上面的三个例子仍可操作。'
            : 'The model could not load. The three examples above still work.'
          : model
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

export default withReadyControls(EmbeddingMap);
