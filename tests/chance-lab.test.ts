import { describe, expect, it } from 'vitest';
import {
  beliefs,
  bestStory,
  dream,
  fits,
  follow,
  garden,
  sample,
  see,
  update,
  worlds,
  type Chain,
  type Seen,
} from '../src/lib/chance-lab';
import { seeded } from '../src/lib/lesson-nets';

describe('one test', () => {
  it('matches counting people', () => {
    // 1,000 people, 10 ill: 9 of them test positive, and so do 99 of the 990 healthy ones.
    const r = update({ before: 0.01, hit: 0.9, alarm: 0.1 }, true);
    expect(r.after).toBeCloseTo(9 / (9 + 99), 12);
    expect(update({ before: 0.01, hit: 0.9, alarm: 0.1 }, false).after).toBeCloseTo(
      1 / (1 + 891),
      12,
    );
    expect(update({ before: 0, hit: 0.9, alarm: 0 }, true).after).toBeUndefined();
  });
});

describe('the garden', () => {
  const net = garden();
  it('has chances that add up to 1', () => {
    expect(worlds(net).reduce((s, w) => s + w.chance, 0)).toBeCloseTo(1, 12);
  });
  it('agrees with a million made-up worlds', () => {
    const random = seeded(3);
    const all = Array.from({ length: 1_000_000 }, () => dream(net, random));
    const cases: Seen[] = [
      [undefined, undefined, undefined, undefined],
      [undefined, undefined, true, undefined],
      [undefined, undefined, true, true],
      [false, undefined, true, undefined],
    ];
    for (const seen of cases) {
      const kept = all.filter((w) => fits(w, seen));
      beliefs(net, seen).yes.forEach((b, i) =>
        expect(Math.abs(b! - kept.filter((w) => w[i]).length / kept.length)).toBeLessThan(0.004),
      );
    }
  });
  it('one cause explains the other away', () => {
    const at = (seen: Seen) => beliefs(net, seen).yes[1]!;
    const none: Seen = [undefined, undefined, undefined, undefined];
    const wet: Seen = [undefined, undefined, true, undefined];
    expect(at(wet)).toBeGreaterThan(at(none));
    expect(at([undefined, undefined, true, true])).toBeLessThan(at(wet));
    // With rain settled, the street says nothing more about the sprinkler.
    expect(at([true, undefined, undefined, true])).toBeCloseTo(
      at([true, undefined, undefined, undefined]),
      12,
    );
  });
  it('sampling comes close', () => {
    const seen: Seen = [undefined, undefined, true, undefined];
    const s = sample(net, seen, 20000, 1);
    expect(Math.abs(s.yes[0]! - beliefs(net, seen).yes[0]!)).toBeLessThan(0.02);
  });
});

describe('the hidden chain', () => {
  it('matches adding up every possible story', () => {
    const random = seeded(6);
    for (let n = 0; n < 40; n++) {
      const c: Chain = {
        first: random(),
        stay: 0.1 + 0.8 * random(),
        umbrella: [random(), random()],
      };
      const days = Array.from({ length: 7 }, () => {
        const r = random();
        return r < 0.2 ? undefined : r < 0.6;
      });
      const stories = (length: number) =>
        Array.from({ length: 2 ** length }, (_, k) => {
          const s = Array.from({ length }, (_, t) => ((k >> t) & 1) as 0 | 1);
          let p = s[0] ? c.first : 1 - c.first;
          s.forEach((x, t) => {
            if (t) p *= x === s[t - 1] ? c.stay : 1 - c.stay;
            p *= see(c, x, days[t]);
          });
          return { s, p };
        });
      const rain = (list: ReturnType<typeof stories>, t: number) =>
        list.filter((x) => x.s[t]).reduce((a, x) => a + x.p, 0) / list.reduce((a, x) => a + x.p, 0);
      const r = follow(c, days);
      const all = stories(7);
      days.forEach((_, t) => {
        expect(r.now[t]![1]).toBeCloseTo(rain(stories(t + 1), t), 9);
        expect(r.later[t]![1]).toBeCloseTo(rain(all, t), 9);
      });
      const top = all.reduce((a, b) => (b.p > a.p ? b : a));
      const story = bestStory(c, days);
      expect(story.chance).toBeCloseTo(top.p, 12);
      // Two stories can tie, so compare the chance of the story it gives.
      expect(all.find((x) => x.s.join() === story.story.join())!.p).toBeCloseTo(top.p, 12);
    }
  });
});
