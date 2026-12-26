import { expect, it } from 'vitest';
import { renderToString } from 'katex';
import { run, UNITS, chain, type Part } from '../src/lib/memory-nets';
import { gateMath, recurrentMath, feedbackSlope } from '../src/lib/recurrent-equations';
import { grid, recognise, samples, at, SIZE, convolve } from '../src/lib/shape-cnn';
import { stages } from '../src/lib/vision-study';
import { visionMath, scanningMath } from '../src/lib/vision-equations';

function math(...lines: ({ rule: string; value: string } | undefined)[]) {
  for (const line of lines)
    if (line)
      for (const x of [line.rule, line.value]) {
        if (/undefined|NaN|Infinity|[[]object/.test(x)) throw Error(x);
        renderToString(x, {
          strict: 'error',
          throwOnError: true,
          trust: false,
          maxSize: 15,
          maxExpand: 300,
        });
      }
}
it('reassembles each trained gate before activation for both units over forty steps', () => {
  const items = Array.from({ length: 40 }, (_, i) => ({
    value: ((i % 5) - 2) / 2,
    mark: i % 7 === 0,
  }));
  let count = 0;
  for (const kind of ['rnn', 'gru', 'lstm'] as const) {
    const seq = run(kind, items);
    seq.forEach((now, i) => {
      for (let j = 0; j < UNITS; j++) {
        const old = seq[i - 1],
          read = recurrentMath(kind, now, old, j);
        if (i === 0 || i === 39) math(read.update, read.output, read.answer);
        for (const part of Object.keys(now.parts) as Part[]) {
          const g = gateMath(kind, now, old, items[i]!, j, part);
          const real = now.parts[part]![j]!;
          expect(g.x + g.h * g.r).toBeCloseTo(real.z, 11);
          expect(part === 'new' ? Math.tanh(real.z) : 1 / (1 + Math.exp(-real.z))).toBeCloseTo(
            real.out,
            11,
          );
          if (i === 0 || i === 39) math(g.input, g.history, g.combine, g.activate);
          count++;
        }
      }
    });
  }
  expect(count).toBe(640);
  for (const w of [0.5, 1, 1.5])
    for (const bent of [true, false]) {
      const { slopes, links } = chain(w, 40, bent);
      expect(slopes[0]).toBeCloseTo(
        links.reduce((a, b) => a * b, 1),
        7,
      );
      math(feedbackSlope(w, 40, bent, slopes[0]!));
    }
});

it('reconstructs every cell of the two convolutions and pools, and every class probability', () => {
  let count = 0;
  for (const picture of [...samples, grid(SIZE)]) {
    const seen = recognise(picture);
    for (const stage of stages) {
      const layers = stage === 'score' ? seen.parts : seen[stage];
      for (let map = 0; map < layers.length; map++) {
        const width = stage === 'score' ? 1 : seen[stage][map]!.size;
        for (let r = 0; r < width; r++)
          for (let c = 0; c < width; c++) {
            const m = visionMath(picture, seen, { map, stage, r, c });
            const first = !map && !r && !c;
            if (m.kind === 'filter') {
              if (first) math(m.weighted, m.activation);
              const total = m.terms.flat().reduce((a, b) => a + b, m.bias);
              expect(total).toBeCloseTo(m.before, 10);
              expect(m.after).toBeCloseTo(Math.max(0, total), 10);
            } else if (m.kind === 'pool') {
              if (first) math(m.maximum);
              expect(m.value).toBe(Math.max(...m.window));
            } else {
              math(m.prob, m.score);
              expect(m.num / m.den).toBeCloseTo(seen.shares[map]!, 12);
            }
            count++;
          }
      }
    }
  }
  expect(count).toBe((samples.length + 1) * (6 * 500 + 8 * 80 + 4));
}, 20000);

it('computes a one-based origin in the padded image and counts only windows that fit', () => {
  const picture = samples[1]!,
    kernel = [-1, 0, 1, -2, 0, 2, -1, 0, 1];
  for (let padding = 0; padding <= 2; padding++)
    for (let stride = 1; stride <= 3; stride++)
      for (let dilation = 1; dilation <= 3; dilation++) {
        const slide = { padding, stride, dilation },
          out = convolve(picture, kernel, slide);
        let width = 0;
        while (width * stride + 2 * dilation < SIZE + 2 * padding) width++;
        expect(out.size).toBe(width);
        for (const r of [0, width - 1])
          for (const c of [0, width - 1]) {
            const z = at(out, r, c);
            const data = scanningMath(slide, [r, c], z);
            math(data.size, data.pixel);
            const [u, v] = data.start;
            const actual = kernel.reduce(
              (s, k, i) =>
                s +
                k *
                  at(
                    picture,
                    u! - 1 - padding + Math.floor(i / 3) * dilation,
                    v! - 1 - padding + (i % 3) * dilation,
                  ),
              0,
            );
            expect(actual).toBeCloseTo(z, 10);
          }
      }
});
