/** Path finding on a grid, and perfect play at noughts and crosses. */
import { seeded } from './lesson-nets';

export const WIDE = 18;
export const TALL = 11;
export type Ground = 0 | 1 | 2; // open, wall, mud
export const MUD = 5;
export type Plan = 'bfs' | 'dfs' | 'ucs' | 'greedy' | 'astar';
export type FrontierEntry = { cell: number; g: number; from: number; order: number };
export type Visit = {
  /** Entry actually removed, and one best entry per waiting cell in priority order. */
  picked: FrontierEntry;
  frontier: FrontierEntry[];
  cell: number;
  /** Cost from the start, and the guess of what is left. */
  g: number;
  h: number;
  /** Cells waiting after this step. */
  waiting: number[];
};
export const guess = (a: number, b: number) =>
  Math.abs((a % WIDE) - (b % WIDE)) + Math.abs(Math.floor(a / WIDE) - Math.floor(b / WIDE));
export const price = (g: Ground) => (g === 2 ? MUD : 1);
/** Up, right, down, left. */
export function around(cell: number) {
  const c = cell % WIDE;
  const r = Math.floor(cell / WIDE);
  return [
    ...(r ? [cell - WIDE] : []),
    ...(c < WIDE - 1 ? [cell + 1] : []),
    ...(r < TALL - 1 ? [cell + WIDE] : []),
    ...(c ? [cell - 1] : []),
  ];
}
export function findPath(ground: readonly Ground[], start: number, goal: number, plan: Plan) {
  type Entry = FrontierEntry;
  let order = 0;
  let waiting: Entry[] = [{ cell: start, g: 0, from: -1, order }];
  const from = new Map<number, number>();
  const visits: Visit[] = [];
  const rank = (e: Entry) =>
    plan === 'bfs'
      ? e.order
      : plan === 'dfs'
        ? -e.order
        : plan === 'ucs'
          ? e.g
          : plan === 'greedy'
            ? guess(e.cell, goal)
            : e.g + guess(e.cell, goal);
  const compare = (e: Entry, best: Entry) =>
    rank(e) - rank(best) ||
    (plan === 'astar' ? guess(e.cell, goal) - guess(best.cell, goal) : 0) ||
    e.order - best.order;
  while (waiting.length) {
    // Lowest rank first; on a tie, the one nearer the goal for A*, then the one that came first.
    const best = waiting.reduce((a, b) => (compare(a, b) <= 0 ? a : b));
    waiting = waiting.filter((e) => e !== best && e.cell !== best.cell);
    from.set(best.cell, best.from);
    const next = around(best.cell).filter((c) => ground[c] !== 1 && !from.has(c));
    if (plan === 'dfs') next.reverse();
    if (best.cell !== goal)
      for (const cell of next) {
        if (plan === 'bfs' && waiting.some((e) => e.cell === cell)) continue;
        waiting.push({ cell, g: best.g + price(ground[cell]!), from: best.cell, order: ++order });
      }
    const unique = new Map<number, Entry>();
    for (const e of waiting) {
      const prior = unique.get(e.cell);
      if (!prior || compare(e, prior) < 0) unique.set(e.cell, e);
    }
    visits.push({
      picked: best,
      frontier: [...unique.values()].sort(compare),
      cell: best.cell,
      g: best.g,
      h: guess(best.cell, goal),
      waiting: [...new Set(waiting.map((e) => e.cell))],
    });
    if (best.cell === goal) break;
  }
  const path: number[] = [];
  if (from.has(goal)) for (let c = goal; c >= 0; c = from.get(c)!) path.unshift(c);
  return { visits, path, cost: path.slice(1).reduce((s, c) => s + price(ground[c]!), 0) };
}
export const maps = {
  wall: [
    '..................',
    '..................',
    '.........#........',
    '.........#........',
    '.........#........',
    '.S.......#......G.',
    '.........#........',
    '.........#........',
    '.........#........',
    '..................',
    '..................',
  ],
  mud: [
    '..................',
    '..................',
    '......~~~~........',
    '......~~~~........',
    '......~~~~........',
    '.S....~~~~......G.',
    '......~~~~........',
    '......~~~~........',
    '......~~~~........',
    '......~~~~........',
    '......~~~~........',
  ],
  trap: [
    '..................',
    '...########.......',
    '..........#.......',
    '..........#.......',
    '..........#.......',
    '.S........#.....G.',
    '..........#.......',
    '..........#.......',
    '..........#.......',
    '...########.......',
    '..................',
  ],
  maze: [
    '.S#.....#.........',
    '..#.###.#.######..',
    '..#.#...#......#..',
    '..#.#.########.#..',
    '....#........#.#..',
    '.####.######.#.#..',
    '......#......#....',
    '.######.######.##.',
    '........#.........',
    '.########.#######.',
    '..........#.....G.',
  ],
} as const;
export type MapName = keyof typeof maps;
export function readMap(name: MapName) {
  const text = maps[name].join('');
  return {
    ground: [...text].map((c): Ground => (c === '#' ? 1 : c === '~' ? 2 : 0)),
    start: text.indexOf('S'),
    goal: text.indexOf('G'),
  };
}

// --- Noughts and crosses. A board is nine characters: X, O or a dot. X moves first. ---
const rows = [
  [0, 1, 2],
  [3, 4, 5],
  [6, 7, 8],
  [0, 3, 6],
  [1, 4, 7],
  [2, 5, 8],
  [0, 4, 8],
  [2, 4, 6],
];
export const winner = (b: string) => {
  const row = rows.find((r) => b[r[0]!] !== '.' && r.every((i) => b[i] === b[r[0]!]));
  return row ? (b[row[0]!] as 'X' | 'O') : undefined;
};
export const free = (b: string) => [...b].flatMap((c, i) => (c === '.' ? [i] : []));
export const turn = (b: string): 'X' | 'O' => (free(b).length % 2 ? 'X' : 'O');
export const over = (b: string) => !!winner(b) || !free(b).length;
export const play = (b: string, i: number) => b.slice(0, i) + turn(b) + b.slice(i + 1);
/** 1 if X wins with best play from both, 0 for a draw, −1 if O wins; `count` is boards looked at. */
export function minimax(b: string): { value: number; count: number } {
  const w = winner(b);
  if (w || !free(b).length) return { value: w ? (w === 'X' ? 1 : -1) : 0, count: 1 };
  const next = free(b).map((i) => minimax(play(b, i)));
  const values = next.map((n) => n.value);
  return {
    value: turn(b) === 'X' ? Math.max(...values) : Math.min(...values),
    count: 1 + next.reduce((s, n) => s + n.count, 0),
  };
}
/** The same answer, skipping branches that can no longer matter. */
export function alphaBeta(
  b: string,
  low = -Infinity,
  high = Infinity,
): { value: number; count: number } {
  const w = winner(b);
  if (w || !free(b).length) return { value: w ? (w === 'X' ? 1 : -1) : 0, count: 1 };
  const max = turn(b) === 'X';
  let value = max ? -Infinity : Infinity;
  let count = 1;
  for (const i of free(b)) {
    const next = alphaBeta(play(b, i), low, high);
    count += next.count;
    if (max) low = Math.max(low, (value = Math.max(value, next.value)));
    else high = Math.min(high, (value = Math.min(value, next.value)));
    if (low >= high) break;
  }
  return { value, count };
}
/** Like minimax, but a quick win counts for more than a slow one, and a slow loss for more than a quick one. */
function urgent(b: string): number {
  const w = winner(b);
  if (w) return (w === 'X' ? 1 : -1) * (1 + free(b).length);
  if (!free(b).length) return 0;
  const values = free(b).map((i) => urgent(play(b, i)));
  return turn(b) === 'X' ? Math.max(...values) : Math.min(...values);
}
/** One line of best play from here to the end. */
export function bestLine(b: string): string[] {
  if (over(b)) return [b];
  const next = free(b).map((i) => play(b, i));
  const values = next.map(urgent);
  const best = turn(b) === 'X' ? Math.max(...values) : Math.min(...values);
  return [b, ...bestLine(next[values.indexOf(best)]!)];
}

export interface Rollout {
  walk: string[];
  expanded: boolean;
  simulation: string[];
  rootMoves: { move: number; visits: number; rate: number; bonus: number }[];
}
/** Monte Carlo tree search with the usual UCB rule. Returns visits and win rate for each move. */
export function treeSearch(
  board: string,
  games: number,
  seed = 1,
  explore = 1.4,
  last?: (frame: Rollout) => void,
) {
  type Node = {
    b: string;
    visits: number;
    wins: number;
    kids: Node[];
    move: number;
    left: number[];
  };
  const random = seeded(seed);
  const make = (b: string, move: number): Node => ({
    b,
    move,
    visits: 0,
    wins: 0,
    kids: [],
    left: over(b) ? [] : free(b),
  });
  const root = make(board, -1);
  for (let g = 0; g < games; g++) {
    const observe = g === games - 1 && last;
    const prior = observe
      ? root.kids.map(({ move, visits, wins }) => ({
          move,
          visits,
          rate: wins / visits,
          bonus: explore * Math.sqrt(Math.log(root.visits) / visits),
        }))
      : [];
    const path = [root];
    let node = root;
    while (!node.left.length && node.kids.length) {
      const total = Math.log(node.visits);
      let best = -Infinity;
      let pick = node.kids[0]!;
      for (const kid of node.kids) {
        const v = kid.wins / kid.visits + explore * Math.sqrt(total / kid.visits);
        if (v > best) [best, pick] = [v, kid];
      }
      node = pick;
      path.push(node);
    }
    const expanded = node.left.length > 0;
    if (expanded) {
      const move = node.left.splice(Math.floor(random() * node.left.length), 1)[0]!;
      const kid = make(play(node.b, move), move);
      node.kids.push(kid);
      node = kid;
      path.push(node);
    }
    let b = node.b;
    const simulation: string[] = [];
    while (!over(b)) {
      const f = free(b);
      b = play(b, f[Math.floor(random() * f.length)]!);
      if (observe) simulation.push(b);
    }
    const w = winner(b);
    if (observe)
      observe({ walk: path.map((node) => node.b), expanded, simulation, rootMoves: prior });
    // A node's wins count for the player who just moved into it.
    for (const n of path) {
      n.visits++;
      const mover = turn(n.b) === 'X' ? 'O' : 'X';
      n.wins += w ? (w === mover ? 1 : 0) : 0.5;
    }
  }
  return root.kids
    .map(({ move, visits, wins }) => ({ move, visits, rate: wins / visits }))
    .sort((a, b) => b.visits - a.visits);
}
