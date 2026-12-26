import { describe, it, expect } from 'vitest';
import { spawnSync } from 'node:child_process';
import { testKnobs, temperatures, sales, drinkCode, drinkLoop } from '../src/lib/lesson-drinks';

describe('five shop days', () => {
  it('matches hand arithmetic for every candidate, turn, and reset location', () => {
    expect(testKnobs().map((r) => r.miss)).toEqual([40.4, 20.4, 1.6, 19.6, 39.6]);
    for (const { knob, rows } of testKnobs()) {
      const days = sales.map((v, i) => Math.abs(v - knob * temperatures[i]!));
      expect(days).toEqual(rows.map((row) => row.miss));
      for (const inside of [false, true])
        for (let i = 0; i <= days.length; i++) {
          const result = drinkLoop(knob, inside, i);
          const kept = inside ? days.slice(Math.max(0, i - 1), i) : days.slice(0, i);
          expect(result.kept.map((r) => r.miss)).toEqual(kept);
          expect(result.total).toBe(kept.reduce((a, b) => a + b, 0));
          expect(result.largest).toBe(Math.max(...days));
          expect(result.all).toBeGreaterThanOrEqual(result.total);
        }
    }
  });
  it('can execute the four displayed lines in the two lists’ context', () => {
    const programs = testKnobs().flatMap(({ knob }) =>
      [false, true].map((inside) => ({
        code: drinkCode(knob, inside).join('\n'),
        total: drinkLoop(knob, inside, 5).total,
      })),
    );
    const init = [`temps = ${JSON.stringify(temperatures)}`, `sold = ${JSON.stringify(sales)}`];
    const run = spawnSync(
      'python3',
      ['-c', [...init, ...programs.flatMap(({ code }) => [code, 'print(total)'])].join('\n')],
      { encoding: 'utf8' },
    );
    expect(run.status, run.stderr).toBe(0);
    expect(run.stdout.trim().split('\n').map(Number)).toEqual(programs.map((p) => p.total));
  });
});
