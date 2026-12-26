import { ffFactors, tokens, type BlockResult } from '../../lib/block-trace';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import './block-detail.css';
import Formula, { texRounded as num } from './Formula';

const n = (v: number) => show(v, 4);
const list = (r: number[]) => '[' + r.map(n).join(', ') + ']';

export default function BlockDetail({
  trace,
  r,
  c,
  locale,
  step,
}: {
  trace: BlockResult;
  r: number;
  c: number;
  locale: Locale;
  step: number;
}) {
  const zh = locale === 'zh';
  const stages = trace.stages;
  const sums = [0, 1, 2, 3, 4].map((i) => n(stages[i]![r]![c]!));
  const picked = tokens[r]!;
  const row = step < 3 ? trace.normal[r]! : trace.normal2[r]!;
  const before = (step < 3 ? trace.x : trace.a)[r]!;
  const factors = ffFactors(trace, r, c);
  const axis = zh ? `第 ${c + 1} 列` : `column ${c + 1}`;
  const cell = (i: number, group = false) => num(stages[i]![r]![c]!, 4, group);
  const calculation = [
    [`X_{${r},${c}}=${cell(0)}`],
    [
      ...trace.probs[r]!.map(
        (w, i) => String.raw`${i ? '+' : ''}${num(w, 4)}\cdot${num(trace.v[i]![c]!, 4, true)}`,
      ),
      String.raw`\approx ${cell(1)}`,
    ],
    [String.raw`${cell(0)}+${cell(1, true)}\approx ${cell(2)}`],
    [
      ...factors
        .filter((v) => v.weight !== 0)
        .map((t, i) => `${i && t.contribution >= 0 ? '+' : ''}${num(t.contribution, 4)}`),
      String.raw`\approx ${cell(3)}`,
    ],
    [String.raw`${cell(2)}+${cell(3, true)}\approx ${cell(4)}`],
  ];
  const labels = zh
    ? ['选中的输入', '权重乘值，再相加', '第一次残差相加', '各隐藏单元的贡献', '第二次残差相加']
    : [
        'Selected input',
        'Weight each value, then add',
        'First residual sum',
        'Contributions from hidden units',
        'Second residual sum',
      ];
  const activeNorm =
    step < 3 ? (zh ? '注意力前' : 'Before attention') : zh ? '小网络前' : 'Before the network';
  const title =
    step === 0
      ? zh
        ? '检查这一行'
        : 'Check this row'
      : zh
        ? '展开这一步的中间数值'
        : 'Inspect the intermediate numbers';
  return (
    <>
      <div className="block-arithmetic">
        <span>{labels[step]}</span>
        <b>
          {calculation[step]!.map((tex, i) => (
            <Formula key={i} tex={tex} />
          ))}
        </b>
      </div>
      <details className="trace-working">
        <summary>
          {title} · {picked} · {axis}
        </summary>
        <div className="row-normal">
          <b>{activeNorm}</b>
          <span>{list(before)}</span>
          <span>
            {zh ? '均值' : 'Mean'} ≈ {n(row.mean)} · {zh ? '标准差' : 'Standard deviation'} ≈{' '}
            {n(row.spread)}
          </span>
          <span>
            {zh ? '减均值，再除以' : 'Subtract the mean, then divide by'} {show(row.divisor, 6)}{' '}
            {trace.python ? '(σ + 0.00001)' : '(σ)'}
          </span>
          <b>{list(row.normalized)}</b>
          <div className="row-norm-proof">
            <Formula
              tex={String.raw`\widehat x_{${c}}=\dfrac{x_{${c}}-\mu}{${trace.python ? String.raw`\sigma+10^{-5}` : row.spread === 0 ? '1' : String.raw`\sigma`}}`}
            />
            <Formula
              tex={String.raw`\approx\dfrac{${num(before[c]!, 4)}-${num(row.mean, 4, true)}}{${num(row.divisor, 6)}}\approx${num(row.normalized[c]!, 4)}`}
            />
          </div>
        </div>
        {step < 3 ? (
          <div className="query-matrix">
            <p>
              {trace.python
                ? zh
                  ? '和下面的 Python 一样，归一化的行乘以 Wq、Wk、Wv，分别得到问题、键和值。'
                  : 'As in the Python cell, multiply each normalised row by Wq, Wk and Wv to obtain a query, key and value.'
                : zh
                  ? '手算版直接拿归一化后的同一行作问题、键和值。'
                  : 'In the hand example each normalised row serves as its own query, key and value.'}{' '}
              {zh ? '本行的问题' : 'This row’s query'} <b>{list(trace.q[r]!)}</b>
            </p>
            <p>
              {zh
                ? '问题长度为 4，点积除以 √4 = 2。把未来位置的分数设成 −∞，再做 softmax。'
                : 'The query has four entries. Divide the dot product by √4 = 2 and set future scores to −∞ before softmax.'}
            </p>
            <table>
              <thead>
                <tr>
                  <th>{zh ? '词' : 'Token'}</th>
                  <th>Q · K</th>
                  <th>÷ 2</th>
                  <th>{zh ? '权重' : 'Share'}</th>
                  <th>V[{c}]</th>
                  <th>× V[{c}]</th>
                </tr>
              </thead>
              <tbody>
                {tokens.map((word, j) => (
                  <tr key={j} data-masked={j > r}>
                    <th data-key={zh ? '词' : 'Token'} scope="row">
                      {word}
                    </th>
                    <td data-key="Q · K">{n(trace.dots[r]![j]!)}</td>
                    <td data-key="÷ 2">{j > r ? '−∞' : n(trace.scaled[r]![j]!)}</td>
                    <td data-key={zh ? '权重' : 'Share'}>{n(trace.probs[r]![j]!)}</td>
                    <td data-key={'V[' + c + ']'}>{n(trace.v[j]![c]!)}</td>
                    <td data-key={'× V[' + c + ']'}>{n(trace.probs[r]![j]! * trace.v[j]![c]!)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p>
              {zh ? '最后一列的和' : 'Last column sum'} ≈ {sums[1]} · {sums[0]} + ({sums[1]}) ≈{' '}
              <b>{sums[2]}</b>
            </p>
          </div>
        ) : (
          <div>
            <p>
              {trace.python
                ? zh
                  ? '第二次归一化后，乘 W1 得到 8 个数。把负数换成 0，再与 W2 的选中列做点积。'
                  : 'After the second normalisation multiply by W1 to get eight numbers. Replace negative entries with zero, then take a dot product with the selected column of W2.'
                : zh
                  ? '手算版把负数换成 0。取当前格的一半，减去下一格的一半。第 4 格的下一格是第 1 格。'
                  : 'The hand version clips negatives to zero. Take half of this cell and subtract half of the next one. Column four wraps to column one.'}
            </p>
            <table>
              <thead>
                <tr>
                  <th>{zh ? '单元' : 'Unit'}</th>
                  <th>{zh ? '输入' : 'Input'}</th>
                  <th>ReLU</th>
                  <th>{zh ? '权重' : 'Weight'}</th>
                  <th>{zh ? '贡献' : 'Term'}</th>
                </tr>
              </thead>
              <tbody>
                {factors.map((t, i) => (
                  <tr key={i}>
                    <th data-key={zh ? '单元' : 'Unit'} scope="row">
                      {i + 1}
                    </th>
                    <td data-key={zh ? '输入' : 'Input'}>{n(t.pre)}</td>
                    <td data-key="ReLU">{n(t.activation)}</td>
                    <td data-key={zh ? '权重' : 'Weight'}>{n(t.weight)}</td>
                    <td data-key={zh ? '贡献' : 'Term'}>{n(t.contribution)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p>
              {zh ? '最后一列的和' : 'Last column sum'} ≈ {sums[3]} · {sums[2]} + ({sums[3]}) ≈{' '}
              <b>{sums[4]}</b>
            </p>
          </div>
        )}
        <p>
          {zh
            ? '代码用 0 作为第一个下标。这里展示的是舍入值，计算使用完整数字。'
            : 'The code counts from index 0. The tables round the results after the calculation.'}
        </p>
      </details>
    </>
  );
}
