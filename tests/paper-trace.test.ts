import { describe, expect, it } from 'vitest';
import { research, reviewFor } from '../src/data/research';
import { readTrace, traceURL, traceMath, traceValue } from '../src/lib/paper-trace';
import { demoFor } from '../src/data/paper-experiments';
import katex from 'katex';
const scores = (id: string, input: number) => {
  const t = reviewFor.get(id)!.model!;
  return t.rows.find((r) => r[0] === input)!.slice(1);
};
describe('paper calculations', () => {
  it('checks all dial positions, intermediate results, TeX and URL round trips', () => {
    let total = 0;
    for (const { id, model: t } of research) {
      if (demoFor.has(id)) {
        expect(t).toBeUndefined();
        continue;
      }
      if (!t) throw new Error('Missing example ' + id);
      expect(t.rows.length).toBeGreaterThanOrEqual(3);
      expect(t.steps).toHaveLength(3);
      const signatures = new Set<string>();
      for (const [i, row] of t.rows.entries()) {
        signatures.add(traceValue(row[0]!));
        expect(row).toHaveLength(4);
        for (let step = 0; step < 3; step++) {
          const url = traceURL(
            'https://example.org/en/papers/' + id + '/?rows=1-2#research',
            t,
            i,
            step,
          );
          expect(readTrace(t, url.search)).toEqual({ index: i, step });
          expect(url.searchParams.get('rows')).toBe('1-2');
          expect(url.hash).toBe('#model');
          const tex = traceMath(t, step, i);
          if (/@|NaN|Infinity|undefined/.test(tex)) throw new Error(id + ' ' + tex);
          katex.renderToString(tex, { throwOnError: true, strict: 'error', trust: false });
          total++;
        }
      }
      expect(signatures.size, id).toBe(t.rows.length);
      expect(readTrace(t, '?part=0&case=NaN')).toEqual({ index: t.start, step: 0 });
      expect(readTrace(t, '?part=99&case=100000')).toEqual({ index: t.start, step: 0 });
    }
    console.log('Paper dial substitutions:', total);
  }, 30000);
  it('preserves probability constraints and boundary cases', () => {
    expect(scores('outrageously-large-neural-networks', 0)).toEqual([1, 0.5, 4]);
    expect(scores('switch-transformers', 8)).toEqual([8, 8, 0]);
    expect(scores('switch-transformers', 11)).toEqual([8, 5, 3]);
    expect(scores('zero-memory-optimizations-toward-training', 64)).toEqual([
      31.40625, 16.640625, 1.875,
    ]);
    expect(scores('mamba', 0)).toEqual([1, 8, 8]);
    expect(scores('qlora', 64).at(-1)).toBeCloseTo(0.373046875, 10);
    expect(scores('self-consistency-improves-chain-thought', 0.5).at(-1)).toBe(0.5);
    expect(scores('generative-agents', 0.2).at(-1)).toBe(0);
    for (const [x] of reviewFor.get('language-models-are-few-shot')!.model!.rows)
      expect(x! + 0.3).toBeLessThanOrEqual(1);
    expect(scores('language-models-are-few-shot', 0.6).at(-1)).toBeCloseTo(0, 10);
    expect(scores('swe-bench', 0)).toEqual([100, 0, 0]);
    expect(scores('toolformer', 2.5).at(-1)).toBe(0);
  });
});
