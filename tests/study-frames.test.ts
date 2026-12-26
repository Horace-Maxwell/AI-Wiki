import { describe, it, expect } from 'vitest';
import {
  firstExamples,
  studyFrames,
  distribution,
  isGridValue,
  totals,
} from '../src/lib/study-frames';
import { questionById } from '../src/data/experiments';
import { stages } from '../src/data/study';
import { smallNetwork, flags, walkSlope, edgeSignal, mixedRate } from '../src/lib/question-math';

describe('Each hands-on step explains the numbers it draws', () => {
  it('uses the same valid settings as the runnable cells in English and Chinese', () => {
    expect(stages.map((s) => s.experiments[0]).sort()).toEqual([...firstExamples].sort());
    for (const id of firstExamples) {
      const q = questionById.get(id)!;
      expect(isGridValue(q.initial, q.min, q.max, q.step)).toBe(true);
      for (const v of [
        NaN,
        Infinity,
        -Infinity,
        q.max + q.step,
        q.min - q.step,
        q.min + q.step / 2,
      ])
        expect(isGridValue(v, q.min, q.max, q.step)).toBe(false);
      for (let k = 0; k <= Math.round((q.max - q.min) / q.step); k++) {
        const n = +(q.min + k * q.step).toFixed(5);
        for (const language of ['en', 'zh'] as const) {
          const f = studyFrames(id, n, language);
          expect(f.steps.length).toBe(4);
          expect(new Set(f.labels).size).toBe(4);
          expect(JSON.stringify(f)).not.toMatch(/\bNaN|Infinity|null/);
          for (const key of [f.title, ...f.steps, f.result, f.verify])
            expect(key).toMatch(language === 'zh' ? /[\u4e00-\u9fff]/ : /[a-z]/i);
        }
      }
    }
  });
  it('matches the numbers quoted in checkpoints and boundary cases', () => {
    expect(totals).toEqual([0, 2, 5, 10, 14, 20]);
    expect(studyFrames('loop', 0, 'en').steps[1]).toContain('empty');
    expect(studyFrames('tree', 20, 'en').result).toContain('80 cups');
    expect(studyFrames('matrix', -2, 'zh').result).toContain('(−1, 1)');
    expect(flags(10).posterior).toBe(0.5);
    expect(walkSlope(1, 3)).toEqual([-1, 1, -1, 1]);
    expect(smallNetwork(0.85).loss).toBeLessThan(smallNetwork(0.8).loss);
    expect(studyFrames('network', -0.1, 'en').result).toContain('derivative is undefined');
    expect(smallNetwork(-0.1)).toEqual(smallNetwork(-0.2));
    expect([0, 1, 2, 3, 4].map((i) => edgeSignal(i).response)).toEqual([0, 3, 3, 0, 0]);
    expect(studyFrames('cache', 15, 'en').result).toContain('128 MiB');
    expect(studyFrames('reward', 0.8, 'en').result).toContain('4.096');
    expect(mixedRate(80).b).toBeLessThan(mixedRate(80).a);
    expect(mixedRate(40).b).toBeGreaterThan(mixedRate(40).a);
  });
  it('shares the stable softmax and honors exact ties', () => {
    for (const id of ['attention', 'sample'] as const) {
      const q = questionById.get(id)!;
      for (const n of [q.min, q.initial, q.max, 1]) {
        const { probabilities, exp, denominator } = distribution(id, n);
        expect(Math.max(...exp)).toBe(1);
        probabilities.forEach((v, i) => expect(v).toBeCloseTo(exp[i]! / denominator, 12));
      }
    }
    expect(distribution('attention', 1).winners).toEqual(['cat', 'here']);
  });
});
