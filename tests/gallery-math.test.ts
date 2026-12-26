import { it, expect } from 'vitest';
import { renderToString } from 'katex';
import { demos } from '../src/data/demos';
import { galleryMath, weightExpression } from '../src/lib/gallery-math';
import {
  catExample,
  queryTrial,
  rateTrial,
  weightTrial,
  gameTrial,
  filterTrial,
} from '../src/lib/demo-calculations';
import { number as f } from '../src/lib/worked';
import { countTargets } from '../src/lib/tiny-gpt';
import { free, minimax, play } from '../src/lib/search-lab';
const cats = catExample();
it('renders every formula in every gallery frame and keeps labels in both languages', () => {
  for (const demo of demos) {
    for (let i = 0; i <= demo.end; i++) {
      const calc = galleryMath(demo.id, i, cats);
      expect(calc.length).toBeGreaterThan(0);
      for (const l of calc) {
        expect(l.zh.length * l.en.length).toBeGreaterThan(0);
        for (const tex of [l.rule, l.value]) {
          expect(tex).not.toMatch(/Infinity|NaN|undefined/);
          renderToString(tex, { strict: 'error', throwOnError: true, trust: false });
        }
      }
    }
  }
});
it('computes the token probability from the actual forward logits, distinct from the mean', () => {
  expect(countTargets(cats.data.train)).toBe(30);
  for (const [at, row] of cats.epochs.entries()) {
    const i = cats.data.vocab.indexOf('sleeps');
    const p = Math.exp(row.logits[i]!) / row.logits.reduce((s, x) => s + Math.exp(x), 0);
    expect(p).toBeCloseTo(row.sleeps, 13);
    const [a, b] = galleryMath('train-gpt', at, cats);
    expect(a!.value).toContain(f(p));
    expect(b!.value).toContain(f(row.train));
    expect(b!.value).toContain(f(-Math.log(p)));
  }
});
it('recomputes the two-key read, window sums, best reply and optimizer trajectories from their scalar definitions', () => {
  for (let i = 0; i <= 8; i++) {
    const r = queryTrial(i),
      w = 1 / (1 + Math.exp(-r.y / Math.sqrt(2)));
    expect(r.weights[1]!).toBeCloseTo(w, 12);
    expect(r.out[0]!).toBeCloseTo(2 - w, 12);
    expect(r.out[1]!).toBeCloseTo(3 * w, 12);
    const x = filterTrial(i);
    expect(x.out).toBe(x.plus - x.minus);
  }
  for (let i = 0; i <= 4; i++) {
    const r = gameTrial(i);
    expect(Math.min(...free(r.board).map((j) => minimax(play(r.board, j)).value))).toBe(r.value);
  }
  for (let i = 0; i <= 12; i++) {
    const r = rateTrial(i);
    expect(r.a.x).toBeCloseTo(2 * 0.76 ** i, 12);
    expect(r.b.x).toBeCloseTo(2 * (-1.04) ** i, 12);
  }
  const bp = weightTrial(5);
  expect(weightExpression(4).value).toContain(String(bp.old.dW1));
  expect(weightExpression(5).value).toContain(f(bp.after.loss));
});
