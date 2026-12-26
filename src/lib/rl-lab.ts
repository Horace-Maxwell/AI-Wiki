/** Learning to act on a small grid: planning with a known map, and learning by trying. */
import { seeded } from './lesson-nets';

export const COLS = 7;
export const ROWS = 5;
export type Tile = 'open' | 'wall' | 'goal' | 'pit';
/** Up, right, down, left. */
export const moves = [
  [-1, 0],
  [0, 1],
  [1, 0],
  [0, -1],
] as const;
export type World = {
  tiles: Tile[];
  start: number;
  /** Chance of sliding to either side instead of going where it meant to, both sides together. */
  slip: number;
  step: number;
  goal: number;
  pit: number;
  discount: number;
};
export const layouts = {
  bridge: ['.......', '.......', '.......', 'SPPPPPG', '.......'],
  room: ['...#...', '...#.P.', '.......', '.P.#..G', 'S..#...'],
  empty: ['.......', '.......', '...#...', '.......', 'S.....G'],
} as const;
export type LayoutName = keyof typeof layouts;
export function readLayout(name: LayoutName) {
  const text = layouts[name].join('');
  return {
    tiles: [...text].map((c): Tile =>
      c === '#' ? 'wall' : c === 'G' ? 'goal' : c === 'P' ? 'pit' : 'open',
    ),
    start: text.indexOf('S'),
  };
}
export const ends = (w: World, s: number) => w.tiles[s] === 'goal' || w.tiles[s] === 'pit';
/** Where a push in one direction leads: into a wall or the edge means staying put. */
export function land(w: World, s: number, a: number) {
  const r = Math.floor(s / COLS) + moves[a]![0];
  const c = (s % COLS) + moves[a]![1];
  if (r < 0 || c < 0 || r >= ROWS || c >= COLS) return s;
  const to = r * COLS + c;
  return w.tiles[to] === 'wall' ? s : to;
}
export const reward = (w: World, to: number) =>
  w.step + (w.tiles[to] === 'goal' ? w.goal : w.tiles[to] === 'pit' ? w.pit : 0);
/** What may happen for one action: where it lands, how likely, and the reward. */
export const outcomes = (w: World, s: number, a: number) =>
  (
    [
      [a, 1 - w.slip],
      [(a + 1) % 4, w.slip / 2],
      [(a + 3) % 4, w.slip / 2],
    ] as const
  )
    .filter(([, p]) => p > 0)
    .map(([dir, chance]) => {
      const to = land(w, s, dir);
      return { dir, to, chance, reward: reward(w, to) };
    });
export const actionValue = (w: World, values: readonly number[], s: number, a: number) =>
  outcomes(w, s, a).reduce(
    (sum, o) => sum + o.chance * (o.reward + w.discount * (ends(w, o.to) ? 0 : values[o.to]!)),
    0,
  );
/** The one best move, or undefined while several are equally good. */
export const clearBest = (values: readonly number[]) => {
  const top = Math.max(...values);
  const best = values.flatMap((v, i) => (v > top - 1e-9 ? [i] : []));
  return best.length === 1 ? best[0] : undefined;
};
export const active = (w: World, s: number) => w.tiles[s] !== 'wall' && !ends(w, s);
/** One sweep of value iteration: every square looks one step ahead at the old values. */
export const sweep = (w: World, values: readonly number[]) =>
  values.map((_, s) =>
    active(w, s) ? Math.max(...moves.map((_, a) => actionValue(w, values, s, a))) : 0,
  );
export function solve(w: World, limit = 2000) {
  const all = [w.tiles.map(() => 0)];
  while (all.length < limit) {
    const next = sweep(w, all.at(-1)!);
    const change = Math.max(...next.map((v, i) => Math.abs(v - all.at(-1)![i]!)));
    all.push(next);
    if (change < 1e-6) break;
  }
  return all;
}

// --- Learning without the map. ---
export type Rule = 'q' | 'sarsa';
export type Learner = {
  q: number[][];
  /** Zero is a valid estimate, so count attempts separately. */
  tries: number[][];
  random: () => number;
  /** Total reward of every finished try. */
  returns: number[];
  s: number;
  a: number;
  /** Whether the move already chosen for the next step was a random one. */
  wild: boolean;
  sum: number;
  steps: number;
};
export type Try = {
  s: number;
  a: number;
  to: number;
  reward: number;
  before: number;
  target: number;
  after: number;
  done: boolean;
  explored: boolean;
  actual: number;
  future: number;
  next: number;
  nextValues: number[];
  cutoff: boolean;
};
export const newLearner = (w: World, start: number, seed = 1): Learner => ({
  q: w.tiles.map(() => [0, 0, 0, 0]),
  tries: w.tiles.map(() => [0, 0, 0, 0]),
  random: seeded(seed),
  returns: [],
  s: start,
  a: -1,
  wild: false,
  sum: 0,
  steps: 0,
});
export const bestOf = (values: readonly number[]) => values.indexOf(Math.max(...values));
function choose(l: Learner, s: number, explore: number) {
  if (l.random() < explore) return { a: Math.floor(l.random() * 4), explored: true };
  const top = Math.max(...l.q[s]!);
  const ties = [0, 1, 2, 3].filter((a) => l.q[s]![a] === top);
  return { a: ties[Math.floor(l.random() * ties.length)]!, explored: false };
}
/** One step of experience; changes the learner and returns what happened. */
export function tryStep(
  w: World,
  l: Learner,
  start: number,
  rule: Rule,
  rate: number,
  explore: number,
): Try {
  const picked = l.a < 0 ? choose(l, l.s, explore) : { a: l.a, explored: l.wild };
  const { s } = l;
  const { a } = picked;
  let dice = l.random();
  const options = outcomes(w, s, a);
  const hit = options.find((o) => (dice -= o.chance) < 0) ?? options.at(-1)!;
  const done = ends(w, hit.to);
  let next = -1;
  if (!done && rule === 'sarsa') {
    const chosen = choose(l, hit.to, explore);
    next = chosen.a;
    l.wild = chosen.explored;
  }
  const future = done ? 0 : rule === 'q' ? Math.max(...l.q[hit.to]!) : l.q[hit.to]![next]!;
  const before = l.q[s]![a]!;
  const target = hit.reward + w.discount * future;
  const after = before + rate * (target - before);
  const nextValues = [...l.q[hit.to]!];
  const cutoff = !done && l.steps + 1 >= 200;
  l.q[s]![a] = after;
  l.tries[s]![a] = l.tries[s]![a]! + 1;
  l.sum += hit.reward;
  l.steps++;
  l.s = hit.to;
  l.a = next;
  // A try that wanders too long is cut off, without treating that as an ending.
  if (done || l.steps >= 200) {
    l.returns.push(l.sum);
    Object.assign(l, { s: start, a: -1, sum: 0, steps: 0 });
  }
  return {
    s,
    a,
    to: hit.to,
    reward: hit.reward,
    before,
    target,
    after,
    done,
    explored: picked.explored,
    actual: hit.dir,
    future,
    next,
    nextValues,
    cutoff,
  };
}
export function learn(
  w: World,
  l: Learner,
  start: number,
  rule: Rule,
  rate: number,
  explore: number,
  tries: number,
) {
  const until = l.returns.length + tries;
  while (l.returns.length < until) tryStep(w, l, start, rule, rate, explore);
}
/** Average result of following fixed choices without exploring. */
export function policyValue(w: World, pick: (s: number) => number) {
  let values = w.tiles.map(() => 0);
  for (let i = 0; i < 2000; i++) {
    const next = values.map((_, s) => (active(w, s) ? actionValue(w, values, s, pick(s)) : 0));
    const change = Math.max(...next.map((v, s) => Math.abs(v - values[s]!)));
    values = next;
    if (change < 1e-9) break;
  }
  return values;
}

// --- Policy gradient on slot machines: a chance for each choice, nudged by how it turned out. ---
export const softmax = (z: readonly number[]) => {
  const top = Math.max(...z);
  const e = z.map((v) => Math.exp(v - top));
  const sum = e.reduce((a, b) => a + b);
  return e.map((v) => v / sum);
};
export type Bandit = {
  prefs: number[];
  average: number;
  pulls: number;
  random: () => number;
  history: number[][];
  // Keep the exact pre-update data for the scrubber. The next probability vector
  // alone cannot tell us which arm was drawn or what reward it gave.
  turns: { arm: number; won: number; base: number; rate: number; before: number[] }[];
};
export const newBandit = (n: number, seed = 1): Bandit => ({
  prefs: Array(n).fill(0),
  average: 0,
  pulls: 0,
  random: seeded(seed),
  history: [Array(n).fill(1 / n)],
  turns: [],
});
/** One pull: pays 1 or 0, then moves every preference along the gradient of log chance. */
export function pull(b: Bandit, pays: readonly number[], rate: number) {
  const chances = softmax(b.prefs);
  let dice = b.random();
  let arm = chances.findIndex((p) => (dice -= p) < 0);
  if (arm < 0) arm = pays.length - 1;
  const won = b.random() < pays[arm]! ? 1 : 0;
  const base = b.average;
  const before = [...b.prefs];
  b.prefs = b.prefs.map((z, i) => z + rate * (won - base) * ((i === arm ? 1 : 0) - chances[i]!));
  b.pulls++;
  b.average += (won - b.average) / b.pulls;
  b.turns.push({ arm, won, base, rate, before });
  b.history.push(softmax(b.prefs));
  return { arm, won, base, chances, before, after: [...b.prefs] };
}
