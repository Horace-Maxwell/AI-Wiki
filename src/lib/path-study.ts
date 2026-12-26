import {
  maps,
  WIDE,
  TALL,
  guess,
  over,
  free,
  play,
  winner,
  turn,
  treeSearch,
  type Plan,
  type FrontierEntry,
  type Ground,
  type Visit,
  type MapName,
  type Rollout,
} from './search-lab';
export const plans: Plan[] = ['bfs', 'dfs', 'ucs', 'greedy', 'astar'];
export const mapNames = Object.keys(maps) as MapName[];
export const tools = ['look', 'wall', 'mud', 'open', 'start', 'goal'] as const;
export type Tool = (typeof tools)[number];
export const boards = ['.........', 'XX.OO....', 'X...X.O..'];
export const initialGame = 'X.......O';
export const speeds = [0.5, 1, 2, 4] as const;
export interface MapSnapshot {
  map?: MapName;
  ground: Ground[];
  start: number;
  goal: number;
}
export interface PathStudy extends MapSnapshot {
  plan: Plan;
  tool: Tool;
  seen: number;
  looking: number;
  speed: number;
  history: string[];
  games: number;
  replay: number;
  fog: boolean;
  trial: number;
}
export function validPath(s: unknown): s is PathStudy {
  const v = s as PathStudy;
  const cell = (i: number) => Number.isInteger(i) && i >= 0 && i < WIDE * TALL;
  const integer = (n: number, min: number, max: number) =>
    Number.isInteger(n) && n >= min && n <= max;
  return (
    !!v &&
    typeof v.fog === 'boolean' &&
    integer(v.replay, 0, 9) &&
    integer(v.trial, 1, v.games) &&
    speeds.some((x) => x === v.speed) &&
    (v.map === undefined || mapNames.includes(v.map)) &&
    plans.includes(v.plan) &&
    tools.includes(v.tool) &&
    integer(v.seen, 0, WIDE * TALL) &&
    cell(v.looking) &&
    cell(v.start) &&
    cell(v.goal) &&
    v.start !== v.goal &&
    Array.isArray(v.ground) &&
    v.ground.length === WIDE * TALL &&
    v.ground.every((k) => k === 0 || k === 1 || k === 2) &&
    v.ground[v.start] !== 1 &&
    v.ground[v.goal] !== 1 &&
    [20, 50, 200, 1000, 5000].includes(v.games) &&
    Array.isArray(v.history) &&
    v.history.length > 0 &&
    v.history.length <= 10 &&
    v.history.every((b, i) => {
      if (i === 0) return [initialGame, ...boards].includes(b);
      const previous = v.history[i - 1]!;
      return !over(previous) && free(previous).some((c) => play(previous, c) === b);
    })
  );
}
export function routeTo(visits: Visit[], count: number, entry: FrontierEntry) {
  const parent = new Map<number, number>();
  for (let i = 0; i < count; i++) {
    const v = visits[i]!;
    parent.set(v.cell, v.picked.from);
  }
  const path = [entry.cell];
  for (let c = entry.from; c >= 0; c = parent.get(c) ?? -1) path.unshift(c);
  return path;
}
export function frontierAfter(visits: Visit[], count: number): FrontierEntry[] {
  return count === 0 ? [visits[0]!.picked] : visits[count - 1]!.frontier;
}
export function priorities(entry: FrontierEntry, plan: Plan, goal: number) {
  const h = guess(entry.cell, goal);
  return {
    g: entry.g,
    h,
    order: entry.order,
    score:
      plan === 'astar'
        ? entry.g + h
        : plan === 'ucs'
          ? entry.g
          : plan === 'greedy'
            ? h
            : entry.order,
  };
}
export const coordinate = (p: number) => [Math.floor(p / WIDE) + 1, (p % WIDE) + 1].join(', ');
export function rankQuiz(frontier: FrontierEntry[], plan: Plan, goal: number) {
  const available = frontier.slice(0, 5);
  // Include the first option and up to four rivals, in physical reading order.
  return available
    .map((e) => ({ ...e, ...priorities(e, plan, goal) }))
    .sort((a, b) => a.cell - b.cell);
}
export function simulatedGame(b: string, n: number) {
  let snapshot: Rollout | undefined;
  if (!over(b))
    treeSearch(b, n, 1, 1.4, (s) => {
      snapshot = s;
    });
  if (!snapshot) return;
  const last: Rollout = snapshot;
  const seq = [...last.walk, ...last.simulation];
  const score = winner(seq.at(-1)!);
  const pick = Array.from(b).findIndex((c, i) => c !== seq[1]![i]);
  const before = last.rootMoves.find((m) => m.move === pick);
  const reward = score ? Number(score === turn(b)) : 0.5;
  const votes = before?.visits ?? 0;
  const newRate = ((before?.rate ?? 0) * votes + reward) / (votes + 1);
  return { seq, pick, score, reward, before, votes, newRate, ...last };
}
