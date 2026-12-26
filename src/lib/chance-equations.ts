import { update, see, move, type Check, type Chain, type Seen, type follow } from './chance-lab';
import { pair, aligned as lines, probability as p, number as n } from './worked';
const factor = (a: number) => p(a, 5, true);
export function bayesMath(q: Check, positive: boolean) {
  const { before, hit, alarm } = q,
    a = positive ? hit : 1 - hit,
    b = positive ? alarm : 1 - alarm;
  const { yes, no, after } = update(q, positive);
  if (after === undefined) return;
  const sign = positive ? '+' : '-';
  return {
    contributions: pair(
      lines(String.raw`A&=P(H)P(${sign}\mid H)`, String.raw`B&=P(\bar H)P(${sign}\mid\bar H)`),
      lines(
        String.raw`A&\approx${factor(before)}\cdot${factor(a)}`,
        String.raw`&\approx${p(yes, 6)}`,
        String.raw`B&\approx${factor(1 - before)}\cdot ${factor(b)}`,
        String.raw`&\approx${p(no, 6)}`,
      ),
    ),
    share: pair(
      String.raw`P(H\mid${sign})=\dfrac{A}{A+B}`,
      lines(
        String.raw`&\approx\dfrac{${p(yes, 6)}}{${n(yes + no, 6)}}`,
        String.raw`&\approx ${p(after, 6)}`,
      ),
    ),
  };
}
export function gardenMath(den: number, prob: number | undefined) {
  if (!(den > 0) || prob === undefined) return;
  return pair(
    String.raw`P(Q\mid E)=\dfrac{P(Q\cap E)}{P(E)}`,
    lines(
      String.raw`&\approx\dfrac{${n(prob * den, 7)}}{${n(den, 7)}}`,
      String.raw`&\approx${p(prob, 6)}`,
    ),
  );
}
type Pair = [number, number];
export function weatherMath(c: Chain, days: Seen, day: number, path: ReturnType<typeof follow>) {
  const t = day + 1,
    prior = path.now[day - 1],
    guess = path.guess[day]!,
    result = path.now[day]!;
  const likelihood = [see(c, 0, days[day]), see(c, 1, days[day])] as Pair;
  // With no observation both likelihoods equal 1. Preserve that identity even
  // when the two floating-point predictions add to 1.0000000000000002.
  const weights = likelihood.map((x, s) => x * guess[s]!) as Pair;
  // Work backwards with the same recurrence as follow, keeping absolute
  // likelihoods for the displayed 7-day example (no scaling is needed here).
  let beta: Pair = [1, 1];
  for (let j = days.length - 1; j > day; j--) {
    const f = beta;
    beta = [0, 1].map(
      (s) => move(c, s, 0) * see(c, 0, days[j]) * f[0] + move(c, s, 1) * see(c, 1, days[j]) * f[1],
    ) as Pair;
  }
  const massD = result[0] * beta[0],
    massR = result[1] * beta[1];
  return {
    weights,
    beta,
    massD,
    massR,
    forecast: prior
      ? pair(
          lines(String.raw`q_t&=(1-p_{t-1})(1-s)`, String.raw`&\quad+p_{t-1}s`),
          lines(
            String.raw`q_{${t}}&\approx${factor(prior[0])}\cdot${factor(1 - c.stay)}`,
            String.raw`&\quad+${factor(prior[1])}\cdot${factor(c.stay)}`,
            String.raw`&\approx${p(guess[1], 6)}`,
          ),
        )
      : pair(String.raw`q_1=P(R_1)`, String.raw`q_1=${p(c.first, 5)}`),
    weigh: pair(
      lines(String.raw`w_R&=q_t\ell_R`, String.raw`w_D&=(1-q_t)\ell_D`),
      lines(
        ...([1, 0] as const).flatMap((s) => [
          String.raw`w_${s ? 'R' : 'D'}&\approx ${factor(guess[s])}\cdot${factor(likelihood[s])}`,
          String.raw`&\approx ${p(weights[s], 6)}`,
        ]),
      ),
    ),
    normalize: pair(
      String.raw`p_t=\dfrac{w_R}{w_R+w_D}`,
      lines(
        String.raw`p_{${t}}&\approx\dfrac{${p(weights[1], 6)}}{${days[day] === undefined ? 1 : n(weights[0] + weights[1], 6)}}`,
        String.raw`&\approx${p(result[1], 6)}`,
      ),
    ),
    later: pair(
      lines(
        String.raw`a&=p_t\beta_R`,
        String.raw`b&=(1-p_t)\beta_D`,
        String.raw`p_t^*&=\dfrac{a}{a+b}`,
      ),
      lines(
        String.raw`\beta_R&\approx${p(beta[1], 6)}`,
        String.raw`\beta_D&\approx${p(beta[0], 6)}`,
        String.raw`p_{${t}}^*&\approx\dfrac{${p(massR, 6)}}{${n(massD + massR, 6)}}`,
        String.raw`&\approx${p(path.later[day]![1], 6)}`,
      ),
    ),
  };
}
