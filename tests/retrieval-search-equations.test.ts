import { it, expect } from 'vitest';
import { renderToString } from 'katex';
import en from '../src/data/word-map-en.json';
import zh from '../src/data/word-map-zh.json';
import { open, chunk } from '../src/lib/retrieve-lab';
import { startNotes, startQuestions } from '../src/lib/retrieve-notes';
import { retrieve } from '../src/lib/retrieve-study';
import { fusionMath, lexicalMath, similarityMath } from '../src/lib/retrieve-equations';
import { readMap, findPath, alphaBeta, free, play, minimax } from '../src/lib/search-lab';
import { plans, mapNames, routeTo, simulatedGame, initialGame } from '../src/lib/path-study';
import { pathMath, treeMath, trialMath } from '../src/lib/search-equations';
function typeset(...items: ({ rule: string; value: string } | undefined)[]) {
  for (const p of items)
    if (p)
      for (const x of [p.rule, p.value]) {
        if (/undefined|Infinity|NaN/.test(x)) throw Error(x);
        renderToString(x, {
          strict: 'error',
          trust: false,
          throwOnError: true,
          maxSize: 15,
          maxExpand: 300,
        });
      }
}
it('separates literal term counts, normalized coordinates and votes for missing results', () => {
  for (const locale of ['en', 'zh'] as const) {
    const known = open(locale === 'en' ? en : zh);
    for (const prompt of startQuestions[locale]) {
      const r = retrieve(known, prompt, chunk(startNotes[locale], 2, 0), []);
      for (const i of r.ranks.words) {
        let score = 0;
        for (const [j, t] of r.bm[i]!.parts.entries()) {
          const m = lexicalMath(r, i, j)!;
          score += (t.rare * (2.2 * t.times)) / (t.times + m.scale);
          typeset(m.length, m.rare, m.term, m.sum);
        }
        expect(score).toBeCloseTo(r.bm[i]!.score, 11);
      }
      for (const i of r.ranks.meaning) {
        const work = similarityMath(r, i, 31)!;
        typeset(work.coordinate, work.score);
        expect(work.raw / (r.q.length * r.each[i]!.length)).toBeCloseTo(r.close[i]!, 12);
      }
      for (const i of r.ranks.both) typeset(fusionMath(r, i));
    }
    const unknown = retrieve(
      known,
      '9876543210123456',
      ['9876543210123456', '9876543210123456'],
      [],
    );
    expect(similarityMath(unknown, 0, 0)).toBeUndefined();
    expect(fusionMath(unknown, 0).value).toContain('\\dfrac1{60+1}+0');
    expect(unknown.joint).toEqual([1 / 61, 1 / 62]);
  }
});
it('matches path costs, estimates, turn priorities and bonuses from the current trial', () => {
  for (const id of mapNames)
    for (const plan of plans) {
      const { ground, start, goal } = readMap(id);
      const { visits } = findPath(ground, start, goal, plan);
      visits.forEach(({ picked }, i) => {
        const path = routeTo(visits, i, picked);
        const result = pathMath(ground, path, picked, goal, plan);
        if (!i || i === visits.length - 1) typeset(result.cost, result.priority, result.estimate);
        expect(result.mud * 5 + result.dry).toBe(result.g);
        expect(result.dx + result.dy).toBe(result.h);
      });
    }
  for (const b of [initialGame, play(initialGame, 1)]) {
    const result = minimax(b),
      pruned = alphaBeta(b);
    const demo = treeMath(
      b,
      new Map(free(b).map((i) => [i, minimax(play(b, i)).value])),
      result.value,
      result.count,
      pruned.count,
    );
    typeset(demo.minimax, demo.saved);
    expect(pruned.value).toBe(result.value);
    for (const n of [1, 2, 7, 8, 20, 50, 200]) {
      const d = simulatedGame(b, n)!;
      const model = trialMath(d, n);
      if (d.before)
        expect(d.before.bonus).toBeCloseTo(1.4 * Math.sqrt(Math.log(n - 1) / d.votes), 12);
      else expect(model.bonus).toBeUndefined();
      typeset(model.mean, model.bonus);
    }
  }
});
