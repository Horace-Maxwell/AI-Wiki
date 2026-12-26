import {
  actionValue,
  active,
  clearBest,
  ends,
  layouts,
  moves,
  learn,
  newLearner,
  newBandit,
  outcomes,
  pull,
  tryStep,
  COLS,
  ROWS,
  type Learner,
  type Bandit,
  type Rule,
  type LayoutName,
  type World,
  type Tile,
} from './rl-lab';
export type Mode = 'plan' | Rule;
export const tools = ['look', 'wall', 'pit', 'goal', 'open', 'start'] as const;
export type Tool = (typeof tools)[number];
export const rooms = Object.keys(layouts) as LayoutName[];
export const modes: Mode[] = ['plan', 'q', 'sarsa'];
export const square = (s: number) => [Math.floor(s / COLS) + 1, (s % COLS) + 1].join(', ');
export const directions = ['↑', '→', '↓', '←'] as const;
export const planningValues = (w: World, previous: number[], s: number) =>
  moves.map((_, a) => actionValue(w, previous, s, a));
export function components(w: World, values: number[], s: number, a: number) {
  if (!active(w, s)) return [];
  return outcomes(w, s, a).map((o) => {
    const future = ends(w, o.to) ? 0 : values[o.to]!;
    const term = o.chance * (o.reward + w.discount * future);
    return { ...o, future, term };
  });
}
export function displayPolicy(
  w: World,
  s: number,
  previous: number[],
  step: number,
  learner: Learner,
  mode: Mode,
) {
  if (!active(w, s) || (mode === 'plan' && step === 0)) return;
  const numbers = mode === 'plan' ? planningValues(w, previous, s) : learner.q[s]!;
  return clearBest(numbers);
}
export function compareTargets(
  reward: number,
  gamma: number,
  values: number[],
  next: number,
  terminal: boolean,
) {
  const best = terminal ? 0 : Math.max(...values),
    picked = terminal ? 0 : values[next]!;
  return { best, picked, q: reward + gamma * best, sarsa: reward + gamma * picked };
}
export type LearningOp = [attempts: number, rate: number, explore: number];
export type BanditOp = [pulls: number, rate: number];
export function runOp(w: World, l: Learner, mode: Rule, [attempts, rate, explore]: LearningOp) {
  if (!attempts) return { ...tryStep(w, l, w.start, mode, rate, explore), rate };
  learn(w, l, w.start, mode, rate, explore, attempts);
}
export function inspectArm(b: Bandit, n: number) {
  if (!Number.isInteger(n) || n <= 0 || n > b.pulls) return;
  const { arm, won, base, rate: speed, before } = b.turns[n - 1]!;
  return {
    arm,
    won,
    base,
    speed,
    before,
    chances: b.history[n - 1]!,
    after: b.turns[n]?.before ?? b.prefs,
  };
}
export function runArm(b: Bandit, odds: number[], [pulls, speed]: BanditOp) {
  let result: ReturnType<typeof pull> | undefined;
  for (let i = 0; i < pulls; i++) result = pull(b, odds, speed);
  if (result) return { ...result, speed };
}
export interface RLState {
  world: World;
  layout?: LayoutName;
  mode: Mode;
  tool: Tool;
  sweeps: number;
  looking: number;
  dir: number;
  rate: number;
  explore: number;
  ops: LearningOp[];
  odds: number[];
  speed: number;
  armSeed: number;
  pulls: BanditOp[];
  nextChoice: number;
  armTime: number;
  showDetails: boolean;
}
export function validRewards(data: unknown): data is RLState {
  const v = data as RLState;
  const num = (x: number, a: number, b: number) => Number.isFinite(x) && x >= a && x <= b;
  const int = (x: number, a: number, b: number) => Number.isInteger(x) && num(x, a, b);
  const lr = (x: number) => num(x, 0.05, 1);
  const probability = (x: number) => num(x, 0, 1);
  const price = (x: number) => num(x, 0.05, 2);
  const validTile = (x: Tile) => ['open', 'wall', 'goal', 'pit'].includes(x);
  const cell = (s: number) => int(s, 0, COLS * ROWS - 1);
  const w = v?.world;
  return (
    !!w &&
    Array.isArray(w.tiles) &&
    w.tiles.length === COLS * ROWS &&
    w.tiles.every(validTile) &&
    cell(w.start) &&
    w.tiles[w.start] === 'open' &&
    num(w.slip, 0, 0.6) &&
    num(w.step, -4, 0) &&
    probability(w.discount) &&
    w.goal === 10 &&
    w.pit === -10 &&
    modes.includes(v.mode) &&
    tools.includes(v.tool) &&
    (v.layout === undefined || rooms.includes(v.layout)) &&
    int(v.sweeps, 0, 1999) &&
    cell(v.looking) &&
    int(v.dir, 0, 3) &&
    lr(v.rate) &&
    probability(v.explore) &&
    typeof v.showDetails === 'boolean' &&
    Array.isArray(v.odds) &&
    v.odds.length === 3 &&
    v.odds.every(probability) &&
    int(v.armSeed, 0, 1000000) &&
    price(v.speed) &&
    int(v.nextChoice, -1, 3) &&
    Array.isArray(v.ops) &&
    v.ops.length <= 10000 &&
    (v.mode !== 'plan' || !v.ops.length) &&
    v.ops.every(
      (op) =>
        Array.isArray(op) &&
        op.length === 3 &&
        [0, 1, 100, 1000].includes(op[0]) &&
        lr(op[1]) &&
        probability(op[2]),
    ) &&
    v.ops.reduce((n, o) => n + o[0], 0) <= 10000 &&
    Array.isArray(v.pulls) &&
    v.pulls.length <= 20000 &&
    v.pulls.every(
      (op) => Array.isArray(op) && op.length === 2 && [1, 100].includes(op[0]) && price(op[1]),
    ) &&
    v.pulls.reduce((n, o) => n + o[0], 0) <= 100000 &&
    int(
      v.armTime,
      -1,
      v.pulls.reduce((n, o) => n + o[0], 0),
    )
  );
}
/** Re-run only validated UI actions. No generated Q values or user code are trusted. */
export function replayRewards(v: RLState) {
  const l = newLearner(v.world, v.world.start);
  let last: ReturnType<typeof runOp>;
  if (v.mode !== 'plan') for (const op of v.ops) last = runOp(v.world, l, v.mode, op);
  const b = newBandit(3, v.armSeed);
  let drawn: ReturnType<typeof runArm>;
  for (const op of v.pulls) drawn = runArm(b, v.odds, op);
  return { l, b, last, drawn };
}

export const trials = 250,
  windowSize = 50;
export function pairedHistory(world: World, rate: number, explore: number, seeds = 6) {
  const scores: number[][] = [[], []];
  const rows = Array.from({ length: seeds }, (_, i) => {
    const values = (['q', 'sarsa'] as const).map((rule, j) => {
      const l = newLearner(world, world.start, i + 1);
      learn(world, l, world.start, rule, rate, explore, trials);
      const last = l.returns.slice(trials - windowSize).reduce((s, x) => s + x, 0) / windowSize;
      const curve = scores[j]!;
      l.returns.forEach((r, t) => (curve[t] = (curve[t] ?? 0) + r / seeds));
      return last;
    });
    return { seed: i + 1, q: values[0]!, sarsa: values[1]! };
  });
  const mean = (key: 'q' | 'sarsa') => rows.reduce((s, r) => s + r[key], 0) / seeds;
  return {
    rows,
    scores: scores.map((curve) =>
      Array.from(
        { length: trials / 10 },
        (_, i) => curve.slice(i * 10, i * 10 + 10).reduce((s, r) => s + r, 0) / 10,
      ),
    ),
    q: mean('q'),
    sarsa: mean('sarsa'),
  };
}
