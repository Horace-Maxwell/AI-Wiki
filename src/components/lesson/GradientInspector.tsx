import { useState } from 'react';
import Formula, { texNumber as num } from './Formula';
import { gradientProbe, updateBoth } from '../../lib/net-experiments';
import { show } from '../../lib/lesson-math';
import { Choice } from './kit';
import type { Locale } from '../../lib/types';
import './gradient-inspector.css';

/** A reversible preview, independent of the lesson's fixed 0.5 weight grid. */
export default function GradientInspector({
  locale,
  w1,
  w2,
  index,
}: {
  locale: Locale;
  w1: number;
  w2: number;
  index: number;
}) {
  const zh = locale === 'zh';
  const [eps, nudge] = useState(0.0001);
  const [rate, learn] = useState(0.005);
  const rows = gradientProbe(w1, w2, eps);
  const selected = rows[Math.max(0, index - 1)]!;
  const { left, right, old, next } = updateBoth(w1, w2, rate);
  const lower = next.loss < old.loss - 1e-9;
  const fixed = Math.abs(old.loss - next.loss) < 1e-9;
  const reason =
    old.loss === 0
      ? zh
        ? '已经猜中。两个梯度都等于零，这次更新没有改变权重。'
        : 'The model hit the target. Both gradients vanish, so the weights stay put.'
      : old.dW1 === 0 && old.dW2 === 0
        ? zh
          ? '两个权重都是 0。一次只动一个，乘积仍是 0。梯度为零也可能有损失。'
          : 'Both weights are zero. Change either one alone and the product is still zero. Here a zero gradient coexists with a large loss.'
        : fixed
          ? zh
            ? '权重变了，误差的大小没有变。'
            : 'The weights change but the size of the error stays the same.'
          : lower
            ? zh
              ? '两个梯度取自同一次前向计算。这一步让损失下降了。换一个学习率再试。'
              : 'Both gradients came from the same forward pass. This step reduced the loss. Try a different rate.'
            : zh
              ? '损失反而增大了。梯度只描述附近的变化，步子太大可能越过低点。'
              : 'The loss went up. The gradient describes a local change. A long step can overshoot.';
  const max = Math.max(old.loss, next.loss, 1e-6);
  const compact = (v: number, precision = 8) =>
    v > 0 && v < 0.00001 ? v.toExponential(3) : show(v, precision);
  const roundoff = (v: number) => (Math.abs(v) < 1e-8 ? 0 : v);
  return (
    <details className="grad-proof">
      <summary>
        {zh ? '检验四条梯度，再试着更新一次' : 'Check all four gradients and try one update'}
      </summary>
      <div className="grad-body">
        <div className="grad-pick">
          <b>{zh ? '把一个数增加 ε' : 'Increase one value by ε'}</b>
          <Choice
            name={zh ? '扰动量 ε' : 'Nudge ε'}
            options={[0.1, 0.01, 0.0001].map((n) => [n, n.toString()])}
            value={eps}
            onChange={nudge}
          />
        </div>
        <p>
          {zh
            ? '每次只动一处，再计算后面的步骤。把损失的变化除以 ε，与反向传播给的斜率比较。试试把 ε 调小。'
            : 'Change one value at a time and recompute everything downstream. Divide the change in loss by ε. Does that estimate approach the backward slope as ε shrinks?'}
        </p>
        <table>
          <thead>
            <tr>
              <th>{zh ? '位置' : 'Value'}</th>
              <th>{zh ? '反传' : 'Backward'}</th>
              <th>{zh ? '差分估计' : 'Estimate'}</th>
              <th>{zh ? '绝对差' : 'Abs. gap'}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.name} data-active={selected === r}>
                <th scope="row">{r.name}</th>
                <td>{show(r.slope)}</td>
                <td>{show(r.estimate, 6)}</td>
                <td>{show(Math.abs(roundoff(r.slope - r.estimate)), 6)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="nudge-example">
          <Formula
            tex={String.raw`\dfrac{\Delta L}{\Delta ${['o', 'w_2', 'h', 'w_1'][Math.max(0, index - 1)]}}=`}
          />{' '}
          <Formula
            tex={String.raw`\dfrac{${num(selected.raised, 10)}-${num(selected.base)}}{${num(eps)}}`}
          />{' '}
          ≈ <b>{show(selected.estimate, 6)}</b>
        </div>
        <div className="grad-pick">
          <b>
            {zh ? '用同一个学习率 η，两个权重一起更新' : 'Update both weights together at rate η'}
          </b>
          <Choice
            name={zh ? '学习率 η' : 'Learning rate η'}
            options={[0.001, 0.005, 0.05].map((n) => [n, n.toString()])}
            value={rate}
            onChange={learn}
          />
        </div>
        <div className="grad-changes">
          <div>
            <Formula tex={String.raw`w_{1}'=${w1}-${rate}\cdot${num(old.dW1, 6, true)}`} /> ={' '}
            <b>{show(left, 5)}</b>
          </div>
          <div>
            <Formula tex={String.raw`w_{2}'=${w2}-${rate}\cdot${num(old.dW2, 6, true)}`} /> ={' '}
            <b>{show(right, 5)}</b>
          </div>
        </div>
        <div className="grad-loss">
          <span>{zh ? '原损失' : 'Old loss'}</span>
          <span aria-hidden>
            <i style={{ width: (100 * old.loss) / max + '%' }} />
          </span>
          <b>{show(old.loss, 6)}</b>
          <span>{zh ? '新损失' : 'New loss'}</span>
          <span aria-hidden>
            <i data-lower={lower} style={{ width: (100 * next.loss) / max + '%' }} />
          </span>
          <b>{compact(next.loss)}</b>
        </div>
        <p role="status">{reason}</p>
        <small>
          {zh
            ? '只在这里预演一步。上面两条滑块会保留原来的权重。'
            : 'This previews a single step. The sliders keep their starting values.'}
        </small>
      </div>
    </details>
  );
}
