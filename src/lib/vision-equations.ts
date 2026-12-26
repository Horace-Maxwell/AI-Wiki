import model from '../data/shape-cnn.json';
import { type Pick, patch } from './vision-study';
import {
  at,
  bias1,
  bias2,
  kernel1,
  kernel2,
  type Grid,
  type Slide,
  recognise,
  reach,
  SIZE,
  outSize,
} from './shape-cnn';
import { texProbability as p, texRounded as n } from './tex-number';

type Seen = ReturnType<typeof recognise>;
const line = (rule: string, value: string) => ({ rule, value });
const sum = (vs: number[]) => vs.reduce((a, v) => a + v, 0);
const products = (x: number[], y: number[]) => x.map((v, i) => v * y[i]!);
const v = (x: number) => n(x, 4);
const term = (x: number) => (x < 0 ? '-' : '+') + v(Math.abs(x));
const rows = (...xs: string[]) => String.raw`\begin{aligned}${xs.join('\\\\')}\end{aligned}`;
const list = (vs: number[]) => vs.map(v).join(',');
// Keep a line of the arithmetic visible on a small screen. Group by the
// order used by the classifier and include the signed bias separately.
const total = (vs: number[], bias: number, out: number) =>
  rows(
    ...vs.flatMap((a, i) =>
      i % 2 === 0 ? [String.raw`&${i === 0 ? v(a) : term(a)}${term(vs[i + 1]!)}`] : [],
    ),
    String.raw`&${term(bias)}\approx ${v(out)}`,
  );
export function visionMath(picture: Grid, seen: Seen, pick: Pick) {
  const { stage, map: k, r, c } = pick;
  if (stage === 'score') {
    const scores = seen.scores;
    const max = Math.max(...scores),
      num = Math.exp(scores[k]! - max),
      den = sum(scores.map((x) => Math.exp(x - max)));
    return {
      kind: 'score' as const,
      score: line(
        String.raw`s_k=b_k+\sum_{m=1}^{8}a_{km}`,
        total(seen.parts[k]!, model.out.b[k]!, scores[k]!),
      ),
      prob: line(
        rows('M&=\\max_j s_j', String.raw`p_k&=\dfrac{e^{s_k-M}}{\sum_j e^{s_j-M}}`),
        rows(
          'M&\\approx ' + v(max),
          String.raw`p_{${k + 1}}&\approx \dfrac{${n(num, 6)}}{${n(den, 6)}}`,
          String.raw`&\approx ${p(seen.shares[k]!, 6)}`,
        ),
      ),
      num,
      den,
    };
  }
  if (stage === 'pool1' || stage === 'pool2') {
    const window = patch(seen[stage === 'pool1' ? 'maps1' : 'maps2'][k]!, 2 * r, 2 * c, 2);
    const value = at(seen[stage][k]!, r, c);
    return {
      kind: 'pool' as const,
      window,
      value,
      maximum: line(
        String.raw`y=\max_{i,j\in\{1,2\}}X_{ij}`,
        rows(
          String.raw`X&\approx\begin{bmatrix}${list(window.slice(0, 2)).replace(',', '&')}\\${list(window.slice(2)).replace(',', '&')}\end{bmatrix}`,
          String.raw`y&\approx ${n(value, 5)}`,
        ),
      ),
    };
  }
  const first = stage === 'maps1',
    bias = (first ? bias1 : bias2)[k]!;
  const inputs = first ? [picture] : seen.pool1;
  const terms = inputs.map((grid, m) =>
    products(patch(grid, r, c, 3), first ? kernel1(k) : kernel2(k, m)),
  );
  const parts = terms.map(sum),
    before = at((first ? seen.raw1 : seen.raw2)[k]!, r, c),
    after = at(seen[stage][k]!, r, c);
  return {
    kind: 'filter' as const,
    terms,
    parts,
    bias,
    before,
    after,
    weighted: line(
      first ? String.raw`z=b+\sum_{i,j=1}^{3}X_{ij}K_{ij}` : String.raw`z=b+\sum_{m=1}^{6}a_m`,
      first
        ? rows(String.raw`z&\approx${v(parts[0]!)}${term(bias)}`, String.raw`&\approx${v(before)}`)
        : total(parts, bias, before),
    ),
    activation: line(String.raw`y=\max(0,z)`, String.raw`\max(0,${v(before)})\approx ${v(after)}`),
  };
}

/** k = 3, dilation d, symmetric zero padding p, stride s. Coordinates in
 * this equation are one-based in the padded image to match the figure. */
export function scanningMath(
  { stride: s, padding: p, dilation: d }: Slide,
  cell: [number, number],
  value: number,
) {
  const width = reach(3, d),
    start = cell.map((x) => x * s + 1);
  return {
    size: line(
      rows(String.raw`D&=2d+1`, String.raw`N&=1+\left\lfloor\dfrac{W+2p-D}{s}\right\rfloor`),
      rows(
        String.raw`D&=2\cdot${d}+1=${width}`,
        String.raw`N&=1+\left\lfloor\dfrac{${SIZE}+${2 * p}-${width}}{${s}}\right\rfloor`,
        String.raw`&=${outSize(SIZE, 3, { stride: s, padding: p, dilation: d })}`,
      ),
    ),
    pixel: line(
      rows(String.raw`A_{ij}&=P_{u+id,v+jd}`, String.raw`y&=\sum_{i,j=0}^{2}K_{ij}A_{ij}`),
      rows(String.raw`(u,v)&=(${list(start)})`, String.raw`y&\approx${n(value, 6)}`),
    ),
    start,
  };
}
