/** Small, checkable pieces for the language-model lessons. */
import { softmax } from './lesson-nets';
import { intervals, selectInterval } from './sampling-strip';
export const wordsOf = (text: string) => text.toLowerCase().split(/\s+/).filter(Boolean);

/** Count which word follows which. */
export function followers(text: string) {
  const words = wordsOf(text);
  const table = new Map<string, Map<string, number>>();
  words.slice(0, -1).forEach((word, i) => {
    const row = table.get(word) ?? new Map<string, number>();
    const next = words[i + 1]!;
    row.set(next, (row.get(next) ?? 0) + 1);
    table.set(word, row);
  });
  return table;
}
export function pickFrom(row: ReadonlyMap<string, number>, random = Math.random) {
  const choice = selectInterval(intervals([...row.values()]), random());
  return [...row.keys()][choice]!;
}

/** Byte-pair merging on a handful of words. Ties go to the pair met first. */
export function pairCounts(words: readonly (readonly string[])[]) {
  const counts = new Map<string, number>();
  for (const word of words)
    for (let i = 0; i + 1 < word.length; i++) {
      const pair = `${word[i]} ${word[i + 1]}`;
      counts.set(pair, (counts.get(pair) ?? 0) + 1);
    }
  return [...counts].sort((a, b) => b[1] - a[1]);
}
export function mergePair(words: readonly (readonly string[])[], pair: string) {
  const [a, b] = pair.split(' ') as [string, string];
  return words.map((word) => {
    const out: string[] = [];
    for (let i = 0; i < word.length; i++)
      if (word[i] === a && word[i + 1] === b) {
        out.push(a + b);
        i++;
      } else out.push(word[i]!);
    return out;
  });
}

/** Weighted average of value lists. */
export const mix = (weights: readonly number[], values: readonly (readonly number[])[]) =>
  values[0]!.map((_, k) => values.reduce((sum, v, i) => sum + weights[i]! * v[k]!, 0));

/** The two-token attention example from the query, key, value lesson. */
export const qkv = {
  x: [
    [1, 0],
    [1, 1],
  ],
  Wq: [
    [1, 0],
    [0, 2],
  ],
  Wk: [
    [1, 1],
    [0, 1],
  ],
  Wv: [
    [2, 0],
    [-1, 3],
  ],
};
const times = (v: readonly number[], w: readonly (readonly number[])[]) =>
  w[0]!.map((_, c) => v.reduce((sum, value, i) => sum + value * w[i]![c]!, 0));
export function attend(reader: number, tables = qkv, scale = true) {
  const q = times(tables.x[reader]!, tables.Wq);
  const k = tables.x.map((x) => times(x, tables.Wk));
  const v = tables.x.map((x) => times(x, tables.Wv));
  const scores = k.map((key) => key.reduce((sum, value, i) => sum + value * q[i]!, 0));
  const scaled = scores.map((s) => (scale ? s / Math.sqrt(q.length) : s));
  const weights = softmax(scaled);
  return { q, k, v, scores, scaled, weights, out: mix(weights, v) };
}

/** Held-out loss of the site's own small model, printed while it was trained. */
export const lossLog = [
  7.622, 4.392, 4.191, 4.111, 4.055, 4.008, 3.977, 3.952, 3.925, 3.904, 3.881, 3.862, 3.853, 3.843,
  3.841,
];
