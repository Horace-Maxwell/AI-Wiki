import { describe, it, expect } from 'vitest';
import {
  around,
  findPath,
  readMap,
  price,
  treeSearch,
  over,
  free,
  play,
  winner,
  type Ground,
  WIDE,
  TALL,
} from '../src/lib/search-lab';
import {
  rankQuiz,
  routeTo,
  plans,
  frontierAfter,
  mapNames,
  simulatedGame,
  initialGame,
  boards,
  validPath,
} from '../src/lib/path-study';
describe('watch the frontier change', () => {
  it('identifies the exact next entry and a legal route for every candidate on every board', () => {
    let count = 0;
    for (const key of mapNames)
      for (const plan of plans) {
        const { ground, start, goal } = readMap(key);
        const { visits, path } = findPath(ground, start, goal, plan);
        expect(routeTo(visits, visits.length, visits.at(-1)!.picked)).toEqual(path);
        for (let i = 0; i < visits.length; i++) {
          const frontier = frontierAfter(visits, i);
          expect(frontier[0]).toBe(visits[i]!.picked);
          expect(rankQuiz(frontier, plan, goal).some((e) => e.cell === visits[i]!.cell)).toBe(true);
          count++;
          const open = new Set();
          for (const e of frontier) {
            if (open.has(e.cell)) throw Error('duplicate candidate');
            open.add(e.cell);
            const trail = routeTo(visits, i, e);
            if (
              trail.at(-1) !== e.cell ||
              trail[0] !== start ||
              new Set(trail).size !== trail.length
            )
              throw Error('bad parent');
            const g = trail.slice(1).reduce((cost, c, j) => {
              if (!around(trail[j]!).includes(c) || ground[c] === 1) throw Error('invalid step');
              return cost + price(ground[c]!);
            }, 0);
            if (g !== e.g) throw Error('wrong travel cost');
          }
        }
      }
    expect(count).toBeGreaterThan(1000);
  });
  it('reports no route after consuming the last waiting square', () => {
    const g = Array<Ground>(WIDE * TALL).fill(1);
    g[0] = g[5] = 0;
    for (const p of plans) {
      const { visits, path } = findPath(g, 0, 5, p);
      expect(path).toEqual([]);
      expect(visits).toHaveLength(1);
      expect(frontierAfter(visits, 1)).toEqual([]);
    }
  });
  it('refuses invalid states and illegal game histories', () => {
    const valid = {
      ...readMap('maze'),
      tool: 'look',
      plan: 'dfs',
      speed: 1,
      looking: 20,
      seen: 30,
      games: 20,
      fog: false,
      trial: 4,
      replay: 3,
      history: ['XX.OO....', 'XXXOO....'],
    };
    expect(validPath(valid)).toBe(true);
    for (const patch of [
      { history: [...valid.history, 'XXXOOO...'] },
      { history: ['O..X.X...'] },
      { history: ['.........', '........O'] },
      { start: valid.goal },
      { ground: [0, 1] },
      { trial: 21 },
      { speed: Infinity },
      { seen: 999 },
    ])
      expect(validPath({ ...valid, ...patch })).toBe(false);
  });
});
describe('sampled search trees', () => {
  it('replays selection, expansion, terminal score and update on the exact seeded path', () => {
    for (const b of [initialGame, ...boards])
      for (const n of [1, 2, 3, 7, 12, 20, 50, 200, 1000, 5000]) {
        const d = simulatedGame(b, n)!;
        expect(d.seq[0]).toBe(b);
        expect(over(d.seq.at(-1)!)).toBe(true);
        expect(d.score).toBe(winner(d.seq.at(-1)!));
        for (let i = 1; i < d.seq.length; i++)
          expect(free(d.seq[i - 1]!).some((m) => play(d.seq[i - 1]!, m) === d.seq[i])).toBe(true);
        expect(d.rootMoves.reduce((s, m) => s + m.visits, 0)).toBe(n - 1);
        const r = treeSearch(b, n).find((v) => v.move === d.pick)!;
        expect(d.newRate).toBeCloseTo(r.rate, 11);
        expect(r.visits).toBe(d.votes + 1);
        if (d.before)
          expect(d.before.rate + d.before.bonus).toBeCloseTo(
            Math.max(...d.rootMoves.map((m) => m.rate + m.bonus)),
            12,
          );
      }
    expect(simulatedGame('XXXOO....', 5)).toBeUndefined();
  });
});
