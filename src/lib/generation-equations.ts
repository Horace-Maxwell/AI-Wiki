import { pair, aligned as rows, number as v, probability as p, par, plus } from './worked';
import { CLOUD, noiseIn, type Sample, type steered } from './generate-lab';
import { type Spot } from './classic-ml';
import { redrawLoss, tidyLoss, SIZE } from './shape-vae';
import type { reverseParts } from './generation-study';

const t = String.raw;
const axes = ['x', 'y'];
const xy = (name: string, data: readonly number[]) =>
  rows(...data.map((x, i) => t`${name}_{${axes[i]}}&\approx ${v(x)}`));

/** Inspect a single forward sample at the chosen time. The same epsilon is reused
 * for the scrubber, so neighbouring frames aren't fresh transitions of a Markov chain. */
export function forwardExample(k: number, m: Sample, noise: Spot, at: Spot) {
  const a = Math.sqrt(k),
    b = Math.sqrt(1 - k);
  return {
    weights: pair(
      rows(t`a&=\sqrt{A}`, t`b&=\sqrt{1-A}`),
      rows(t`A&\approx ${p(k)}`, t`a&\approx ${v(a)}`, t`b&\approx ${v(b)}`),
    ),
    move: pair(
      t`x_t=a x_0+b\epsilon`,
      rows(
        t`x_{t,x}&\approx ${v(a, 4)}\cdot ${par(m.x)}`,
        t`&\quad +${v(b, 4)}\cdot ${par(noise[0]!)}`,
        t`&\approx ${v(at[0])}`,
        t`x_{t,y}&\approx ${v(at[1])}`,
      ),
    ),
  };
}

/** Track the largest pre-guidance posterior mass. Every component shares a
 * covariance and a prior, so both normalization constants cancel. */
export function cloudExample(
  k: number,
  at: Spot,
  seen: ReturnType<typeof steered>,
  m: Sample,
  index: number,
  strength: number,
) {
  const a = Math.sqrt(k),
    tau = CLOUD,
    variance = k * tau ** 2 + 1 - k;
  const r = [at[0] - a * m.x, at[1] - a * m.y];
  const score = -((r[0]! ** 2 + r[1]! ** 2) / (2 * variance));
  const pull = (a * tau ** 2) / variance;
  const adjusted = [m.x + pull * r[0]!, m.y + pull * r[1]!];
  const noise = noiseIn(at, seen.guess, k);
  return {
    score,
    adjusted,
    variance,
    noise,
    cloud: pair(
      rows(t`V&=A\tau^2+1-A`, t`r_i&=x_t-\sqrt A\,c_i`),
      rows(
        t`\tau&=${v(tau)}`,
        t`A&\approx ${p(k)}`,
        t`V&\approx ${v(variance)}`,
        t`r_{i,x}&\approx ${v(r[0]!)}`,
        t`r_{i,y}&\approx ${v(r[1]!)}`,
      ),
    ),
    weight: pair(
      rows(t`s_i&=-\frac{\|r_i\|^2}{2V}`, t`w_i&=\frac{e^{s_i}}{\sum_j e^{s_j}}`),
      rows(t`s_i&\approx ${v(score)}`, t`w_i&\approx ${p(seen.weights[index]!)}`),
    ),
    adjust: pair(
      rows(t`d&=\frac{\sqrt A\,\tau^2}{V}`, t`m_i&=c_i+d r_i`, t`u&=\sum_j w_j m_j`),
      rows(
        t`d&\approx ${v(pull)}`,
        t`m_{i,x}&\approx ${v(adjusted[0]!)}`,
        t`m_{i,y}&\approx ${v(adjusted[1]!)}`,
        t`u_x&\approx ${v(seen.plain[0])}`,
        t`u_y&\approx ${v(seen.plain[1])}`,
      ),
    ),
    guide: seen.own
      ? pair(
          t`\hat x_0=u+g(h-u)`,
          rows(
            t`g&=${v(strength)}`,
            t`h_x&\approx ${v(seen.own[0])}`,
            t`h_y&\approx ${v(seen.own[1])}`,
            t`\hat x_{0,x}&\approx ${v(seen.guess[0])}`,
            t`\hat x_{0,y}&\approx ${v(seen.guess[1])}`,
          ),
        )
      : undefined,
    invert: pair(
      t`\hat\epsilon=\frac{x_t-\sqrt A\,\hat x_0}{\sqrt{1-A}}`,
      xy(t`\hat\epsilon`, noise),
    ),
  };
}

export function reverseExample(
  k: number,
  before: number,
  pieces: NonNullable<ReturnType<typeof reverseParts>>,
  fresh: boolean,
  next: Spot,
) {
  const { clean, direction, sigma } = pieces;
  return {
    fresh: pair(
      rows(t`R&=\frac{1-B}{1-A}`, t`\sigma&=\eta\sqrt{R(1-A/B)}`),
      rows(
        t`A&\approx ${p(k)}`,
        t`B&\approx ${p(before)}`,
        t`\eta&=${Number(fresh)}`,
        t`\sigma&\approx ${v(sigma)}`,
      ),
    ),
    move: pair(
      rows(
        t`a&=\sqrt B`,
        t`b&=\sqrt{1-B-\sigma^2}`,
        t`x_{t-1}&=a\hat x_0+b\hat\epsilon`,
        t`&\quad+\sigma z`,
      ),
      rows(
        t`a&\approx ${v(clean)}`,
        t`b&\approx ${v(direction)}`,
        t`x_{t-1,x}&\approx ${v(next[0])}`,
        t`x_{t-1,y}&\approx ${v(next[1])}`,
      ),
    ),
  };
}

/** Non-saturating generator objective. Use the model's softplus at the original
 * logit even when converting the probability back into a log would underflow. */
export function contestExample(logit: number, loss: number) {
  const d = 1 / (1 + Math.exp(-logit));
  return {
    score: pair(
      t`D(G(z))=\frac{1}{1+e^{-\ell}}`,
      rows(t`\ell&\approx ${v(logit)}`, t`D&\approx ${p(d)}`),
    ),
    loss: pair(
      rows(
        t`L_G&=-\ln D(G(z))`,
        t`&=\ln(1+e^{-\ell})`,
        t`\frac{\partial L_G}{\partial\ell}&=D(G(z))-1`,
      ),
      rows(t`L_G&\approx ${v(loss)}`, t`\frac{\partial L_G}{\partial\ell}&\approx ${v(d - 1)}`),
    ),
  };
}

export function travelExample(start: readonly number[], end: readonly number[], time: number) {
  const u = time / 100;
  return pair(
    t`z=a+u(b-a)`,
    rows(
      t`u&=${v(u)}`,
      t`z_x&\approx ${v(start[0]!, 4)}${plus(u)}` + t`\cdot ${par(end[0]! - start[0]!)}`,
      t`&\approx ${v(start[0]! + u * (end[0]! - start[0]!))}`,
      t`z_y&\approx ${v(start[1]! + u * (end[1]! - start[1]!))}`,
    ),
  );
}

export function latentOffset(at: Spot, mean: Spot, spread: Spot) {
  return pair(
    t`d_i=\frac{z_i-\mu_i}{\sigma_i}`,
    xy(
      'd',
      at.map((z, i) => (z - mean[i]!) / spread[i]!),
    ),
  );
}

/** Distinguish the image drawn at the live cursor from scoring at the mean. */
export function pixelExample(
  input: readonly number[],
  out: readonly number[],
  mean: readonly number[],
  pixel: number,
) {
  const i = input[pixel]!,
    o = out[pixel]!,
    q = Math.min(1 - 1e-12, Math.max(1e-12, o));
  const mae = out.reduce((s, x, j) => s + Math.abs(input[j]! - x), 0) / input.length;
  const local = redrawLoss([i], [o]),
    total = redrawLoss(input, out);
  const baseline = redrawLoss(input, input),
    fixed = redrawLoss(input, mean);
  return {
    mae,
    local,
    baseline,
    fixed,
    total,
    difference: pair(
      rows(t`d_i&=|x_i-y_i|`, t`\mathrm{MAE}&=\frac1N\sum_j d_j`),
      rows(
        t`x_i&\approx ${p(i)}`,
        t`y_i&\approx ${p(o)}`,
        t`d_i&\approx ${v(Math.abs(i - o))}`,
        t`N&=${SIZE ** 2}`,
        t`\mathrm{MAE}&\approx ${v(mae)}`,
      ),
    ),
    cross: pair(
      rows(t`\ell_i&=-x_i\ln q_i`, t`&\quad-(1-x_i)\ln(1-q_i)`, t`C(x,y)&=\sum_j\ell_j`),
      rows(t`q_i&\approx ${p(q)}`, t`\ell_i&\approx ${v(local)}`, t`C(x,y)&\approx ${v(total)}`),
    ),
    excess: pair(
      rows(t`y_\mu&=f(\mu)`, t`\Delta&=C(x,y_\mu)-C(x,x)`),
      rows(
        t`C(x,y_\mu)&\approx ${v(fixed)}`,
        t`C(x,x)&\approx ${v(baseline)}`,
        t`\Delta&\approx ${v(fixed - baseline)}`,
      ),
    ),
  };
}

export function priorExample(middle: readonly number[], spread: readonly number[]) {
  const kl = tidyLoss(middle, spread);
  const parts = middle.map((m, i) => tidyLoss([m], [spread[i]!]));
  return {
    kl,
    parts,
    divergence: pair(
      rows(
        t`q&=\mathcal N(\mu,\mathrm{diag}(\sigma^2))`,
        t`P&=\mathcal N(0,I)`,
        t`2K_i&=\mu_i^2+\sigma_i^2-1`,
        t`&\quad-2\ln \sigma_i`,
        t`D_{\rm KL}(q\|P)&=K_1+K_2`,
      ),
      rows(
        t`\mu_1&\approx ${v(middle[0]!)}`,
        t`\sigma_1&\approx ${v(spread[0]!)}`,
        t`K_1&\approx ${v(parts[0]!)}`,
        t`K_2&\approx ${v(parts[1]!)}`,
        t`D_{\rm KL}&\approx ${v(kl)}`,
      ),
    ),
  };
}
