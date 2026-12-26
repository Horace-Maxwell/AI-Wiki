import { projectionAt, type ClusterFrame } from './boundary-study';
import {
  far,
  closest,
  alike,
  marginAt,
  walk,
  gini,
  GAMMA,
  type Margin,
  type Tree,
  type Line,
  type Mark,
  type Spot,
  type principal,
} from './classic-ml';
import { pair, number as v, aligned as lines, plus, par, probability as pct } from './worked';
import { sigmoid } from './lesson-nets';

const point = ([x, y]: Spot) => String.raw`(${v(x, 3)},${v(y, 3)})`;
export function logisticMath({ w, b }: Line, [x, y]: Spot) {
  const z = w[0] * x + w[1] * y + b;
  return {
    dot: pair(
      'z=w_1x+w_2y+b',
      lines(
        String.raw`z&\approx${v(w[0], 4)}\cdot ${par(x)}`,
        String.raw`&\quad${plus(w[1])}\cdot ${par(y)}`,
        String.raw`&\quad${plus(b)}`,
        String.raw`&\approx ${v(z)}`,
      ),
    ),
    chance: pair(String.raw`p=\dfrac{1}{1+e^{-z}}`, String.raw`p\approx ${pct(sigmoid(z), 6)}`),
    z,
  };
}
export function nearestMath(voters: Mark[], at: Spot) {
  const dot = voters[0]!,
    count = voters.filter((m) => m.side).length;
  const dx = dot.x - at[0],
    dy = dot.y - at[1];
  return {
    distance: pair(
      String.raw`d=\sqrt{\Delta x^2+\Delta y^2}`,
      lines(
        String.raw`\Delta x&\approx${v(dx)}`,
        String.raw`\Delta y&\approx${v(dy)}`,
        String.raw`d&\approx${v(far(dot, at))}`,
      ),
    ),
    vote: pair(
      String.raw`p_B=\dfrac{n_B}{k}`,
      String.raw`p_B=\dfrac{${count}}{${voters.length}}\approx${pct(count / voters.length)}`,
    ),
  };
}
export function treeMath(tree: Tree, at: Spot) {
  const node = walk(tree, at).at(-1)!,
    p = node.blue / node.count;
  return pair(
    lines(String.raw`p&=\dfrac{n_B}{n}`, 'G&=2p(1-p)'),
    lines(
      String.raw`p&=\dfrac{${node.blue}}{${node.count}}\approx${pct(p)}`,
      String.raw`G&\approx${v(gini(node.blue, node.count))}`,
    ),
  );
}
export function kernelMath(m: Margin, at: Spot) {
  const pulls = m.held
    .map((h) => {
      const k = alike(m.kind, [h.mark.x, h.mark.y], at);
      return { ...h, k, here: h.pull * k };
    })
    .sort((a, b) => Math.abs(b.here) - Math.abs(a.here));
  const group = (s: number) => pulls.reduce((a, h) => a + (h.mark.side === s ? h.here : 0), 0);
  const b = group(1),
    o = group(0);
  return {
    pulls,
    b,
    o,
    kernel: pulls.length
      ? pair(
          m.kind === 'line'
            ? String.raw`K(u,x)=u^\top x`
            : String.raw`K(u,x)=e^{-${GAMMA}\|u-x\|^2}`,
          lines(
            String.raw`K&\approx${v(pulls[0]!.k)}`,
            String.raw`a&\approx${v(pulls[0]!.pull)}`,
            String.raw`aK&\approx${v(pulls[0]!.here)}`,
          ),
        )
      : undefined,
    score: pair(
      String.raw`s=b+\sum_i a_iK(x_i,x)`,
      lines(
        String.raw`s&\approx${v(m.b)}`,
        String.raw`&\quad${plus(b)}${plus(o)}`,
        String.raw`&\approx${v(marginAt(m, at), 6)}`,
      ),
    ),
  };
}

export function clusterMath(marks: Mark[], frame: ClusterFrame, i: number) {
  const { centres, group, loss } = frame,
    dot = marks[i]!;
  const c = group?.[i] ?? closest(centres, dot);
  const here = centres[c]!,
    d2 = far(dot, here) ** 2;
  const own = marks.filter((_, j) => group?.[j] === c);
  const avg = own.length
    ? ([
        own.reduce((s, m) => s + m.x, 0) / own.length,
        own.reduce((s, m) => s + m.y, 0) / own.length,
      ] as Spot)
    : undefined;
  return {
    d2,
    c,
    avg,
    placement: pair(
      String.raw`d^2=\|x_i-\mu_j\|^2`,
      lines(
        String.raw`x_{${i + 1}}&\approx${point([dot.x, dot.y])}`,
        String.raw`\mu_{${c + 1}}&\approx${point(here)}`,
        String.raw`d^2&\approx${v(d2)}`,
      ),
    ),
    recenter: avg
      ? pair(
          String.raw`\bar x_j=\dfrac{1}{n_j}\sum_{i\in C_j}x_i`,
          lines(
            String.raw`n_{${c + 1}}&=${own.length}`,
            String.raw`\bar x_{${c + 1}}&\approx${point(avg)}`,
          ),
        )
      : undefined,
    objective:
      loss === undefined
        ? undefined
        : pair(String.raw`J=\sum_i\|x_i-\mu_{c_i}\|^2`, String.raw`J\approx ${v(loss, 5)}`),
  };
}
export function projectionMath(mark: Mark, axes: ReturnType<typeof principal>, pctDone: number) {
  const {
    middle: mu,
    way: u,
    sizes: [l1, l2],
  } = axes;
  const p = projectionAt(mark, mu, u, pctDone / 100);
  return {
    explained: pair(
      String.raw`r=\dfrac{\lambda_1}{\lambda_1+\lambda_2}`,
      lines(
        String.raw`\lambda_1&\approx${v(l1)}`,
        String.raw`\lambda_2&\approx${v(Math.max(0, l2))}`,
        String.raw`r&\approx${pct(l1 / (l1 + Math.max(0, l2)))}`,
      ),
    ),
    projected: pair(
      lines(
        String.raw`a&=u^\top(x-\mu)`,
        String.raw`\hat x&=\mu+au`,
        String.raw`x_t&=x+t(\hat x-x)`,
      ),
      lines(
        String.raw`x&\approx${point([mark.x, mark.y])}`,
        String.raw`t&=${v(pctDone / 100)}`,
        String.raw`x_t&\approx${point(p)}`,
        String.raw`\|x_t-x\|^2&\approx${v(far(mark, p) ** 2)}`,
      ),
    ),
    p,
  };
}
