import { useState } from 'react';
import { tracePoint, hardestPoint } from '../../lib/net-experiments';
import { show } from '../../lib/lesson-math';
import type { Dot, Net } from '../../lib/lesson-nets';
import { probabilityLabel } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import './point-inspector.css';

export default function PointInspector({
  net,
  points,
  name,
  current,
  onPoint,
  locale,
}: {
  net: Net;
  points: Dot[];
  name: string;
  current: number | null;
  onPoint: (i: number | null) => void;
  locale: Locale;
}) {
  const zh = locale === 'zh';
  const [row, hold] = useState(0);
  const i = current ?? 0;
  const p = points[i]!;
  const { units, out, loss, correct, predicted, logit } = tracePoint(net, p);
  const n = units[row]!;
  const biggest = Math.max(0.01, ...units.map((r) => Math.abs(r.term)));
  const t = (v: number) =>
    v !== 0 && Math.abs(v) < 0.001 ? v.toExponential(1).replaceAll('-', '−') : show(v, 3);
  const signed = (v: number) => (v < 0 ? '(' + t(v) + ')' : t(v));
  return (
    <div className="net-observation">
      <div className="net-pick">
        <label>
          <span>{zh ? '检查一个点' : 'Inspect one point'}</span>
          <select
            value={current ?? ''}
            onChange={(e) => onPoint(e.target.value === '' ? null : +e.target.value)}
          >
            <option value="">{zh ? '选择编号' : 'Choose a point'}</option>
            {points.map((d, j) => (
              <option key={j} value={j}>
                № {j + 1} · ({show(d.x)}, {show(d.y)})
              </option>
            ))}
          </select>
        </label>
        <button type="button" onClick={() => onPoint(hardestPoint(net, points))}>
          {zh ? '找损失最大的点' : 'Find the largest loss'}
        </button>
        {current !== null && (
          <button type="button" onClick={() => onPoint(null)}>
            {zh ? '收起' : 'Close'}
          </button>
        )}
      </div>
      {current !== null && (
        <>
          <div className="point-title">
            <b>
              {name} · № {i + 1}
            </b>
            <span>
              {zh ? '真实类别' : 'Label'} <b>{p.side}</b>
            </span>
            <span>
              {zh ? '预测类别' : 'Predicted'} <b>{predicted}</b>
            </span>
            <span data-correct={correct}>
              {correct ? (zh ? '正确' : 'Correct') : zh ? '分错了' : 'Mistake'}
            </span>
          </div>
          <div className="point-show">
            <div>
              <div className="term-key">
                {zh
                  ? '各神经元投给第 1 类的分数'
                  : 'Each unit’s contribution to the score for class 1'}
              </div>
              <div className="point-units">
                {units.map(({ term }, k) => (
                  <button type="button" key={k} onClick={() => hold(k)} aria-pressed={row === k}>
                    <span>h{k + 1}</span>
                    <span className="term-scale">
                      <i
                        data-negative={term < 0}
                        style={{ width: (Math.abs(term) / biggest) * 50 + '%' }}
                      />
                    </span>
                    <b>{t(term)}</b>
                  </button>
                ))}
              </div>
            </div>
            <div className="point-read">
              <b>
                {zh ? '隐藏单元' : 'Hidden unit'} {row + 1}
              </b>
              <div>
                {zh ? '加权输入' : 'Weighted input'} ≈ {t(p.x)} × {signed(n.x)} + {signed(p.y)} ×{' '}
                {signed(n.y)} + {signed(n.bias)} ≈ <b>{t(n.pre)}</b>
              </div>
              <div>
                h{row + 1} ≈ ReLU({t(n.pre)}) ≈ <b>{t(n.hidden)}</b>
              </div>
              <div>
                {zh ? '贡献' : 'Contribution'} ≈ {t(n.hidden)} × {signed(n.weight)} ≈{' '}
                <b>{t(n.term)}</b>
              </div>
              <div>
                {zh ? '所有贡献之和加偏置' : 'Sum of all contributions plus bias'} {signed(net.b)} ≈{' '}
                <b>{t(logit)}</b>
              </div>
              <div>
                p(1) ≈ σ({t(logit)}) ≈ <b>{probabilityLabel(out)}</b>
              </div>
              <div>
                {zh ? '单点损失' : 'Loss on this point'} = −ln p({p.side}) ≈{' '}
                <b>{probabilityLabel(loss)}</b>
              </div>
            </div>
          </div>
          <div className="point-hint">
            {zh
              ? '点一行，检查它的贡献。向右加分，向左减分。图上的十字标记选中的点。数值只在显示时舍入，计算损失时把概率限定在 10⁻⁹ 和 1 − 10⁻⁹ 之间。'
              : 'Choose a row to trace its contribution. Right adds to the score and left subtracts. A crosshair marks this point. Only displayed values are rounded. The loss calculation clips probabilities to [10⁻⁹, 1 − 10⁻⁹].'}
          </div>
        </>
      )}
    </div>
  );
}
