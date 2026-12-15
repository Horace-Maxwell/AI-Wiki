/** Reasoning with chances: one test, a small network of causes, and a hidden chain. */
import { seeded } from './lesson-nets';

// --- One test. ---
export type Check = { before: number; hit: number; alarm: number };
/** Chance after seeing the result; a certain impossibility leaves nothing to divide by. */
export function update({ before, hit, alarm }: Check, positive: boolean) {
  const yes = before * (positive ? hit : 1 - hit);
  const no = (1 - before) * (positive ? alarm : 1 - alarm);
  return { yes, no, after: yes + no ? yes / (yes + no) : undefined };
}

// --- A network of causes. Every item is yes or no. ---
export type Item = {
  id: string;
  parents: number[];
  /** Chance of yes for each mix of the parents; the first parent is the highest bit. */
  table: number[];
};
export const garden = (): Item[] => [
  { id: 'rain', parents: [], table: [0.3] },
  { id: 'sprinkler', parents: [0], table: [0.5, 0.1] },
  { id: 'lawn', parents: [0, 1], table: [0.02, 0.9, 0.9, 0.98] },
  { id: 'street', parents: [0], table: [0.05, 0.9] },
];
export type Seen = (boolean | undefined)[];
export const line = (item: Item, world: readonly boolean[]) =>
  item.parents.reduce((s, p) => s * 2 + (world[p] ? 1 : 0), 0);
export const factor = (item: Item, i: number, world: readonly boolean[]) => {
  const yes = item.table[line(item, world)]!;
  return world[i] ? yes : 1 - yes;
};
/** Every possible world with its chance, most likely first is up to the caller. */
export function worlds(net: readonly Item[]) {
  return Array.from({ length: 2 ** net.length }, (_, n) => {
    const world = net.map((_, i) => ((n >> (net.length - 1 - i)) & 1) === 0);
    const factors = net.map((item, i) => factor(item, i, world));
    return { world, factors, chance: factors.reduce((a, b) => a * b, 1) };
  });
}
export const fits = (world: readonly boolean[], seen: Seen) =>
  seen.every((s, i) => s === undefined || s === world[i]);
/** Chance of yes for each item, given what was seen; undefined when that cannot happen. */
export function beliefs(net: readonly Item[], seen: Seen) {
  const left = worlds(net).filter((w) => fits(w.world, seen));
  const all = left.reduce((s, w) => s + w.chance, 0);
  return {
    all,
    yes: net.map((_, i) =>
      all ? left.filter((w) => w.world[i]).reduce((s, w) => s + w.chance, 0) / all : undefined,
    ),
  };
}
export function dream(net: readonly Item[], random: () => number) {
  const world: boolean[] = [];
  net.forEach((item, i) => (world[i] = random() < item.table[line(item, world)]!));
  return world;
}
/** Makes up worlds and keeps those that fit what was seen. */
export function sample(net: readonly Item[], seen: Seen, count: number, seed: number) {
  const random = seeded(seed);
  const all = Array.from({ length: count }, () => dream(net, random));
  const kept = all.filter((w) => fits(w, seen));
  return {
    kept: kept.length,
    yes: net.map((_, i) =>
      kept.length ? kept.filter((w) => w[i]).length / kept.length : undefined,
    ),
  };
}

// --- A hidden chain: the weather, seen only through umbrellas. ---
export type Chain = {
  /** Chance of rain on the first day. */
  first: number;
  /** Chance that tomorrow is like today. */
  stay: number;
  /** Chance of an umbrella on a dry and on a rainy day. */
  umbrella: [number, number];
};
type Two = [number, number];
export const see = (c: Chain, state: 0 | 1, umbrella: boolean | undefined) =>
  umbrella === undefined ? 1 : umbrella ? c.umbrella[state] : 1 - c.umbrella[state];
export const move = (c: Chain, from: number, to: number) => (from === to ? c.stay : 1 - c.stay);
const scale = (v: Two): Two => {
  const s = v[0] + v[1];
  return s ? [v[0] / s, v[1] / s] : [0.5, 0.5];
};
/** Index 0 is dry, 1 is rain. `now` uses the past only; `later` uses every day. */
export function follow(c: Chain, days: readonly (boolean | undefined)[]) {
  const guess: Two[] = [];
  const now: Two[] = [];
  days.forEach((d, t) => {
    const p = now[t - 1];
    guess.push(
      p
        ? ([0, 1].map((to) => p[0] * move(c, 0, to) + p[1] * move(c, 1, to)) as Two)
        : [1 - c.first, c.first],
    );
    now.push(scale([guess[t]![0] * see(c, 0, d), guess[t]![1] * see(c, 1, d)]));
  });
  const later: Two[] = [];
  let back: Two = [1, 1];
  for (let t = days.length - 1; t >= 0; t--) {
    later[t] = scale([now[t]![0] * back[0], now[t]![1] * back[1]]);
    const b = back;
    back = scale(
      [0, 1].map((from) =>
        [0, 1].reduce((s, to) => s + move(c, from, to) * see(c, to as 0 | 1, days[t]) * b[to]!, 0),
      ) as Two,
    );
  }
  return { guess, now, later };
}
/** The single most likely story, found by remembering the best way into each state (Viterbi). */
export function bestStory(c: Chain, days: readonly (boolean | undefined)[]) {
  const best: Two[] = [];
  const from: Two[] = [];
  days.forEach((d, t) => {
    const p = best[t - 1];
    from.push([0, 0]);
    best.push(
      [0, 1].map((to) => {
        if (!p) return Math.log((to ? c.first : 1 - c.first) * see(c, to as 0 | 1, d));
        const ways = [0, 1].map((s) => p[s]! + Math.log(move(c, s, to)));
        from[t]![to] = ways[1]! > ways[0]! ? 1 : 0;
        return Math.max(...ways) + Math.log(see(c, to as 0 | 1, d));
      }) as Two,
    );
  });
  const story: number[] = [];
  let at = best.at(-1)![1] > best.at(-1)![0] ? 1 : 0;
  for (let t = days.length - 1; t >= 0; t--) {
    story.unshift(at);
    at = from[t]![at]!;
  }
  return { story, chance: Math.exp(Math.max(...best.at(-1)!)) };
}
