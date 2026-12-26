import { useMemo, useState } from 'react';
import Formula, { texRounded as num } from './Formula';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import type { MiniTransformer } from '../../lib/mini-transformer';
import { Slider } from './kit';
import './coordinate-pairs.css';

/** A paired heatmap, sharing a single scale across both learned rows.
 * Widen the bars when there is room. On phones retain all indices in strips. */
export default function CoordinatePairs({
  model,
  left,
  right,
  locale,
}: {
  model: MiniTransformer;
  left: string;
  right: number;
  locale: Locale;
}) {
  const zh = locale === 'zh';
  const [column, select] = useState(0);
  const [a, b] = useMemo(
    () =>
      [
        Array.from(model.embedding(model.manifest.tokens.indexOf(left))),
        Array.from(model.embedding(right)),
      ] as const,
    [model, left, right],
  );
  const words = [left, model.token(right)].map((w) => w.replaceAll(' ', '_'));
  const size = Math.max(...a.map(Math.abs), ...b.map(Math.abs), 1e-8);
  const product = a.map((v, i) => v * b[i]!);
  const dot = product.reduce((n, v) => n + v, 0);
  const la = Math.hypot(...a),
    lb = Math.hypot(...b);
  const closest = product.indexOf(Math.max(...product));
  const farthest = product.indexOf(Math.min(...product));
  const value = (x: number) => (x !== 0 && Math.abs(x) < 0.0001 ? x.toExponential(2) : show(x, 5));
  return (
    <div className="paired-rows">
      <div className="pair-intro">
        <b>{words.join(' · ')}</b>
        <span>
          {zh
            ? '同一颜色刻度。蓝色为正，橙色为负，越亮绝对值越大。下划线表示空格。'
            : 'Both rows use one scale. Blue is positive and orange is negative. Brighter cells have larger magnitudes. An underscore marks a space.'}
        </span>
      </div>
      <div className="pair-tiles" aria-hidden="true">
        {product.map((_, i) => (
          <div key={i} data-selected={i === column} onClick={() => select(i)}>
            {[a, b].map((row, j) => (
              <i
                key={j}
                data-minus={row[i]! < 0}
                style={{ opacity: 0.09 + (0.91 * Math.abs(row[i]!)) / size }}
              />
            ))}
          </div>
        ))}
      </div>
      <div className="pair-tools">
        <Slider
          name={zh ? '维度下标' : 'Coordinate index'}
          value={column}
          min={0}
          max={a.length - 1}
          step={1}
          onChange={select}
        />
        <button type="button" onClick={() => select(closest)}>
          {zh ? '最大乘积' : 'Largest product'}
        </button>
        <button type="button" onClick={() => select(farthest)}>
          {zh ? '最小乘积' : 'Smallest product'}
        </button>
      </div>
      <div className="pair-math">
        <div>
          <span>{zh ? '第 ' + (column + 1) + ' 对' : 'Pair ' + (column + 1)}</span>
          <b>
            <Formula tex={String.raw`${num(a[column]!, 5)}\cdot${num(b[column]!, 5, true)}`} /> ≈{' '}
            {value(product[column]!)}
          </b>
        </div>
        <div>
          <span>{zh ? '把 96 个乘积相加' : 'All 96 products added'}</span>
          <b>{value(dot)}</b>
        </div>
        <div>
          <span>{zh ? '点积 ÷ 两个长度的积' : 'Dot product ÷ product of lengths'}</span>
          <b>
            <Formula tex={String.raw`\dfrac{${num(dot, 5)}}{${num(la)}\cdot${num(lb)}}`} /> ≈{' '}
            {show(dot / (la * lb), 4)}
          </b>
        </div>
      </div>
      <div className="pair-note">
        {zh
          ? '这是词元表中的向量。它们还没有读到上下文。某一维很接近，不能说明两个词就是近义词。'
          : 'These are entries in the token table, before the model reads a context. Similar values in one coordinate cannot establish that two words mean the same thing.'}
      </div>
    </div>
  );
}
