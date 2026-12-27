import { readHead, tokens, type Lens, type Pair } from '../../lib/qkv-lens';
import { probability } from '../../lib/worked';
import { MathLine, probTex, numberTex } from './MathLine';

const tex = String.raw;
const rounded = numberTex;
const factor = (n: number) => (n < 0 ? `(${n})` : String(n));
const vec = (v: Pair, p = 3) => tex`[${rounded(v[0], p)},\,${rounded(v[1], p)}]`;

export function QkvMath({
  v,
  zh,
  pick,
}: {
  v: Lens;
  zh: boolean;
  pick: (i: number, j: number) => void;
}) {
  const {
    query: i,
    source: j,
    matrices: { Q, K, V },
    causal,
    scaled,
  } = v;
  const table = readHead(v),
    r = table[i],
    q = Q[i],
    k = K[j],
    rel = r.scores[j];
  const mask = rel === -Infinity;
  const a = tex`a_{${i + 1},${j + 1}}`;
  const W = (m: Pair[]) =>
    tex`\begin{bmatrix}${m.map((p) => p.join('&')).join('\\\\')}\end{bmatrix}`;
  const rule = tex`A=\operatorname{softmax}_{\rm row}\left(${scaled ? tex`\frac{QK^\top}{\sqrt{d_k}}` : tex`QK^\top`}${causal ? '+M' : ''}\right),\quad H=AV`;
  const local = (en: string, cn: string) => (zh ? cn : en);
  return (
    <div className="qv-math">
      <p>
        {local(
          'Each row asks one question. Each column supplies one value. Pick any cell to trace it above. A dash means the mask blocked that route.',
          '一行对应一个提问的词，一列对应一个提供内容的词。点任意格子，上图就会追踪这条路径。横线表示这条路被掩码挡住。',
        )}
      </p>
      <div
        className="qv-map"
        role="group"
        aria-label={local('Attention weights by query and key', '按查询和键查看注意力权重')}
      >
        <span>Q ↓ K →</span>
        {tokens.map((t) => (
          <span lang="en" key={t}>
            {t}
          </span>
        ))}
        {table.map((row, y) => (
          <div className="qv-map-row" key={y}>
            <span lang="en">{tokens[y]}</span>
            {row.weights.map((w, x) => {
              const blocked = row.scores[x] === -Infinity;
              const label = blocked ? local('masked', '已遮住') : percent(w);
              return (
                <button
                  key={x}
                  type="button"
                  aria-label={`${tokens[y]} → ${tokens[x]} · ${label}`}
                  aria-pressed={y === i && x === j}
                  data-blocked={blocked}
                  onClick={() => pick(y, x)}
                  style={
                    blocked ? undefined : { backgroundColor: `rgba(85,103,255,${0.07 + 0.45 * w})` }
                  }
                >
                  {blocked ? '—' : label}
                </button>
              );
            })}
          </div>
        ))}
      </div>
      <MathLine
        zh={zh}
        label={local('One head, all four rows', '一个头，同时算四行')}
        rule={rule}
        value={tex`Q,K,V,H\in\mathbb{R}^{4\times2},\quad A\in\mathbb{R}^{4\times4}`}
      />
      <p>
        {local(
          'Use four distinct input rows of the identity matrix. A 1 selects a row of a weight matrix. The three matrices below are the editable parameters. Real token representations usually have many nonzero entries.',
          '把单位矩阵的四行当作四个词的输入。哪个位置是 1，就取权重矩阵的哪一行。下面三个矩阵里的数都可以在上图改。真实模型里的词向量通常有很多非零分量。',
        )}
      </p>
      <MathLine
        zh={zh}
        label={local('1 · Project the inputs', '1 · 把输入投影成三组向量')}
        rule={tex`X=I_4,\quad Q=XW_Q,\quad K=XW_K,\quad V=XW_V`}
        value={tex`W_Q=${W(Q)},\quad W_K=${W(K)},\quad W_V=${W(V)}`}
      />
      <MathLine
        zh={zh}
        label={`${local('2 · Match', '2 · 匹配')} · ${tokens[i]} → ${tokens[j]}`}
        rule={tex`q_{${i + 1}}k_{${j + 1}}^\top=${q[0]}\cdot${factor(k[0])}${q[1] < 0 ? '-' : '+'}${Math.abs(q[1])}\cdot${factor(k[1])}=${r.dots[j]}`}
        value={tex`s_{${i + 1},${j + 1}}=${scaled ? tex`\frac{${r.dots[j]}}{\sqrt 2}` : r.dots[j]}${mask ? tex`+(-\infty)=-\infty` : tex`\approx ${rounded(rel)}`}`}
      />
      <p>
        {causal
          ? local(
              'Future positions get a score of −∞ before softmax. Their exponentials are zero.',
              '先把未来位置的分数设为 −∞，再做 softmax。这样它们对应的指数项就是 0。',
            )
          : local(
              'Full attention lets every row use all four keys.',
              '全注意力下，每一行都能用四个键。',
            )}
      </p>
      <MathLine
        zh={zh}
        label={local('3 · Normalize along this row', '3 · 按行归一化')}
        rule={tex`a_{ij}=\frac{\exp(s_{ij})}{\sum_{\ell=1}^4\exp(s_{i\ell})}`}
        value={tex`${a}\approx\frac{${rounded(Math.exp(rel))}}{${r.scores.map((x) => rounded(Math.exp(x))).join('+')}}\approx${probTex(r.weights[j], 5)}`}
      />
      <MathLine
        zh={zh}
        label={local('4 · One contribution, then the whole sum', '4 · 先看这一项，再看整行的和')}
        rule={tex`${a}v_{${j + 1}}\approx ${probability(r.weights[j], 5, true)}\cdot${vec(V[j])}\approx${vec(r.terms[j], 5)}`}
        value={tex`h_{${i + 1}}=\sum_j a_{${i + 1},j}v_j\approx${r.terms.map((p) => vec(p)).join('+')}\approx${vec(r.out, 5)}`}
      />
      <p>
        {local(
          'Numbers on screen are rounded. The calculation keeps full precision and subtracts the largest allowed score before exponentiating. That common factor cancels in the ratio.',
          '显示值经过舍入。计算时保留浮点精度，取指数前先减去这一行可见分数的最大值。分子和分母多出的相同因子会约掉。',
        )}
      </p>
    </div>
  );
}

export function percent(n: number) {
  return n > 0 && n < 0.001 ? '<0.1%' : n < 1 && n > 0.999 ? '>99.9%' : (n * 100).toFixed(1) + '%';
}
