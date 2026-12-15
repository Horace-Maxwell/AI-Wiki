import { describe, expect, it } from 'vitest';
import { seeded } from '../src/lib/lesson-nets';
import {
  alphaBeta,
  around,
  bestLine,
  findPath,
  free,
  maps,
  minimax,
  over,
  play,
  price,
  readMap,
  TALL,
  treeSearch,
  WIDE,
  winner,
  type Ground,
  type MapName,
} from '../src/lib/search-lab';

/** Cheapest costs by plain repeated relaxation: slow, but shares no code with the search. */
function relax(ground: readonly Ground[], start: number) {
  const cost = ground.map(() => Infinity);
  cost[start] = 0;
  for (let changed = true; changed;) {
    changed = false;
    ground.forEach((g, c) => {
      if (g === 1 || c === start) return;
      const v = Math.min(...around(c).map((n) => cost[n]!)) + price(g);
      if (v < cost[c]!) [cost[c], changed] = [v, true];
    });
  }
  return cost;
}

describe('path finding', () => {
  it('A* and uniform cost always find the cheapest path, A* with no more visits', () => {
    const random = seeded(3);
    for (let n = 0; n < 60; n++) {
      const ground = Array.from({ length: WIDE * TALL }, (): Ground => {
        const r = random();
        return r < 0.25 ? 1 : r < 0.45 ? 2 : 0;
      });
      const [start, goal] = [WIDE + 1, WIDE * TALL - 3];
      ground[start] = ground[goal] = 0;
      const best = relax(ground, start)[goal]!;
      const a = findPath(ground, start, goal, 'astar');
      const u = findPath(ground, start, goal, 'ucs');
      if (best === Infinity) {
        expect(a.path).toEqual([]);
        continue;
      }
      expect(a.cost).toBe(best);
      expect(u.cost).toBe(best);
      expect(a.visits.length).toBeLessThanOrEqual(u.visits.length);
      const flat = ground.map((g): Ground => (g === 2 ? 0 : g));
      expect(findPath(flat, start, goal, 'bfs').cost).toBe(relax(flat, start)[goal]);
      for (const plan of ['bfs', 'dfs', 'greedy'] as const) {
        const { path } = findPath(ground, start, goal, plan);
        expect(path[0]).toBe(start);
        expect(path.at(-1)).toBe(goal);
        path.slice(1).forEach((c, i) => expect(around(path[i]!)).toContain(c));
      }
    }
  });
  it('has complete sample maps that can be solved', () => {
    for (const name of Object.keys(maps) as MapName[]) {
      const { ground, start, goal } = readMap(name);
      expect(ground.length).toBe(WIDE * TALL);
      expect(findPath(ground, start, goal, 'astar').path.length, name).toBeGreaterThan(2);
    }
  });
  it('shows the differences described on the page', () => {
    const mud = readMap('mud');
    const run = (m: ReturnType<typeof readMap>, plan: 'bfs' | 'ucs' | 'greedy' | 'astar') =>
      findPath(m.ground, m.start, m.goal, plan);
    expect(run(mud, 'bfs').cost).toBeGreaterThan(run(mud, 'ucs').cost);
    const maze = readMap('maze');
    expect(run(maze, 'greedy').cost).toBeGreaterThan(run(maze, 'astar').cost);
  });
});

describe('noughts and crosses', () => {
  it('agrees with known facts about the game', () => {
    expect(minimax('.........')).toEqual({ value: 0, count: 549946 });
    expect(alphaBeta('.........').value).toBe(0);
    expect(alphaBeta('.........').count).toBeLessThan(549946 / 20);
    expect(minimax('XX.OO....').value).toBe(1);
  });
  it('alpha-beta gives the same value everywhere, and best play keeps it', () => {
    const random = seeded(8);
    for (let n = 0; n < 40; n++) {
      let b = '.........';
      for (let i = 0; i < 3 && !over(b); i++)
        b = play(b, free(b)[Math.floor(random() * free(b).length)]!);
      const { value, count } = minimax(b);
      const ab = alphaBeta(b);
      expect(ab.value).toBe(value);
      expect(ab.count).toBeLessThanOrEqual(count);
      const end = bestLine(b).at(-1)!;
      expect(winner(end) === 'X' ? 1 : winner(end) === 'O' ? -1 : 0).toBe(value);
    }
  });
  it('takes a win that is already there', () => {
    expect(winner(bestLine('..X...OOX')[1]!)).toBe('X');
  });
  it('tree search finds a forced win and visits add up', () => {
    const moves = treeSearch('XX.OO....', 400);
    expect(moves[0]!.move).toBe(2);
    expect(moves.reduce((s, m) => s + m.visits, 0)).toBe(400);
  });
});
