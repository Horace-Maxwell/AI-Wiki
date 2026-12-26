import { WIDE, MUD, type Ground, type Plan, type FrontierEntry, guess, turn } from './search-lab';
import { type simulatedGame } from './path-study';
import { pair, aligned as lines, number as v } from './worked';
export function pathMath(
  ground: Ground[],
  path: number[],
  entry: FrontierEntry,
  goal: number,
  plan: Plan,
) {
  const { cell, g } = entry;
  const h = guess(cell, goal),
    i = entry.order + 1;
  const dx = Math.abs((cell % WIDE) - (goal % WIDE)),
    dy = Math.abs(Math.floor(cell / WIDE) - Math.floor(goal / WIDE));
  const mud = path.slice(1).filter((c) => ground[c] === 2).length,
    dry = path.length - 1 - mud;
  const byStep = plan === 'dfs' || plan === 'bfs';
  const score =
    plan === 'astar' ? g + h : plan === 'ucs' ? g : plan === 'greedy' ? h : plan === 'dfs' ? -i : i;
  const rule = byStep
    ? plan === 'bfs'
      ? 'f=i'
      : 'f=-i'
    : plan === 'ucs'
      ? 'f=g'
      : plan === 'greedy'
        ? 'f=h'
        : 'f=g+h';
  return {
    cost: pair(String.raw`g=n_1+${MUD}n_${MUD}`, String.raw`g=${dry}+${MUD}\cdot${mud}=${g}`),
    estimate: pair(String.raw`h=|\Delta x|+|\Delta y|`, String.raw`h=${dx}+${dy}=${h}`),
    priority: pair(rule, plan === 'astar' ? String.raw`f=${g}+${h}=${score}` : 'f=' + score),
    g,
    h,
    score,
    dry,
    mud,
    dx,
    dy,
  };
}

export function treeMath(
  board: string,
  child: Map<number, number>,
  value: number,
  visited: number,
  pruned: number,
) {
  const op = turn(board) === 'X' ? '\\max' : '\\min';
  const values = [...child.values()];
  return {
    minimax: pair(
      String.raw`V(s)=${op}_{a}V(s_a)`,
      lines(
        String.raw`V(s)&=${op}\{${[...new Set(values)].sort((a, b) => a - b).join(',')}\}`,
        '&=' + value,
      ),
    ),
    saved: pair(
      String.raw`S=1-\frac{N_{\alpha\beta}}{N_{\rm full}}`,
      lines(
        String.raw`S&=1-\dfrac{${pruned}}{${visited}}`,
        String.raw`&\approx${v(100 * (1 - pruned / visited), 2)}\%`,
      ),
    ),
  };
}
export function trialMath(data: NonNullable<ReturnType<typeof simulatedGame>>, trial: number) {
  const { before, votes, reward, newRate } = data;
  const sum = (before?.rate ?? 0) * votes;
  return {
    bonus: before
      ? pair(
          lines(String.raw`b&=1.4\sqrt{\dfrac{\ln N}{n}}`, 'U&=Q+b'),
          lines(
            String.raw`N&=${trial - 1},\quad n=${votes}`,
            String.raw`U&\approx${v(before.rate, 4)}+${v(before.bonus, 4)}`,
            String.raw`&\approx${v(before.rate + before.bonus, 6)}`,
          ),
        )
      : undefined,
    mean: pair(
      String.raw`Q'=\dfrac{W+r}{n+1}`,
      lines(
        String.raw`Q'&=\dfrac{${v(sum, 1)}+${reward}}{${votes}+1}`,
        String.raw`&\approx${v(newRate, 6)}`,
      ),
    ),
  };
}
