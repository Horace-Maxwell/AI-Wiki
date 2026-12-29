import { describe, expect, it } from 'vitest';
import { research, reviewFor } from '../src/data/research';
import { paperExperiments } from '../src/data/paper-experiments';
import { paperLens } from '../src/data/paper-visuals';
import { drawPaper } from '../src/lib/paper-pictures';
import { studioFrame } from '../src/lib/paper-pictures/studios';
import { type Mark } from '../src/lib/paper-picture';
import { makePlot } from '../src/lib/change-plot';
import { paperModeCount, paperFocusCount } from '../src/lib/paper-equations';
import { readStudioPart, studioURL } from '../src/lib/paper-lab-url';
import { comparisonFrame } from '../src/lib/paper-frame';
import { metrics } from '../src/lib/change-plot';

// A translated caption, brighter fill, or highlighted outline alone must not
// pass for the next step. Track drawn geometry, including zero-valued cases.
function geometry(marks: Mark[]) {
  return JSON.stringify(
    marks.filter((m) => m.kind !== 'label'),
    (key, v) => (['tone', 'solid', 'stroke', 'ring', 'dash'].includes(key) ? undefined : v),
  );
}
function distinct(name: string, get: (n: number) => Mark[]) {
  const seen = new Set([0, 1, 2].map((k) => geometry(get(k))));
  if (seen.size !== 3)
    throw Error(name + ' has only ' + seen.size + ' geometrically distinct frames');
}
describe('Paper walkthroughs', () => {
  it('draws a different operation at every step, across all examples and studio controls', () => {
    const covered = new Set<string>();
    for (const paper of research) {
      if (!paper.model) continue;
      const k = paperLens(paper.id, 'en')!.kind;
      for (const row of paper.model.rows)
        distinct(k + ' ' + row[0], (step) => drawPaper(k, 'en', row, step));
      covered.add(paper.id);
    }
    for (const demo of paperExperiments) {
      const { kind } = demo;
      for (const { n, x } of makePlot(demo, 0, 0).points) {
        for (let mode = 0; mode < paperModeCount(kind); mode++)
          for (let focus = 0; focus < paperFocusCount(kind, n); focus++)
            distinct(
              [kind, n, mode, focus].join(' '),
              (step) => studioFrame(kind, x, 'en', step, mode, focus).marks,
            );
      }
      covered.add(demo.paper);
    }
    expect(covered).toEqual(new Set(research.map((r) => r.id)));
  }, 30000);

  it('separates equal weights from unequal expert contributions', () => {
    const review = reviewFor.get('outrageously-large-neural-networks')!;
    const row = review.model!.rows.find((q) => q[0] === 0)!;
    expect(row).toEqual([0, 1, 0.5, 4]);
    for (const lang of ['en', 'zh'] as const) {
      const bands = (step: number, y: number) =>
        drawPaper('router', lang, row, step).flatMap((m) =>
          m.kind === 'box' && m.solid && m.y === y && m.tone !== 'edge' ? [m.w] : [],
        );
      expect(bands(1, 129)).toEqual([146, 146]);
      const parts = bands(2, 115).map((w) => (w / 292) * 6);
      expect(parts[0]).toBeCloseTo(3);
      expect(parts[1]).toBeCloseTo(1);
      expect(parts[0]! + parts[1]!).toBeCloseTo(row[3]!);
    }
  });

  it('restores the selected operation alongside masks, logarithmic patch sizes and focused tokens', () => {
    for (const invalid of ['3.0', '03', '4', '0', '2foo', '-2', ''])
      expect(readStudioPart('?part=' + invalid)).toBe(0);
    for (const demo of paperExperiments) {
      const state = {
        value: demo.max,
        mode: paperModeCount(demo.kind) - 1,
        focus: paperFocusCount(demo.kind, demo.max) - 1,
      };
      const review = reviewFor.get(demo.paper)!;
      for (const step of [0, 1, 2]) {
        const url = studioURL('https://example.org/?rows=3-2&part=2', demo, state, step);
        expect(url.searchParams.get('rows')).toBe('3-2');
        expect(readStudioPart(url.search)).toBe(step);
        if (!step) expect(url.searchParams.has('part')).toBe(false);
        for (const lang of ['en', 'zh'] as const) {
          const display = demo.kind === 'patch' ? 2 ** demo.max : demo.max;
          const frame = studioFrame(demo.kind, display, lang, step, state.mode, state.focus);
          expect(frame.values[2]).toBe(
            metrics[demo.kind].read(state.value, state.mode, state.focus),
          );
          expect(comparisonFrame(review, demo, lang, url.search, step)).toEqual(frame);
        }
      }
    }
  });
});
