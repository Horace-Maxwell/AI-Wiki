import { RotateCcw } from 'lucide-react';
import { inspectRow, weightedValue } from '../lib/head-analysis';
import type { HeadTrace } from '../lib/mini-transformer';
import { MathLine, numberTex as n, probTex } from './studio/MathLine';
import Formula from './lesson/Formula';

interface Probe {
  zh: boolean;
  head: HeadTrace;
  at: number;
  from: number;
  dim: number;
  delta: number;
  muted: boolean;
  edit: (v: number) => void;
  select: (i: number) => void;
  pick: (i: number) => void;
  word: (i: number) => string;
}

const weightText = (x: number) =>
  x === 1
    ? '100%'
    : x === 0
      ? '0%'
      : x < 0.0001
        ? '<0.01%'
        : x > 0.9999
          ? '>99.99%'
          : (x * 100).toFixed(2) + '%';

export default function HeadCalculation({
  zh,
  head,
  at,
  from,
  dim,
  delta,
  muted,
  word,
  edit,
  pick,
  select,
}: Probe) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const p = inspectRow(head, at, from, dim, delta);
  const base = head.weights[at]!;
  const k = head.k[from]![dim]!;
  const original = weightedValue(head, at, dim).raw;
  const width = head.q[at]!.length;
  const i = at + 1,
    j = from + 1,
    c = dim + 1;
  return (
    <section
      className="head-probe"
      id="query-experiment"
      tabIndex={-1}
      aria-labelledby="probe-title"
    >
      <div className="probe-intro">
        <h2 id="probe-title">
          {t('Can one number move every weight?', '改一个数，所有权重都会变吗？')}
        </h2>
        <p>
          {zh
            ? `给第 ${i} 个词元“${word(at)}”的查询加一点偏移，看它如何重新分配注意力。只在下面重算这一行。键、值和上面的模型预测保持原样。`
            : `Move the slider to change how token ${i}, “${word(at)}”, divides its attention. Only its row is recalculated below. Keys, values and the predictions above stay fixed.`}{' '}
          {muted &&
            t(
              'This head is muted. You can still inspect its pre-mute result.',
              '当前头已关闭。下方显示关闭前的计算。',
            )}
        </p>
      </div>
      <div className="probe-layout">
        <div>
          <div className="probe-tools">
            <label>
              {t('Query coordinate', '查询坐标')}
              <select value={dim} onChange={(e) => pick(+e.target.value)}>
                {Array.from({ length: width }, (_, d) => (
                  <option key={d} value={d}>
                    {d + 1} / {width}
                  </option>
                ))}
              </select>
            </label>
            <button type="button" disabled={!delta} onClick={() => edit(0)}>
              <RotateCcw size={15} aria-hidden />
              {t('Reset offset', '偏移归零')}
            </button>
          </div>
          <label className="probe-edit">
            <span>
              {t('Offset', '偏移量')}{' '}
              <output>
                {delta > 0 ? '+' : ''}
                {delta.toFixed(1)}
              </output>
            </span>
            <input
              type="range"
              min="-4"
              max="4"
              step="0.1"
              value={delta}
              aria-label={t('Change the query coordinate', '调整查询分量')}
              onChange={(e) => edit(+e.target.value)}
            />
          </label>
          <div className="probe-read">
            <Formula
              tex={String.raw`q_{${i},${c}}\colon ${n(p.original, 4)}\ \to\ ${n(p.edited, 4)}`}
            />
          </div>
          <div
            className="probe-list"
            role="group"
            aria-label={t('Select a source token', '选择来源词元')}
          >
            <div className="probe-col">
              <span>{t('Source', '来源')}</span>
              <span>{t('Weight', '权重')}</span>
              <span>{t('Original', '原值')}</span>
              <span>{t('Edited', '改动后')}</span>
            </div>
            {p.weights.map((w, a) => (
              <button
                className="probe-col"
                key={a}
                type="button"
                aria-pressed={a === from}
                onClick={() => select(a)}
              >
                <span>
                  {a + 1}. {word(a)}
                </span>
                <span aria-hidden="true">
                  <i style={{ width: 100 * w + '%' }} />
                  <b style={{ left: 100 * base[a]! + '%' }} />
                </span>
                <span>{weightText(base[a]!)}</span>
                <span>{weightText(w)}</span>
              </button>
            ))}
          </div>
          <p>
            {at === 0
              ? t(
                  'Only one key is visible. Its score can change, but its weight will always be 100%. Try a later token above.',
                  '这里只有一个可见的键，分数怎么变，权重都是 100%。回到上面选择靠后的词元再试。',
                )
              : t(
                  'The tick marks the original share. Changing the query affects every dot product whose key has a nonzero entry here. All shares use the same denominator.',
                  '竖线标出原来的权重。只要键在这个坐标上不为零，查询的改动就会影响相应的点积。所有权重还共用一个分母。',
                )}
          </p>
        </div>
        <div className="probe-calcs">
          <h3>
            {t('Reading from', '读取来源')} {j}. {word(from)}
          </h3>
          <MathLine
            compact
            zh={zh}
            label={
              zh
                ? `第 ${c} 项，另外 ${width - 1} 项不变`
                : `Term ${c}. The other ${width - 1} stay fixed.`
            }
            rule={String.raw`q'_{ic}k_{jc}=(q_{ic}+\Delta)k_{jc}`}
            value={String.raw`${n(p.edited, 4)}\cdot ${n(k, 4, true)}\approx ${n(p.product, 5)}`}
          />
          <MathLine
            compact
            zh={zh}
            label={t('Scale the new dot product', '缩放新的点积')}
            rule={String.raw`s_j=\frac{1}{\sqrt{d_k}}\sum_{r=1}^{d_k}q'_{ir}\,k_{jr}`}
            value={String.raw`s_{${j}}\approx \dfrac{${n(p.dots[from]!, 4)}}{\sqrt{${width}}}\approx ${n(p.scaled[from]!, 4)}`}
          />
          <MathLine
            compact
            zh={zh}
            label={
              zh
                ? `先减去本行最高分 m ≈ ${nPlain(p.max)}，比值不变`
                : `Subtract the row maximum m ≈ ${nPlain(p.max)}. The ratio stays the same.`
            }
            rule={String.raw`a_{ij}=\dfrac{e^{s_j-m}}{\sum_{\ell=1}^{i} e^{s_\ell-m}}`}
            value={String.raw`a_{${i},${j}}\approx\dfrac{${n(p.relative[from]!, 5)}}{${n(p.partition, 5)}}\approx ${probTex(p.weight, 5)}`}
          />
          <MathLine
            compact
            zh={zh}
            label={
              zh
                ? `值向量的第 ${c} 个分量，汇总 ${i} 项`
                : `Value coordinate ${c} across ${i} ${i === 1 ? 'token' : 'tokens'}`
            }
            rule={String.raw`o_{ic}=\sum_{j=1}^{i}a_{ij}\,v_{jc}`}
            value={String.raw`${n(original, 5)}\ \longrightarrow\ ${n(p.result, 5)}`}
          />
        </div>
      </div>
      <details>
        <summary>{t('Why can we subtract the largest score?', '为什么能先减去最高分？')}</summary>
        <p>
          {t(
            'Every exponential is multiplied by the same positive factor. It cancels when you divide. One term now equals 1 and none is larger, which avoids overflow.',
            '每项都乘同一个正数，分子和分母中的这个因子会约掉。现在最大的一项是 1，计算指数时就不会上溢。',
          )}
        </p>
        <MathLine
          zh={zh}
          label={t('The common factor', '约去公因子')}
          rule={String.raw`\frac{e^{s_j}e^{-m}}{\sum_{\ell=1}^{i}e^{s_\ell}e^{-m}}=\frac{e^{s_j}}{\sum_{\ell=1}^{i}e^{s_\ell}}`}
          value={String.raw`1\le \sum_{\ell=1}^{i}e^{s_\ell-m}\le ${i}`}
        />
      </details>
    </section>
  );
}
function nPlain(x: number) {
  return x.toFixed(3).replace('-', '−');
}
