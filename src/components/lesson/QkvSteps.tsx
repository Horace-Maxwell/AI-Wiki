import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texProbability, texRounded as num } from './Formula';
import { RotateCcw } from 'lucide-react';
import { attend, qkv } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import { probabilityLabel as p } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import Playback from './Playback';
import AttentionRoad, { vec, words } from './AttentionRoad';

const matrices = ['Wq', 'Wk', 'Wv'] as const;

/** Full path plus a reversible calculation. A perturbation changes only
 * the chosen matrix. Both original token rows stay fixed. */
function QkvSteps({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [reader, ask] = useState(1);
  const [picked, pick] = useState(1);
  const [step, seek] = useState(0);
  const [scale, normalize] = useState(true);
  const [weights, set] = useState(qkv);
  const [key, project] = useState<(typeof matrices)[number]>('Wq');
  const [cell, select] = useState(3);
  const [revision, stop] = useState(0);
  const pause = () => stop((n) => n + 1);
  const calc = attend(reader, weights, scale);
  const { q, k, v, scores, scaled, out, weights: shares } = calc;
  const mat = weights[key];
  const i = cell >> 1,
    j = cell % 2;
  const token = key === 'Wq' ? reader : picked;
  const x = qkv.x[token]!;
  const output = key === 'Wq' ? q : key === 'Wk' ? k[token]! : v[token]!;
  const change = (n: number) => {
    pause();
    set({ ...weights, [key]: mat.map((r, m) => r.map((w, d) => (i === m && j === d ? n : w))) });
  };
  const reset = () => {
    pause();
    seek(0);
    set(qkv);
    normalize(true);
    ask(1);
    pick(1);
    project('Wq');
    select(3);
  };
  const names = zh
    ? ['输入', '投影', '点积', '缩放', '权重', '加权求和']
    : ['Inputs', 'Project', 'Dot product', 'Scale', 'Softmax', 'Mix values'];
  const terms = v.map((row, i) => row.map((n) => n * shares[i]!));
  const notes = zh
    ? [
        '从左边选一个提问的词。两条路分别通往 the 和 cat。这一课允许看所有位置。比较金色的两份权重。',
        '同一行输入乘三张不同的表，得到问题、键和值。打开下方的矩阵，可以逐个核算。',
        '拿问题和每把键做点积。下方可以选一条路，检查两次乘法和一次加法。',
        scale
          ? '问题和键各有两维。把点积除以 √2，观察两个分数的差距。'
          : '你关掉了缩放。现在点积直接进入 softmax。',
        '先对两个分数分别取指数，再各自除以总和。两项权重加起来是 1。',
        '每条路把权重乘到自己的值上。最后把同一列的两项相加。保留全精度计算，显示时再舍入。',
      ]
    : [
        'Choose a token to ask a question. The two paths lead to “the” and “cat”. Both are visible here. Compare their gold shares.',
        'Multiply each input row by three different tables to get a query, a key and a value. Open the matrices below to check the products.',
        'Take a dot product with each key. Choose a path to see the two multiplications and the addition that make one score.',
        scale
          ? 'Query and key have two coordinates. Divide both scores by √2. How does that change the gap between them?'
          : 'Scaling is off. The raw dot products now go straight into softmax.',
        'Exponentiate both scores, then divide each result by their sum. The two shares add up to one.',
        'Multiply each value by its share, then add matching coordinates. Only the displayed numbers are rounded.',
      ];
  const pair = (values: readonly number[]) => '[' + values.map((v) => num(v)).join(', ') + ']';
  const exponent = (i: number) =>
    scale ? String.raw`\frac{${scores[i]}}{\sqrt2}` : String(scores[i]);
  const equation = [
    qkv.x.map((row, r) => String.raw`x_{\mathrm{${words[r]}}}=${pair(row)}`),
    [
      `q_{${reader}}=${pair(q)}`,
      `k_{${picked}}=${pair(k[picked]!)}`,
      `v_{${picked}}=${pair(v[picked]!)}`,
    ],
    [String.raw`${pair(q)}\cdot${pair(k[picked]!)}=${scores[picked]}`],
    [
      scale
        ? String.raw`\dfrac{${scores[picked]}}{\sqrt2}\approx${num(scaled[picked]!)}`
        : String.raw`\dfrac{${scores[picked]}}{1}=${scores[picked]}`,
    ],
    [
      String.raw`\alpha_{${picked}}=\dfrac{e^{${exponent(picked)}}}{e^{${exponent(0)}}+e^{${exponent(1)}}}`,
      String.raw`\approx${texProbability(shares[picked]!)}`,
    ],
    [pair(terms[0]!), '+' + pair(terms[1]!), String.raw`\approx${pair(out)}`],
  ];
  return (
    <div className="knob query-study" data-step={step}>
      <div className="attention-head">
        <Choice
          name={zh ? '谁在提问' : 'Which token is asking'}
          options={words.map((word, i) => [i, zh ? '“' + word + '”提问' : '“' + word + '” asks'])}
          value={reader}
          onChange={(v) => {
            pause();
            ask(v);
          }}
        />
        <span>
          <Formula
            tex={
              scale
                ? String.raw`\operatorname{softmax}\!\left(\frac{QK^{\mathsf T}}{\sqrt 2}\right)V`
                : String.raw`\operatorname{softmax}(QK^{\mathsf T})V`
            }
          />
        </span>
        <button type="button" onClick={reset}>
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <AttentionRoad
        a={calc}
        locale={locale}
        pick={picked}
        reader={reader}
        step={step}
        scale={scale}
        setPick={(r) => {
          pause();
          pick(r);
        }}
      />
      <div className="attention-live" aria-live="polite">
        <div>
          <span>
            {step + 1} · {names[step]}
          </span>{' '}
          <b>
            {equation[step]!.map((tex, i) => (
              <Formula tex={tex} key={i} />
            ))}
          </b>
        </div>
        <p>{notes[step]}</p>
      </div>
      <Playback
        locale={locale}
        at={step}
        last={5}
        seek={seek}
        names={names}
        revision={revision}
        delay={6100}
      />
      <details className="attention-room" onToggle={pause}>
        <summary>{zh ? 'Q、K、V 是怎么算出来的？' : 'How did we get Q, K and V?'}</summary>
        <div className="matrix-tools">
          <Choice
            name={zh ? '选一张表' : 'Projection matrix'}
            options={matrices.map((v, i) => [
              v,
              <Formula tex={v[1]!.toUpperCase() + '=XW_' + v[1]!.toUpperCase()} />,
              ['Q = X Wq', 'K = X Wk', 'V = X Wv'][i]!,
            ])}
            value={key}
            onChange={(v) => {
              pause();
              project(v);
            }}
          />
          <button
            type="button"
            aria-pressed={!scale}
            onClick={() => {
              pause();
              normalize(!scale);
              seek(3);
            }}
          >
            {scale
              ? zh
                ? '试试不缩放'
                : 'Try without scaling'
              : zh
                ? '恢复缩放'
                : 'Restore scaling'}
          </button>
        </div>
        <div className="projection-demo">
          <div className="projection-pair">
            <span>
              {words[token]}
              <b>{vec(x)}</b>
            </span>
            <span>×</span>
            <div className="projection-matrix">
              {mat.flatMap((row, u) =>
                row.map((w, t) => (
                  <button
                    key={2 * u + t}
                    type="button"
                    aria-pressed={cell === 2 * u + t}
                    data-same={t === j}
                    aria-label={
                      zh
                        ? `${key} 第 ${u + 1} 行第 ${t + 1} 列，${w}`
                        : `${key} row ${u + 1} column ${t + 1}, ${w}`
                    }
                    onClick={() => {
                      pause();
                      select(2 * u + t);
                    }}
                  >
                    {show(w)}
                  </button>
                )),
              )}
            </div>
            <span>=</span>
            <span>
              {key[1]!.toUpperCase()}
              <b>{vec(output)}</b>
            </span>
          </div>
          <div className="projection-work">
            <span>{zh ? `第 ${j + 1} 列` : `Column ${j + 1}`}</span>
            <b>
              <Formula
                tex={String.raw`${x[0]}\cdot${num(mat[0]![j]!, 2, true)}+${x[1]}\cdot${num(mat[1]![j]!, 2, true)}=${output[j]}`}
              />
            </b>
            <Slider
              name={`${key}[${i}, ${j}]`}
              min={-3}
              max={3}
              step={1}
              value={mat[i]![j]!}
              onChange={change}
            />
          </div>
        </div>
        <p>
          {zh
            ? '行列从第 1 个开始数，代码下标从 0 开始。Q 用提问词的行，K 和 V 用你检查的那条路径。试着只改 Wv。权重会变吗？矩阵在两个词之间共享。'
            : 'Row and column labels start at 1. Code indices start at 0. Q uses the asking token. K and V use the inspected path. Try changing only Wv. Do the shares move? Both tokens use the same matrices.'}
        </p>
        <table className="projection-table">
          <thead>
            <tr>
              <th>{zh ? '路径' : 'Path'}</th>
              {words.map((word) => (
                <th key={word}>{word}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {[
              ['X', ...weights.x.map((a) => vec(a))],
              ['K', ...k.map((a) => vec(a))],
              ['V', ...v.map((a) => vec(a))],
              ['Q · K', ...scores.map((a) => show(a))],
              [scale ? '÷ √2' : '÷ 1', ...scaled.map((n) => show(n, 3))],
              ['softmax', ...shares.map(p)],
              ['× V', ...terms.map((a) => vec(a))],
            ].map(([title, ...data]) => (
              <tr key={title}>
                <th scope="row">{title}</th>
                {data.map((v, i) => (
                  <td key={i} data-picked={picked === i}>
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <p>
          {zh
            ? '本例矩阵由人设定，便于手算。训练时，这些投影权重通常会跟网络的其他参数一起更新。'
            : 'These matrices were chosen for hand calculation. In training, the projection weights usually change alongside the other parameters.'}
        </p>
      </details>
    </div>
  );
}

export default withReadyControls(QkvSteps);
