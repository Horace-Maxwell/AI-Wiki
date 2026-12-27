import { tokens, type Lens } from './qkv-lens';
import type { Locale } from './types';

// Only bounded, finite coordinates from this board. Never interpolate
// executable text from the address, a translation or the code editor.
export function headProgram(v: Lens, locale: Locale) {
  const zh = locale === 'zh';
  const {
    matrices: { Q, K, V },
  } = v;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const rows = (m: number[][]) => JSON.stringify(m).replaceAll('],[', '], [');
  return `from math import exp, sqrt

words = ${JSON.stringify(tokens)}
i = ${v.query}  # ${t('Query index, starting at zero', '查询位置，从 0 开始')}
causal = ${v.causal ? 'True' : 'False'}
scaled = ${v.scaled ? 'True' : 'False'}

# ${t('The input X is the identity, so X @ W selects rows of W.', '输入 X 是单位矩阵，所以 X @ W 直接取 W 的行。')}
Q = ${rows(Q)}
K = ${rows(K)}
V = ${rows(V)}

# ${t('1. Compare one query with every key.', '1. 用一个查询跟每个键做点积。')}
q = Q[i]
scale = sqrt(len(q)) if scaled else 1
scores = []
for j, key in enumerate(K):
    dot = sum(a*b for a, b in zip(q, key))
    score = dot / scale
    if causal and j > i:
        score = float("-inf")
    scores.append(score)

# ${t('2. Subtract a common offset before exponentiating.', '2. 先减去共同的最大值，再取指数。')}
peak = max(scores)
mass = [exp(s - peak) for s in scores]
weights = [m / sum(mass) for m in mass]

# ${t('3. Accumulate one output coordinate at a time.', '3. 对每一个输出分量分别做加权和。')}
out = []
for col in zip(*V):
    out.append(sum(w*x for w, x in zip(weights, col)))

print(words[i], "→", [round(p, 6) for p in weights])
print([round(x, 6) for x in out])`;
}
