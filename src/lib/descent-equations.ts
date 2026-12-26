import {
  KEEP,
  KEEP2,
  KEEP_RMS,
  lands,
  rateAt,
  type Walker,
  type Step,
  type LandName,
  type Point,
  type Squeeze,
  type Fit,
  type Plan,
} from './descent-lab';
import { aligned as lines, pair, number as f, par, plus, signedPower } from './worked';

export function lossMath(name: LandName, p: Point) {
  const [x, y] = p,
    land = lands[name],
    grad = land.slope(p);
  const rule = {
    valley: 'L=0.05x^2+y^2',
    bend: lines(String.raw`q&=y-x^2`, String.raw`L&=0.2(1-x)^2+q^2`),
    saddle: lines('L&=0.5(y^2-x^2)', '&\\quad+0.08x^4'),
    bowls: lines('q&=(x+2)^2+y^2', 'L&=0.12x^2+0.3y^2', '&\\quad-0.3e^{-4q}'),
  }[name];
  const deriv = {
    valley: lines('L_x&=0.1x', 'L_y&=2y'),
    bend: lines('L_x&=-0.4(1-x)-4xq', 'L_y&=2q'),
    saddle: lines('L_x&=-x+0.32x^3', 'L_y&=y'),
    bowls: lines('a&=2.4e^{-4q}', 'L_x&=0.24x+a(x+2)', 'L_y&=0.6y+ay'),
  }[name];
  return {
    objective: pair(
      rule,
      lines('x&\\approx ' + f(x), 'y&\\approx ' + f(y), 'L&\\approx ' + f(land.f(p))),
    ),
    derivative: pair(deriv, lines('L_x&\\approx ' + f(grad[0]), 'L_y&\\approx ' + f(grad[1]))),
  };
}

export function scheduleMath(plan: Plan, base: number, t: number, T: number) {
  const rule =
    plan === 'same'
      ? String.raw`\eta_t=\eta`
      : plan === 'fall'
        ? lines(String.raw`a&=\pi(t-1)/T`, String.raw`\eta_t&=\tfrac12\eta(1+\cos a)`)
        : lines(
            String.raw`a&=t/(0.1T)`,
            String.raw`b&=(T-t+1)/(0.9T)`,
            String.raw`\eta_t&=\eta\min(1,a,b)`,
          );
  return pair(
    rule,
    lines(
      String.raw`t&=${t},\quad T=${T}`,
      String.raw`\eta&=${f(base)}`,
      String.raw`\eta_t&\approx${f(rateAt(plan, base, t - 1, T), 7)}`,
    ),
  );
}

export function updateMath(kind: Walker, now: Step, old: Step | undefined, t: number, i: 0 | 1) {
  const g = now.slope[i],
    m = now.m[i],
    v = now.v[i],
    rate = now.rate,
    prevM = old?.m[i] ?? 0,
    prevV = old?.v[i] ?? 0;
  const adam = kind === 'adam',
    momentum = kind === 'momentum' || kind === 'nesterov',
    square = kind === 'adagrad',
    adaptive = adam || square || kind === 'rmsprop';
  const beta = adam ? KEEP2 : KEEP_RMS;
  const speed =
    momentum || adam
      ? pair(
          adam ? String.raw`m_t=0.9m_{t-1}+0.1g_t` : String.raw`m_t=0.9m_{t-1}+g_t`,
          lines(
            String.raw`m_t&\approx${KEEP}\cdot${par(prevM)}`,
            adam ? String.raw`&\quad+0.1\cdot${par(g)}` : String.raw`&\quad${plus(g)}`,
            String.raw`&\approx${f(m, 6)}`,
          ),
        )
      : undefined;
  const acc = adaptive
    ? pair(
        square
          ? 'v_t=v_{t-1}+g_t^2'
          : lines(String.raw`v_t&=\beta v_{t-1}+(1-\beta)g_t^2`, String.raw`\beta&=${beta}`),
        lines(
          String.raw`v_t&\approx${square ? '' : beta + '\\cdot '}${f(prevV, 5)}`,
          String.raw`&\quad+${square ? '' : f(1 - beta) + '\\cdot '}${signedPower(g)}`,
          String.raw`&\approx${f(v, 6)}`,
        ),
      )
    : undefined;
  const corrected = (symbol: 'm' | 'v', value: number, b: number) =>
    pair(
      String.raw`\hat ${symbol}_t=\dfrac{${symbol}_t}{1-${b}^{t}}`,
      lines(
        String.raw`\hat ${symbol}_{${t}}&\approx\dfrac{${f(value)}}{1-${b}^{${t}}}`,
        String.raw`&\approx${f(value / (1 - b ** t), 6)}`,
      ),
    );
  const top = adam ? m / (1 - KEEP ** t) : kind === 'nesterov' ? g + KEEP * m : momentum ? m : g;
  const den = adam ? v / (1 - KEEP2 ** t) : v;
  const move = pair(
    adaptive
      ? String.raw`\Delta=-\eta_t\dfrac{${adam ? '\\hat m_t' : 'g_t'}}{\sqrt{${adam ? '\\hat v_t' : 'v_t'}}+\epsilon}`
      : String.raw`\Delta=-\eta_t ${kind === 'nesterov' ? '(g_t+0.9m_t)' : momentum ? 'm_t' : 'g_t'}`,
    lines(
      ...(kind === 'nesterov'
        ? [String.raw`g_t&\approx${f(g)}`, String.raw`0.9m_t&\approx${f(KEEP * m)}`]
        : []),
      ...(adaptive
        ? [
            String.raw`d&\approx\sqrt{${f(den)}}+10^{-8}`,
            String.raw`&\approx${f(Math.sqrt(den) + 1e-8, 7)}`,
          ]
        : []),
      String.raw`\eta_t&\approx ${f(rate, 6)}`,
      String.raw`\Delta&\approx-\eta_t\cdot${adaptive ? String.raw`\dfrac{${f(top)}}{d}` : par(top)}`,
      String.raw`&\approx${f(now.move[i], 7)}`,
    ),
  );
  const coord = i === 0 ? 'x' : 'y';
  const position = pair(
    String.raw`${coord}_t=${coord}_{t-1}+\Delta`,
    lines(
      String.raw`${coord}_{${t}}&\approx ${f(now.at[i])}`,
      String.raw`&\quad${plus(now.move[i], 6)}`,
      String.raw`&\approx ${f(now.to[i], 6)}`,
    ),
  );
  return {
    speed,
    acc,
    correctM: adam ? corrected('m', m, KEEP) : undefined,
    correctV: adam ? corrected('v', v, KEEP2) : undefined,
    move,
    position,
    top,
    den,
  };
}

export function curveMath(
  fitted: Fit,
  kind: Squeeze,
  strength: number,
  training: number,
  bump: number,
  center: number,
) {
  const norm1 = fitted.w.reduce((a, x) => a + Math.abs(x), 0),
    norm2 = fitted.w.reduce((a, x) => a + x * x, 0);
  const lambda1 = kind === 'absolute' ? strength : 0,
    lambda2 = kind === 'square' ? strength : 1e-7;
  const penalty = lambda1 * norm1 + lambda2 * norm2;
  return {
    objective: pair(
      lines(
        String.raw`J&=\mathrm{MSE}+R`,
        String.raw`R&=\lambda_1\sum_j|w_j|`,
        String.raw`&\quad+\lambda_2\sum_jw_j^2`,
      ),
      lines(
        String.raw`\lambda_1&=${f(lambda1, 6)},\quad\lambda_2=${f(lambda2, 6)}`,
        String.raw`R&\approx${f(penalty, 6)}`,
        String.raw`J&\approx${f(training + penalty, 6)}`,
      ),
    ),
    kernel: pair(
      lines(
        String.raw`q_j&=\frac{x-c_j}{0.16}`,
        String.raw`\phi_j(x)&=e^{-q_j^2/2}`,
        String.raw`\hat y&=b+\sum_{j=1}^{15}w_j\phi_j(x)`,
      ),
      lines(
        String.raw`c_{${bump + 1}}&\approx${f(center)}`,
        String.raw`\phi_{${bump + 1}}(c_{${bump + 1}})&=1`,
        String.raw`w_{${bump + 1}}&\approx${f(fitted.w[bump]!, 6)}`,
      ),
    ),
    penalty,
  };
}
