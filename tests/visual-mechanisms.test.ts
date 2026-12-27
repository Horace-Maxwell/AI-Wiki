import { execFileSync } from 'node:child_process';
import { headProgram } from '../src/lib/qkv-python';
import { describe, it, expect } from 'vitest';
import {
  readHead,
  writeCoordinate,
  validLens,
  initialLens,
  example,
  solve,
  roles,
  type Lens,
} from '../src/lib/qkv-lens';
import { projectCell, projections, headContributions } from '../src/lib/projection';
import { attentionCredit } from '../src/lib/attention-credit';
import {
  WIDTH,
  HEADS,
  SIZE,
  createModel,
  forward,
  corpora,
  readData,
  trainOne,
  row,
} from '../src/lib/tiny-gpt';
import { metrics, makePlot } from '../src/lib/change-plot';
import { paperExperiments } from '../src/data/paper-experiments';
import { paperModeCount, paperFocusCount } from '../src/lib/paper-equations';
import { evidenceLink, termPieces } from '../src/lib/paper-route';
import papers from '../src/data/papers.json';

describe('A four-word attention head', () => {
  it('matches direct normalized exponentials and both coordinates across all slider settings', () => {
    const v = initialLens();
    let count = 0,
      maxError = 0;
    for (const role of roles)
      for (const causal of [false, true])
        for (const scaled of [false, true]) {
          for (const axis of [0, 1] as const)
            for (let j = 0; j < 4; j++) {
              for (let n = -3; n <= 3; n += 0.25) {
                const edited = writeCoordinate(
                  { ...v, role, axis, causal, scaled, source: j, query: j },
                  n,
                );
                const rows = readHead(edited);
                const { Q, K, V } = edited.matrices;
                for (let i = 0; i < 4; i++) {
                  const masses = K.map((key, s) =>
                    s > i && causal
                      ? 0
                      : Math.exp(
                          key.reduce((acc, y, d) => acc + y * Q[i]![d]!, 0) /
                            (scaled ? Math.SQRT2 : 1),
                        ),
                  );
                  const denom = masses.reduce((a, b) => a + b, 0);
                  for (const [r, x] of rows[i]!.weights.entries()) {
                    maxError = Math.max(maxError, Math.abs(x - masses[r]! / denom));
                    if (r > i && causal && x !== 0) throw new Error('masked key contributed');
                  }
                  for (const d of [0, 1]) {
                    const avg = V.reduce((acc, x, s) => acc + masses[s]! * x[d]!, 0) / denom;
                    maxError = Math.max(maxError, Math.abs(rows[i]!.out[d]! - avg));
                  }
                  count++;
                }
              }
            }
        }
    expect(count).toBe(9600);
    expect(maxError).toBeLessThan(5e-15);
    expect(v).toEqual(initialLens());
  });
  it('distinguishes V from routing, masks the future, and normalizes ties', () => {
    for (const n of [0, 1, 2]) expect(validLens(solve(n))).toBe(true);
    const before = readHead(example(0))[3]!,
      after = readHead(solve(0))[3]!;
    expect(before.weights).toEqual(after.weights);
    expect(after.out[0] - before.out[0]).toBeCloseTo(3 * before.weights[1]!, 13);
    expect(before.out[1]).toBe(after.out[1]);
    expect(readHead(example(1))[1]!.out).toEqual(readHead(solve(1))[1]!.out);
    expect(readHead({ ...example(1), causal: false })[1]!.out).not.toEqual(
      readHead({ ...solve(1), causal: false })[1]!.out,
    );
    expect(readHead(solve(2))[3]!.weights).toEqual([0.25, 0.25, 0.25, 0.25]);
  });
  it('rejects an invalid handoff and keeps the edit grid bounded', () => {
    const v = initialLens();
    const bad: unknown[] = [
      null,
      {},
      { query: -1 },
      { source: 4 },
      { stage: 1.5 },
      { axis: 2 },
      { role: 'X' },
      { causal: 'yes' },
      { detail: 1 },
      { challenge: 4 },
      { answer: 2 },
      { scaled: [] },
      { matrices: {} },
      {
        matrices: {
          ...v.matrices,
          K: [
            [0, 1],
            [1, 1],
            [0, 1],
            [0, NaN],
          ],
        },
      },
    ];
    for (const patch of bad)
      if (patch && Object.keys(patch).length) expect(validLens({ ...v, ...patch })).toBe(false);
      else expect(validLens(patch)).toBe(false);
    for (const x of [3.25, NaN, Infinity, -0.01]) expect(writeCoordinate(v, x)).toBe(v);
    expect(validLens(JSON.parse(JSON.stringify(v)))).toBe(true);
  });
  it('keeps finite values and exact masks at the highest unscaled score contrast', () => {
    const v: Lens = { ...initialLens(), scaled: false };
    v.matrices.Q[3] = [3, 3];
    v.matrices.K[0] = [-3, -3];
    v.matrices.K[3] = [3, 3];
    const full = readHead(v)[3]!;
    expect(full.weights[0]).toBeGreaterThan(0);
    expect(full.weights[3]! / full.weights[0]!).toBeCloseTo(Math.exp(36), -1);
    expect(readHead(v)[0]!.weights).toEqual([1, 0, 0, 0]);
  });
});

it('recreates every Q/K/V entry and signed head contribution from three real corpora at three checkpoints', () => {
  let checks = 0,
    maxDifference = 0;
  for (const corpus of corpora) {
    const data = readData(corpus);
    if (typeof data === 'string') throw Error(data);
    const model = createModel(data.vocab.length);
    for (const step of [0, 1, 20]) {
      while (model.steps < step) trainOne(model, data.train, 0.03);
      for (const sentence of [...data.train, ...data.test]) {
        const trace = forward(model, sentence.slice(0, -1));
        for (let i = 0; i < sentence.length - 1; i++)
          for (let h = 0; h < HEADS; h++)
            for (let d = 0; d < SIZE; d++) {
              for (const part of projections) {
                const c = projectCell(model, trace, part, i, h, d);
                if (c.steps.length !== WIDTH) throw Error('incomplete projection');
                const raw = row(trace.x, i);
                const rms = Math.sqrt(raw.reduce((s, n) => s + n * n, 0) / WIDTH + 1e-5);
                const manual = raw.reduce(
                  (s, x, k) => s + (x / rms) * model.weights[part].x[k * WIDTH + h * SIZE + d]!,
                  0,
                );
                maxDifference = Math.max(
                  maxDifference,
                  Math.abs(c.sum - c.actual),
                  Math.abs(manual - c.actual),
                  Math.abs(c.vector[d]! - manual),
                );
                checks++;
              }
              const result = headContributions(trace, i, h, d);
              if (result.parts.length !== i + 1) throw Error('missing visible row');
              maxDifference = Math.max(maxDifference, Math.abs(result.sum - result.actual));
              checks++;
            }
      }
    }
    const first = forward(model, [0]);
    expect(() => projectCell(model, first, 'query', 1, 0, 0)).toThrow(RangeError);
    expect(() => headContributions(first, 0, 0, SIZE)).toThrow(RangeError);
  }
  expect(checks).toBeGreaterThan(8000);
  expect(maxDifference).toBeLessThan(1e-13);
});

it('backpropagates one loss along Q, K and V and agrees with weight perturbations', () => {
  let peak = 0,
    n = 0;
  for (const corpus of corpora) {
    const data = readData(corpus);
    if (typeof data === 'string') throw Error(data);
    const net = createModel(data.vocab.length);
    const sent = data.train[0]!;
    for (const step of [0, 1, 12]) {
      while (net.steps < step) trainOne(net, data.train, 0.03);
      const before = structuredClone(net);
      for (const pos of [0, sent.length - 2])
        for (let h = 0; h < HEADS; h++)
          for (let d = 0; d < SIZE; d++) {
            const r = attentionCredit(net, sent, pos, h, d);
            expect(r.paths.reduce((s, x) => s + x.ds, 0)).toBeCloseTo(0, 12);
            expect(r.paths.reduce((s, x) => s + x.dq, 0)).toBeCloseTo(r.qGrad, 12);
            expect(r.paths.reduce((s, x) => s + x.dv, 0)).toBeCloseTo(r.incoming, 12);
            if (!pos) {
              expect(Math.abs(r.qGrad)).toBe(0);
              expect(Math.abs(r.paths[0]!.dk)).toBe(0);
            }
            for (const x of r.paths) {
              expect(x.dk).toBeCloseTo(x.fromTapeK, 13);
              expect(x.dv).toBeCloseTo(x.fromTapeV, 13);
            }
            const tape = forward(net, sent.slice(0, -1), sent.slice(1));
            expect(r.loss).toBeCloseTo(tape.losses[pos]!, 12);
            const k = (d + 3 * h) % WIDTH;
            for (const part of projections) {
              const p = net.weights[part];
              const cell = k * p.cols + h * SIZE + d;
              const a =
                part === 'query'
                  ? row(tape.norm, pos)[k]! * r.qGrad
                  : r.paths.reduce(
                      (s, x, j) => s + row(tape.norm, j)[k]! * (part === 'key' ? x.dk : x.dv),
                      0,
                    );
              const orig = p.x[cell]!;
              const at = (delta: number) => {
                try {
                  p.x[cell] = orig + delta;
                  return forward(net, sent.slice(0, -1), sent.slice(1)).losses[pos]!;
                } finally {
                  p.x[cell] = orig;
                }
              };
              const numeric = (at(1e-5) - at(-1e-5)) / 2e-5;
              peak = Math.max(peak, Math.abs(a - numeric));
              n++;
            }
          }
      expect(net).toEqual(before);
    }
  }
  expect(n).toBe(corpora.length * 3 * 2 * HEADS * SIZE * 3);
  expect(peak).toBeLessThan(2e-7);
});
it('runs the bilingual standard-library snapshots for all query positions and mask and scaling modes', () => {
  const scripts: string[] = [];
  const reference: number[][] = [];
  for (const lang of ['en', 'zh'] as const)
    for (const query of [0, 1, 2, 3])
      for (const scaled of [true, false])
        for (const causal of [true, false]) {
          const v = writeCoordinate({ ...initialLens(), query, scaled, causal, role: 'K' }, -2.75);
          const row = readHead(v)[query]!;
          scripts.push(headProgram(v, lang));
          reference.push([...row.weights], row.out);
        }
  const output = execFileSync('python3', ['-'], {
    input: scripts.join('\n\n'),
    encoding: 'utf8',
    timeout: 10000,
  })
    .trim()
    .split('\n');
  expect(output).toHaveLength(reference.length);
  for (const [i, line] of output.entries()) {
    const numbers = JSON.parse(line.slice(line.indexOf('['))) as number[];
    expect(numbers).toHaveLength(reference[i]!.length);
    for (const [j, x] of numbers.entries())
      expect(Math.abs(x - reference[i]![j]!)).toBeLessThanOrEqual(5.01e-7);
  }
});
describe('Response curves', () => {
  it('covers each valid grid and comparison for every paper', () => {
    expect(new Set(paperExperiments.map((e) => e.kind))).toEqual(new Set(Object.keys(metrics)));
    for (const e of paperExperiments)
      for (let mode = 0; mode < paperModeCount(e.kind); mode++) {
        const f = paperFocusCount(e.kind, e.min);
        for (let focus = 0; focus < f; focus++) {
          const p = makePlot(e, mode, focus);
          expect(p.points[0]!.n).toBe(e.min);
          expect(p.points.at(-1)!.n).toBe(e.max);
          for (const n of [...p.metric.compare, e.initial]) expect(p.valueAt(n).n).toBe(n);
          expect(p.hi).toBeGreaterThan(p.lo);
          expect(
            p.points.every(
              (a, i) =>
                Number.isFinite(a.y) &&
                a.y >= p.lo - 1e-12 &&
                a.y <= p.hi + 1e-12 &&
                (!i || p.points[i - 1]!.x < a.x),
            ),
          ).toBe(true);
        }
      }
  });
  it('checks each plot against a hand-derived value or a separate calculation', () => {
    expect(metrics.attention.read(6, 0, 3)).toBeCloseTo(
      (2 + 4 * Math.exp(0.5)) / (1 + Math.exp(0.5)),
      12,
    );
    expect(metrics.gradient.read(-1, 0, 0)).toBe(-2);
    expect(metrics.adam.read(0.05, 0, 0)).toBeCloseTo(0.97, 6);
    expect(metrics.residual.read(-2, 0, 0)).toBe(0);
    expect(metrics.patch.read(4, 0, 0)).toBe(197 ** 2);
    expect(metrics.contrast.read(30, 0, 0)).toBeCloseTo(metrics.contrast.read(30, 0, 1), 12);
    expect(metrics.bert.read(3, 0, 0)).toBe(1);
    expect(metrics.rag.read(50, 0, 0)).toBeCloseTo(0.55, 12);
    expect(metrics.lora.read(409, 0, 0)).toBeLessThan(2 ** 20);
    expect(metrics.lora.read(410, 0, 0)).toBeGreaterThan(2 ** 20);
    expect(metrics.rope.read(3, 2, 0)).toBeCloseTo(-1, 14);
    expect(metrics.budget.read(8, 0, 0)).toBe(16);
    const direct = [4, -2, 1, 5, 3, 9, 2, 6].map((v, i) => ({
      v,
      z: Math.exp([1, 2, -2, 4, -1, 3, 5, 0][i]!),
    }));
    const answer = direct.reduce((s, p) => s + p.v * p.z, 0) / direct.reduce((s, p) => s + p.z, 0);
    for (let i = 1; i <= 8; i++) expect(metrics.flash.read(i, 0, 0)).toBeCloseTo(answer, 13);
    expect(metrics.draft.read(50, 0, 0)).toBeCloseTo(0.95);
    expect(metrics.dpo.read(0, 0, 0)).toBeCloseTo(Math.LN2, 13);
    expect(metrics.paging.read(8, 0, 0)).toBe(0);
    expect(metrics.paging.read(9, 0, 0)).toBe(7);
    expect(metrics.group.read(7, 0, 0)).toBeCloseTo(Math.sqrt(7));
    expect(metrics.group.read(8, 0, 0)).toBe(0);
    expect(metrics.pass.read(8, 0, 0)).toBeCloseTo(44 / 45);
    expect(metrics.pass.read(9, 0, 0)).toBe(1);
    expect(metrics.q.read(0.5, 0, 0)).toBeCloseTo(3.3);
    expect(metrics.ppo.read(0.6, 1, 0)).toBeCloseTo(-0.8);
    expect(metrics.ppo.read(1.4, 0, 0)).toBeCloseTo(1.2);
    expect(metrics.graph.read(3, 0, 0)).toBeCloseTo(0.5 + 3 / Math.sqrt(6));
    expect(metrics.diffuse.read(0, 0, 40)).toBe(1);
    expect(metrics.diffuse.read(0, 0, 0)).toBe(-1);
  });
});

it('keeps every finding, scope note and definition attached to its original guide', () => {
  let linked = 0,
    paged = 0,
    lines = 0;
  for (const p of papers) {
    expect(p.where.length).toBe(p.en.found.length + 1);
    for (const [i, w] of p.where.entries()) {
      const evidence = evidenceLink(p, i);
      expect(evidence.at).toBe(w.at);
      expect(new URL(evidence.href).origin).toBe(new URL(p.url).origin);
      if (evidence.page !== undefined) {
        expect(evidence.href.endsWith('#page=' + evidence.page)).toBe(true);
        expect(evidence.href).toMatch(/\/pdf\/|\.pdf#page=/);
        paged++;
      } else expect(evidence.href).toBe(p.url);
      lines++;
    }
    for (const g of [p.zh, p.en])
      for (const text of [g.one, g.like, g.stuck, g.idea, ...g.found, g.limits]) {
        const pieces = termPieces(text, g.words);
        expect(pieces.map((x) => x.text).join('')).toBe(text);
        for (const bit of pieces)
          if (bit.entry !== undefined) {
            expect(g.words[bit.entry]?.means).toBeTruthy();
            linked++;
          }
      }
  }
  expect(lines).toBe(787);
  expect(paged).toBe(716);
  expect(linked).toBeGreaterThan(800);
  expect(
    termPieces('train AI AIs', [{ term: 'AI', means: 'a field' }]).filter(
      (x) => x.entry !== undefined,
    ),
  ).toEqual([{ text: 'AI', entry: 0 }]);
});
