import { countTargets, forward, row, type Data, type TinyModel } from './tiny-gpt';

/** For the last linear projection L=H W, d(mean CE)/dW[r,c] is
 * sum_{tokens t} H[t,r] * (p[t,c] - 1{target[t]=c}) / N.
 * Deliberately recompute the contributions, without touching the training tape. */
export function outputCredit(net: TinyModel, data: Data, index: number) {
  const matrix = net.weights.output;
  if (!Number.isInteger(index) || index < 0 || index >= matrix.x.length)
    throw new RangeError('output');
  const component = Math.floor(index / matrix.cols);
  const candidate = index % matrix.cols;
  const n = countTargets(data.train);
  const rows = data.train.flatMap((sentence, line) => {
    const frame = forward(net, sentence.slice(0, -1));
    return sentence.slice(1).map((target, pos) => {
      const p = frame.probabilities[pos]![candidate]!;
      const y = Number(target === candidate);
      const h = row(frame.states, pos)[component]!;
      const raw = h * (p - y);
      return { line, pos, target, p, y, h, raw, value: raw / n };
    });
  });
  const mean = rows.reduce((sum, r) => sum + r.raw, 0) / n;
  return { component, candidate, n, rows, mean };
}

/** Ordered by token ID so the interval drawn in the UI matches the sampler exactly. */
export function tokenIntervals(probabilities: ArrayLike<number>) {
  let end = 0;
  return Array.from(probabilities, (p, id) => {
    const start = end;
    end += p;
    return { id, p, start, end };
  });
}

/** Highlight a relationship without inventing a rule from a few examples. */
export function countPairs(data: Data, first: number, answer: number) {
  const count = (sentences: number[][]) =>
    sentences.reduce((n, s) => n + Number(s[1] === first && s.at(-2) === answer), 0);
  return { train: count(data.train), held: count(data.test) };
}
