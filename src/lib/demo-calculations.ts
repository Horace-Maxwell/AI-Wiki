/** Short, inspectable experiments at the door to each full explainer.
 * Every result keeps its original units. UI rounding is display-only.
 */
import { corpora, createModel, forward, readData, meanLoss, trainOne, row } from './tiny-gpt';
import { kvBytes, groupOf } from './kv-lab';
import { attend, qkv } from './lesson-llm';
import { backprop, convolve, fade } from './lesson-nets';
import { free, minimax, play, bestLine } from './search-lab';
import { update } from './chance-lab';
import { retrieveShop } from './assistant-examples';

export const catCorpus = corpora[2]!;
export const catRate = 0.03;
export const catSteps = 24;
export const catPrompt = 'a small cat';
export function catExample() {
  const data = readData(catCorpus);
  if (typeof data === 'string') throw Error(data);
  const prompt = data.train[0]!.slice(0, -2);
  const net = createModel(data.vocab.length);
  const epochs = Array.from({ length: catSteps + 1 }, (_, i) => {
    if (i > 0) trainOne(net, data.train, catRate);
    const trace = forward(net, prompt);
    const all = trace.probabilities.at(-1)!;
    const logits = Array.from(row(trace.logits, prompt.length - 1));
    const sleeps = all[data.vocab.indexOf('sleeps')]!;
    const runs = all[data.vocab.indexOf('runs')]!;
    const rest = all.reduce(
      (sum, p, id) => sum + (['sleeps', 'runs'].includes(data.vocab[id]!) ? 0 : p),
      0,
    );
    return { sleeps, runs, rest, train: meanLoss(net, data.train), tokens: all, logits };
  });
  return { epochs, data };
}
export type CatTrace = ReturnType<typeof catExample>;
export function sharedHeads(at: number) {
  const heads = 8 >> at;
  return {
    heads,
    bytes: kvBytes(2048, heads),
    map: Array.from({ length: 8 }, (_, i) => groupOf(i, heads)),
  };
}
const dotCases = [
  [
    [2, 3],
    [4, 5],
  ],
  [
    [2, 3, 9],
    [4, 5],
  ],
  [
    [2, 3],
    [4, 5, 9],
  ],
  [[], []],
] as const;
export function dotTrial(at: number) {
  const [a, b] = dotCases[at]!;
  const width = Math.min(a.length, b.length);
  const terms = Array.from({ length: width }, (_, i) => a[i]! * b[i]!);
  return {
    a,
    b,
    terms,
    dot: terms.reduce((a, b) => a + b, 0),
    valid: a.length === b.length,
    width,
  };
}
/** Use the same projections as QkvSteps. Change only the second coordinate
 * in the last query. Keys and values stay fixed for this intervention. */
export function queryTrial(at: number) {
  const y = (at - 4) * 0.5;
  return {
    ...attend(1, {
      ...qkv,
      Wq: [
        [1, 0],
        [0, y],
      ],
    }),
    y,
  };
}
export function weightTrial(at: number) {
  const x = 2,
    w = 0.5,
    v = 1.5,
    target = 2;
  const old = backprop(x, w, v, target);
  const next = w - 0.05 * old.dW1;
  const after = backprop(x, next, v, target);
  return { x, w, v, target, old, next, after, focus: at, shown: at === 5 ? after : old };
}
export const pixelRows = ['00011', '00011', '00011', '01111', '01111'].map((row) =>
  [...row].map(Number),
);
export const stencil = [
  [-1, 0, 1],
  [-1, 0, 1],
  [-1, 0, 1],
];
export function filterTrial(at: number) {
  const y = Math.floor(at / 3),
    x = at % 3;
  const values = convolve(pixelRows, stencil);
  const cut = pixelRows.slice(y, y + 3).map((row) => row.slice(x, x + 3));
  const plus = cut.reduce((sum, row) => sum + row[2]!, 0),
    minus = cut.reduce((sum, row) => sum + row[0]!, 0);
  return { x, y, cut, values, plus, minus, out: values[y]![x]! };
}
export function recallTrial(at: number) {
  const impulse = [1, ...Array<number>(10).fill(0)];
  const short = fade(impulse, 0.5),
    long = fade(impulse, 0.9);
  return { short, long, a: short[at]!, b: long[at]! };
}
export const voters = [
  [1, 2, 0],
  [-3, -1, 1],
  [2, -3, 1],
  [-3, 4, 0],
  [5, 2, 0],
  [-5, -4, 1],
  [1, -7, 1],
] as const;
export function voteTrial(at: number) {
  const count = at * 2 + 1;
  const neighbors = voters
    .map(([x, y, c]) => ({ x, y, c, distance: Math.hypot(x, y) }))
    .sort((a, b) => a.distance - b.distance);
  const blue = neighbors.slice(0, count).filter((n) => n.c).length;
  return { count, neighbors, blue, gold: count - blue, radius: neighbors[count - 1]!.distance };
}
export const puzzle = 'X.O..X.O.';
export const movesForX = free(puzzle);
export function gameTrial(at: number) {
  const index = movesForX[at]!;
  const board = play(puzzle, index);
  const line = bestLine(board);
  return { ...minimax(board), index, board, line };
}
export function returnTrial(at: number) {
  const discount = at / 10;
  return { discount, now: 4, later: 10 * discount ** 2 };
}
/** The t index samples a linear cumulative signal-power schedule, using
 * the same standard normal draw per point at each slider position.
 * A coupled comparison of marginals, not a sample path of a Markov chain.
 */
export function ringTrial(at: number) {
  const keep = 1 - at / 12;
  const strength = Math.sqrt(keep);
  const noise = Math.sqrt(1 - keep);
  let state = 13;
  const rand = () => (state = (Math.imul(1664525, state) + 1013904223) >>> 0) / 4294967296;
  const points = Array.from({ length: 96 }, (_, i) => {
    const a = (Math.PI * 2 * i) / 96,
      r = Math.sqrt(-2 * Math.log(1 - rand())),
      b = Math.PI * 2 * rand();
    const nx = r * Math.cos(b),
      ny = r * Math.sin(b);
    const x = 1.6 * strength * Math.cos(a) + noise * nx,
      y = 1.6 * strength * Math.sin(a) + noise * ny;
    return { x, y, nx, ny };
  });
  return { strength, noise, points };
}
export const noteOrder = [1, 0, 2, 3];
export function noteTrial(at: number) {
  return retrieveShop(noteOrder[at]!);
}
export function filterMail(at: number) {
  const spam = (at + 1) * 20;
  const flaggedSpam = spam * 0.9;
  const falseAlarms = (1000 - spam) * 0.05;
  const { after } = update({ before: spam / 1000, hit: 0.9, alarm: 0.05 }, true);
  return { spam, flaggedSpam, falseAlarms, after: after! };
}
/** Minimize f(x)=x^2, gradient = 2x. At 1.02 the distance grows 4%
 * per step. Never auto-scale away the divergence. */
export function rateTrial(at: number) {
  const curve = (rate: number) => {
    let x = 2;
    return Array.from({ length: 13 }, (_, i) => {
      if (i) x -= rate * 2 * x;
      return { x, loss: x ** 2 };
    });
  };
  const stable = curve(0.12),
    large = curve(1.02);
  return { stable, large, a: stable[at]!, b: large[at]! };
}
