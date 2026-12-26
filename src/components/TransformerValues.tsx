import type { HeadTrace } from '../lib/mini-transformer';
import { MathLine, numberTex as nTex, probTex } from './studio/MathLine';
import { weightedValue } from '../lib/head-analysis';
interface Props {
  zh: boolean;
  head: HeadTrace;
  token: number;
  source: number;
  actual: number;
  dim: number;
  pick: (i: number) => void;
  muted: boolean;
  word: (index: number) => string;
  select: (token: number) => void;
}
const f = (v: number, d = 4) => v.toFixed(d).replace('-', '−');
export default function TransformerValues({
  zh,
  head,
  token,
  source,
  muted,
  word,
  select,
  actual,
  dim,
  pick,
}: Props) {
  const n = head.q[token]!.length;
  const { contributions, raw } = weightedValue(head, token, dim, muted);
  const q = head.q[token]!,
    k = head.k[source]!;
  const input = head.v[source]![dim]!;
  const products = Array.from(q, (v, j) => v * k[j]!);
  const high = Math.max(...contributions.map(Math.abs), 1e-10);
  const options = Array.from({ length: n }, (_, i) => i);
  const t = (en: string, cn: string) => (zh ? cn : en);
  return (
    <section className="value-ledger">
      <div className="value-title">
        <div>
          <h2>{t('From weights to a value', '把权重用到值向量上')}</h2>
          <p>
            {zh
              ? `每个头的坐标从 1 编到 ${n}。选一个，看看 “${word(token)}” 从哪些值向量里取了多少。`
              : `Pick a coordinate from 1 to ${n} and follow each contribution to “${word(token)}”.`}
          </p>
        </div>
        <label>
          {t('Coordinate', '坐标')}
          <select value={dim} onChange={(e) => pick(+e.target.value)}>
            {options.map((i) => (
              <option key={i} value={i}>
                {i + 1} / {n}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="value-output">
        <div>
          <MathLine
            compact
            zh={zh}
            label={`${t('One contribution', '其中一项')} · ${source + 1}. ${word(source)}`}
            rule={String.raw`a_{ij}v_{jc}`}
            value={String.raw`(${probTex(head.weights[token]![source]!, 4)})\cdot ${nTex(input, 4, true)}\approx ${nTex(contributions[source]!, 5)}`}
          />
        </div>
        <div>
          <MathLine
            zh={zh}
            compact
            label={`${t('Sum for coordinate', '各项相加，坐标')} ${dim + 1}`}
            rule={String.raw`o_{ic}=\sum_{j=1}^i a_{ij}v_{jc}`}
            value={String.raw`o_{${token + 1},${dim + 1}}\approx ${nTex(raw, 5)}`}
          />
        </div>
        <div>
          <strong>{t('Sent to projection', '送入投影的值')}</strong>
          <div className="value-actual" data-muted={muted}>
            {f(actual)}
          </div>
        </div>
      </div>
      <p className="value-context">
        {muted
          ? t(
              'This head is muted. Its weights are still available for inspection. Its contribution to the joined vector is zero.',
              '这个头已关闭。仍可查看注意力权重，但拼接时它对应的位置全为零。',
            )
          : t(
              'The output projection mixes the joined heads. An attention weight tells you the share of one value vector at this step. The final answer still depends on the other heads and layers.',
              '各头的结果先拼接，再做输出投影。注意力权重决定这一步某个值向量所占的比例，最终答案还取决于其他头和层。',
            )}
      </p>
      <div className="value-grid">
        <div
          className="value-table"
          role="region"
          aria-label={t('Weighted contributions', '加权明细')}
          tabIndex={0}
        >
          <table>
            <thead>
              <tr>
                <th>{t('Read from', '来源')}</th>
                <th>{t('Weight', '权重')}</th>
                <th>V[{dim + 1}]</th>
                <th>{t('Contribution', '贡献')}</th>
              </tr>
            </thead>
            <tbody>
              {contributions.slice(0, token + 1).map((value, i) => (
                <tr key={i}>
                  <td>
                    <button type="button" aria-pressed={source === i} onClick={() => select(i)}>
                      {i + 1}. {word(i)}
                    </button>
                  </td>
                  <td>{f(head.weights[token]![i]!)}</td>
                  <td>{f(head.v[i]![dim]!)}</td>
                  <td>
                    <div className="value-signed">
                      <div>
                        <i
                          data-negative={value < 0}
                          style={{
                            width: (50 * Math.abs(value)) / high + '%',
                            left: value < 0 ? 50 * (1 - Math.abs(value) / high) + '%' : '50%',
                          }}
                        />
                      </div>
                      <span>{f(value)}</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div>
          <h3>{zh ? `点积里的第 ${dim + 1} 项` : `Term ${dim + 1} of the dot product`}</h3>
          <p>
            {t('Query', '查询')}{' '}
            <strong>
              {token + 1}. {word(token)}
            </strong>{' '}
            · {t('Key', '键')}{' '}
            <strong>
              {source + 1}. {word(source)}
            </strong>
          </p>
          <MathLine
            compact
            zh={zh}
            label={t('One of the products in the score', '点积中的一个乘积')}
            rule={String.raw`q_{${token + 1},${dim + 1}} k_{${source + 1},${dim + 1}}`}
            value={String.raw`${nTex(q[dim]!, 4)}\cdot ${nTex(k[dim]!, 4, true)}\approx ${nTex(products[dim]!, 5)}`}
          />
          <div
            className="value-tabs"
            role="group"
            aria-label={t('Coordinates of q and k', '查询和键的坐标')}
          >
            {products.map((val, j) => (
              <button
                key={j}
                title={`${f(q[j]!)} × ${f(k[j]!)} ≈ ${f(val)}`}
                type="button"
                data-sign={val < 0 ? 'neg' : 'pos'}
                aria-pressed={j === dim}
                onClick={() => pick(j)}
              >
                {j + 1}
              </button>
            ))}
          </div>
          <p>
            {t(
              'Blue terms add to the score, orange terms subtract. The selected coordinate also indexes a separate V vector in the table. The displayed values are rounded.',
              '蓝色项提高分数，橙色项降低分数。表中同一坐标指向另一条向量 V。这里显示的是舍入后的值。',
            )}
          </p>
        </div>
      </div>
    </section>
  );
}
