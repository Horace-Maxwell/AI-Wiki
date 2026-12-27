import { followAttention } from './training-lens';
import { ArrowRight, ChevronDown } from 'lucide-react';
import { headContributions, projections, projectCell } from '../../lib/projection';
import { MathLine, numberTex } from './MathLine';
import { pct } from './StudioSteps';
import type { Inspection } from './TrainData';
import '../../styles/projection-glass.css';

const labels = { query: 'Q', key: 'K', value: 'V' };
const round = (n: number) => {
  if (Math.abs(n) < 0.0005 && n !== 0) return n.toExponential(1);
  return String(Number(n.toFixed(3)));
};
function Bar({ value, max, vertical = false }: { value: number; max: number; vertical?: boolean }) {
  return (
    <span aria-hidden="true" className="pg-meter">
      <i
        data-sign={value < 0 ? 'minus' : 'plus'}
        style={{ [vertical ? 'height' : 'width']: (50 * Math.abs(value)) / (max || 1) + '%' }}
      />
    </span>
  );
}

export function ProjectionGlass({
  inspection,
  words,
}: {
  inspection: Inspection;
  words: string[];
}) {
  const { exp, zh, trace, pos, lens, patch, setPos } = inspection;
  const { head, dim, key } = lens,
    part = lens.project ?? 'query';
  const { model } = exp.run;
  const col = Math.min(key, pos),
    selected = part === 'query' ? pos : col;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const section = labels[part];
  const piece = projectCell(model, trace, part, selected, head, dim);
  const mix = headContributions(trace, pos, head, dim);
  const max = Math.max(...mix.parts.map((p) => Math.abs(p.term)));
  const top = Math.max(...piece.steps.map((p) => Math.abs(p.product)));
  const T = String.raw;
  const long = piece.steps.map(({ product }) => numberTex(product, 4, true)).join('+');
  return (
    <section
      className="pg"
      aria-label={t('Trace one attention coordinate', '追踪注意力中的一个分量')}
    >
      <div className="pg-header">
        <h2 id="pg-title" tabIndex={-1}>
          {t('Which words push the result up or down?', '哪些词让结果变大，哪些让它变小？')}
        </h2>
        <a href={`/${zh ? 'zh' : 'en'}/papers/attention-all-you-need/#qkv`}>
          {t('Start with four words', '先试四个词的例子')} <ArrowRight size={17} />
        </a>
      </div>
      <p>
        {t(
          `Step ${model.steps}, head ${head + 1}. “${words[pos]}” can use ${pos + 1} positions, including itself. Choose an output coordinate. A positive weight can still carry a negative value.`,
          `第 ${model.steps} 步，第 ${head + 1} 个头。“${words[pos]}” 能看到包括自己在内的 ${pos + 1} 个位置。选一个输出分量。即使权重为正，乘上的值也可能是负数。`,
        )}
      </p>
      <div className="pg-work">
        <div className="pg-cells">
          <div
            className="pg-select"
            role="group"
            aria-label={t('Head output coordinate', '当前头的输出分量')}
          >
            {piece.vector.map((_, n) => (
              <button
                key={n}
                type="button"
                aria-pressed={dim === n}
                onClick={() => patch({ dim: n })}
              >
                <span>
                  {t('Axis', '分量')} {n + 1}
                </span>
                <b>{round(headContributions(trace, pos, head, n).actual)}</b>
              </button>
            ))}
          </div>
          <div
            className="pg-rows"
            role="group"
            aria-label={t('Choose a source position', '选提供值的位置')}
          >
            <div className="pg-row">
              <span>{t('From', '来自')}</span>
              <span>{t('Weight', '权重')}</span>
              <span>× V</span>
              <span>{t('Contribution', '贡献')}</span>
            </div>
            {mix.parts.map(({ term, weight, v }, j) => (
              <button
                key={j}
                className="pg-row"
                type="button"
                aria-pressed={col === j}
                onClick={() => setPos(pos, j)}
              >
                <span>
                  <small>{j}</small> {words[j]}
                </span>
                <span>{pct(weight)}</span>
                <span>{round(v)}</span>
                <span>
                  <Bar value={term} max={max} />
                  <b>{round(term)}</b>
                </span>
              </button>
            ))}
          </div>
          <p className="pg-total">
            {t('Sum before the output projection', '输出投影前求和')} <b>{round(mix.actual)}</b>
          </p>
        </div>
        <div className="pg-break">
          <div className="pg-tabs" role="group" aria-label={t('Input projection', '输入投影')}>
            {projections.map((p) => (
              <button
                key={p}
                type="button"
                aria-pressed={part === p}
                onClick={() => patch({ project: p })}
              >
                <b>{labels[p]}</b> {words[p === 'query' ? pos : col]}
              </button>
            ))}
          </div>
          <p>
            {t(
              `Where does ${section} come from? Multiply eight normalized inputs by column ${piece.column + 1} of the ${section} matrix. The bars show the eight products.`,
              `${section} 从哪来？把八个归一化后的输入与 ${section} 权重矩阵第 ${piece.column + 1} 列逐项相乘。下图画出了这八个乘积。`,
            )}
          </p>
          <div
            className="pg-balance"
            role="img"
            aria-label={t(
              'Eight products, blue positive and orange negative. Open the calculation below for numbers.',
              '八个乘积，蓝色为正，橙色为负。展开下方计算可读出各个数。',
            )}
          >
            {piece.steps.map((a, n) => (
              <span key={n}>
                <Bar vertical value={a.product} max={top} />
                <em>{n + 1}</em>
              </span>
            ))}
          </div>
          <div className="pg-vector">
            <b>{section}</b>
            {piece.vector.map((x, n) => (
              <span data-axis={n === dim} key={n}>
                {round(x)}
              </span>
            ))}
          </div>
          <p>
            {part === 'value'
              ? t(
                  `Multiply the highlighted value by ${pct(mix.parts[col]!.weight)}. That gives the contribution from position ${col}.`,
                  `高亮的值乘以 ${pct(mix.parts[col]!.weight)}，就是位置 ${col} 的贡献。`,
                )
              : t(
                  'All four coordinates of Q and K help decide the weight. Pick V to see what the weight multiplies.',
                  'Q 和 K 的四个分量一起决定权重。点 V 看权重乘上了什么。',
                )}
          </p>
        </div>
      </div>
      <details
        className="pg-detail"
        open={!!lens.projectionMath}
        onToggle={(e) => {
          if (e.currentTarget.open !== !!lens.projectionMath)
            patch({ projectionMath: e.currentTarget.open });
        }}
      >
        <summary>
          {t('Multiply all eight pairs', '展开八次乘法')}
          <ChevronDown size={17} />
        </summary>
        {lens.projectionMath && (
          <>
            <p>
              {t(
                'Positions count from zero here. The axis and weight column labels count from one. Each bar uses the largest absolute term in its own chart. Numbers are rounded only for display.',
                '词的位置从 0 开始，分量和权重列从 1 数起。两张图分别以本图绝对值最大的项为刻度。只有展示的数经过舍入。',
              )}
            </p>
            <div className="pg-sums">
              {piece.steps.map(({ x, weight, product }, n) => (
                <div key={n}>
                  <b>{n + 1}</b>
                  <span>{round(x)}</span>
                  <span>×</span>
                  <span>{round(weight)}</span>
                  <span>≈</span>
                  <span>{round(product)}</span>
                </div>
              ))}
            </div>
            <MathLine
              zh={zh}
              label={t('One column of the projection', '投影矩阵中的一列')}
              rule={T`${section}_{${selected},${piece.column + 1}}=\sum_{k=1}^8 X^{\mathrm{norm}}_{${selected},k}(W_${section})_{k,${piece.column + 1}}`}
              value={T`${long}\approx ${numberTex(piece.actual, 5)}`}
            />
            <MathLine
              zh={zh}
              label={t('One coordinate of the weighted sum', '加权和中的一个分量')}
              rule={T`h^{(${head + 1})}_{${pos},${dim + 1}}=\sum_{j=0}^{${pos}}a^{(${head + 1})}_{${pos},j}V^{(${head + 1})}_{j,${dim + 1}}`}
              value={T`${mix.parts.map((a) => numberTex(a.term, 4, true)).join('+')}\approx${numberTex(mix.actual, 5)}`}
            />
          </>
        )}
      </details>
      <button
        type="button"
        className="pg-return"
        onClick={() => followAttention(inspection.go, 'backward')}
      >
        {t('Follow the gradient back through this head', '沿着这个头往回追踪梯度')}{' '}
        <ArrowRight size={18} />
      </button>
    </section>
  );
}
