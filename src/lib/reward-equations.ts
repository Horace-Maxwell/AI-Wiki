import { type World, type Rule, type Try, type pull, softmax } from './rl-lab';
import { components } from './reward-study';
import { pair, aligned as lines, number as f, par, probability, plus } from './worked';
export function actionMath(world: World, previous: number[], s: number, a: number, each: number[]) {
  const branch = components(world, previous, s, a);
  return {
    branch,
    partial: branch.map((o, i) =>
      pair(
        String.raw`c_${i + 1}=p_${i + 1}(r_${i + 1}+\gamma V_${i + 1})`,
        lines(
          String.raw`p_${i + 1}&=${f(o.chance)}`,
          String.raw`r_${i + 1}&=${f(o.reward)}`,
          String.raw`\gamma V_${i + 1}&\approx${f(world.discount)}\cdot${par(o.future)}`,
          String.raw`c_${i + 1}&\approx${f(o.term, 6)}`,
        ),
      ),
    ),
    sum: pair(
      String.raw`Q(s,a)=\sum_{i=1}^{${branch.length}}c_i`,
      lines(
        ...branch.map((o, i) =>
          i === 0 ? String.raw`Q&\approx${f(o.term)}` : String.raw`&\quad${plus(o.term, 5)}`,
        ),
        String.raw`&\approx${f(each[a]!, 6)}`,
      ),
    ),
    best: pair(
      String.raw`V_{\rm new}(s)=\max_a Q(s,a)`,
      String.raw`V_{\rm new}\approx ${f(Math.max(...each), 6)}`,
    ),
  };
}
export function tdMath(mode: Rule, discount: number, last: Try & { rate: number }) {
  const { future, reward, target, before, after, rate, done } = last;
  return {
    target: done
      ? pair('Y=r', 'Y=' + f(reward))
      : pair(
          mode === 'q' ? String.raw`Y=r+\gamma\max_b Q(s',b)` : String.raw`Y=r+\gamma Q(s',a')`,
          lines(
            String.raw`Y&\approx${f(reward)}`,
            String.raw`&\quad+${f(discount)}\cdot${par(future)}`,
            String.raw`&\approx${f(target, 6)}`,
          ),
        ),
    error: pair(
      String.raw`\delta=Y-Q(s,a)`,
      lines(
        String.raw`\delta&\approx${f(target)}-${par(before)}`,
        String.raw`&\approx${f(target - before, 6)}`,
      ),
    ),
    value: pair(
      String.raw`Q_{\rm new}=Q(s,a)+\alpha\delta`,
      lines(
        String.raw`Q_{\rm new}&\approx${f(before)}`,
        String.raw`&\quad+${f(rate)}\cdot${par(target - before)}`,
        String.raw`&\approx${f(after, 6)}`,
      ),
    ),
  };
}
export function armMath(d: ReturnType<typeof pull> & { speed: number }) {
  const { base, won, arm, speed, chances, before, after } = d;
  const current = softmax(after);
  return {
    bias: pair(
      String.raw`A=r-\bar r_{\rm old}`,
      String.raw`A\approx${won}-${f(base)}\approx${f(won - base, 6)}`,
    ),
    prefs: before.map((z, i) => {
      const action = Number(i === arm);
      const change = speed * (won - base) * (action - chances[i]!);
      return pair(
        lines(
          String.raw`I_${i + 1}&=${action}`,
          String.raw`\Delta_${i + 1}&=\eta A(I_${i + 1}-p_${i + 1})`,
        ),
        lines(
          String.raw`\eta&=${f(speed)}`,
          String.raw`p_${i + 1}&\approx ${probability(chances[i]!, 6)}`,
          String.raw`\Delta_${i + 1}&\approx${f(change, 6)}`,
          String.raw`z'_${i + 1}&\approx${f(z)}${plus(change, 5)}`,
          String.raw`&\approx${f(after[i]!, 6)}`,
        ),
      );
    }),
    next: pair(
      String.raw`p'_i=\dfrac{e^{z'_i}}{\sum_j e^{z'_j}}`,
      lines(...current.map((p, i) => String.raw`p'_${i + 1}&\approx${probability(p, 6)}`)),
    ),
  };
}
