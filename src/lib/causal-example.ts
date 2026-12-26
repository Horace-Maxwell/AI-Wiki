import { softmax } from './lesson-nets';

/** Same row and scale as the article's Python example. Query 1 is [1,0],
 * so the second coordinate of each key cancels from all three dot products.
 * Values still use both coordinates. The mask acts before normalization. */
export function causalExample(word: number, second: number, masked: boolean) {
  const keys = [
    [1, 0],
    [0, 1],
    [word, second],
  ];
  const scores = keys.map(([x]) => x / Math.SQRT2);
  const mix = softmax(masked ? [scores[0], -Infinity, -Infinity] : scores);
  const out = [0, 1].map((j) => mix.reduce((sum, p, i) => sum + p * keys[i][j], 0));
  return { keys, scores, mix, out };
}

/** The two paired interventions from the six guided frames. */
export function maskFrame(step: number) {
  const changed = step === 2 || step >= 4;
  return causalExample(changed ? 8 : 1, changed ? -3 : 1, step >= 3);
}
