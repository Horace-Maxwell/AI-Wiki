import { describe, expect, it } from 'vitest';
import { layouts, makeMarks } from '../src/lib/classic-ml';
import { decode, encode, filled, redrawLoss, tidyLoss } from '../src/lib/shape-vae';
import fixture from './fixtures/shape-vae.json';
import { seeded } from '../src/lib/lesson-nets';
import {
  addNoise,
  backward,
  bell,
  betterWay,
  cleanGuess,
  CLOUD,
  contestRound,
  covered,
  forge,
  forward,
  generate,
  judge,
  newContest,
  noiseIn,
  schedule,
  small,
  softLoss,
  stepBack,
} from '../src/lib/generate-lab';

const data = makeMarks('moons');

describe('diffusion', () => {
  it('keeps less of the original at every step and ends near pure noise', () => {
    for (const kind of ['even', 'cosine'] as const)
      for (const steps of [10, 50]) {
        const keep = schedule(kind, steps);
        expect(keep[0]).toBe(1);
        expect(keep.at(-1)).toBeLessThan(0.002);
        keep.slice(1).forEach((k, i) => expect(k).toBeLessThan(keep[i]!));
      }
  });
  it('guesses what averaging many real (clean, noisy) pairs gives', () => {
    const random = seeded(4);
    for (const keep of [0.8, 0.3]) {
      const at = [0.3, 0.2] as const;
      let [x, y, n] = [0, 0, 0];
      for (let i = 0; i < 2_000_000; i++) {
        const d = data[Math.floor(random() * data.length)]!;
        const [a, b] = bell(random);
        const clean = [d.x + CLOUD * a, d.y + CLOUD * b] as const;
        const noisy = addNoise(clean, bell(random), keep);
        if (Math.hypot(noisy[0] - at[0], noisy[1] - at[1]) < 0.05)
          ((x += clean[0]), (y += clean[1]), n++);
      }
      const { guess, weights } = cleanGuess(data, at, keep);
      expect(Math.abs(guess[0] - x / n)).toBeLessThan(0.03);
      expect(Math.abs(guess[1] - y / n)).toBeLessThan(0.03);
      expect(weights.reduce((a, b) => a + b)).toBeCloseTo(1, 12);
    }
  });
  it('a step back with the true clean dot lands exactly on the less noisy one', () => {
    const [clean, noise] = [[0.4, -0.2] as const, [0.7, 1.1] as const];
    const back = stepBack(addNoise(clean, noise, 0.4), clean, 0.4, 0.7);
    addNoise(clean, noise, 0.7).forEach((v, i) => expect(back[i]).toBeCloseTo(v, 12));
    noiseIn(addNoise(clean, noise, 0.4), clean, 0.4).forEach((v, i) =>
      expect(v).toBeCloseTo(noise[i]!, 12),
    );
  });
  it('turns noise into dots spread like the data, with and without fresh noise', () => {
    const mean = (v: number[]) => v.reduce((a, b) => a + b) / v.length;
    for (const layout of layouts)
      for (const fresh of [true, false]) {
        const marks = makeMarks(layout);
        const made = generate(marks, schedule('cosine', 50), 600, fresh, { strength: 1 })[0]!;
        expect(Math.abs(mean(made.map((m) => m[0])) - mean(marks.map((m) => m.x)))).toBeLessThan(
          0.08,
        );
        expect(covered(marks, made)).toBeGreaterThan(0.95);
        const far = made.filter(
          (m) => Math.min(...marks.map((d) => Math.hypot(d.x - m[0], d.y - m[1]))) > 4 * CLOUD,
        );
        expect(far.length / made.length).toBeLessThan(0.02);
      }
  });
  it('steering gives the wanted colour', () => {
    const marks = makeMarks('corners');
    const made = generate(marks, schedule('cosine', 50), 300, false, { side: 1, strength: 1 })[0]!;
    const right = made.filter((m) => {
      const d = marks.map((x) => Math.hypot(x.x - m[0], x.y - m[1]));
      return marks[d.indexOf(Math.min(...d))]!.side === 1;
    });
    expect(right.length / made.length).toBeGreaterThan(0.95);
  });
});

describe('the contest', () => {
  it('backward matches a numerical slope for weights and inputs', () => {
    const net = small([2, 5, 4, 1], seeded(2));
    const x = [0.3, -0.6];
    const grad = new Float64Array(net.p.length);
    const dx = backward(net, forward(net, x), [1], grad);
    const h = 1e-6;
    grad.forEach((g, i) => {
      const was = net.p[i]!;
      net.p[i] = was + h;
      const up = forward(net, x).at(-1)![0]!;
      net.p[i] = was - h;
      const down = forward(net, x).at(-1)![0]!;
      net.p[i] = was;
      expect(g).toBeCloseTo((up - down) / (2 * h), 6);
    });
    dx.forEach((g, i) => {
      const at = (d: number) =>
        forward(
          net,
          x.map((v, j) => (j === i ? v + d : v)),
        ).at(-1)![0]!;
      expect(g).toBeCloseTo((at(h) - at(-h)) / (2 * h), 6);
    });
    expect(softLoss(0)).toBeCloseTo(Math.log(2), 12);
    expect(softLoss(-800)).toBe(800);
  });
  it('the arrow points uphill for the judge', () => {
    const c = newContest(3);
    for (let i = 0; i < 100; i++) contestRound(c, data, 0.003, 0.003);
    const at = [0.2, 0.4] as const;
    const way = betterWay(c, at);
    expect(Math.log(judge(c, [at[0] + 1e-4 * way[0], at[1] + 1e-4 * way[1]]))).toBeGreaterThan(
      Math.log(judge(c, at)),
    );
  });
  it('learns where the data is', () => {
    for (const layout of ['moons', 'ring'] as const) {
      const marks = makeMarks(layout);
      const c = newContest(1);
      for (let i = 0; i < 3000; i++) contestRound(c, marks, 0.004, 0.001);
      const random = seeded(9);
      const made = Array.from({ length: 300 }, () => forge(c, bell(random)));
      const off = made.filter(
        (m) => Math.min(...marks.map((d) => Math.hypot(d.x - m[0], d.y - m[1]))) > 0.2,
      );
      expect(off.length / 300).toBeLessThan(0.1);
      expect(covered(marks, made)).toBeGreaterThan(0.6);
    }
  }, 60000);
});

describe('the picture map', () => {
  it('matches PyTorch', () => {
    fixture.pictures.forEach((picture, i) => {
      const { middle, spread } = encode(picture);
      middle.forEach((v, j) => expect(v).toBeCloseTo(fixture.middle[i]![j]!, 4));
      spread.forEach((v, j) => expect(2 * Math.log(v)).toBeCloseTo(fixture.logvar[i]![j]!, 4));
      const made = decode(middle);
      made.forEach((v, j) => expect(v).toBeCloseTo(fixture.decoded[i]![j]!, 4));
      expect(redrawLoss(picture, made)).toBeCloseTo(fixture.redraw[i]!, 2);
      expect(tidyLoss(middle, spread)).toBeCloseTo(fixture.tidy[i]!, 3);
    });
  });
  it('redraws fresh shapes closely', () => {
    for (const kind of ['circle', 'square', 'triangle'] as const)
      for (const r of [3, 4.5, 6]) {
        const picture = filled(kind, r);
        const made = decode(encode(picture).middle);
        const error = made.reduce((s, v, i) => s + Math.abs(v - picture[i]!), 0) / picture.length;
        expect(error, `${kind} ${r}`).toBeLessThan(0.03);
      }
  });
});
