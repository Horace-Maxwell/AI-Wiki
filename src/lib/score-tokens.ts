import { MiniTransformer, softmax } from './mini-transformer';

export const examples = [
  'a neural network learns from data',
  'the gradient of the loss',
  'the model learns to predict the next token',
];
export type Prediction = {
  target: number;
  best: number;
  rank: number;
  probability: number;
  bestProbability: number;
  loss: number;
  gradient: number;
};

export function targetLoss(logits: ArrayLike<number>, target: number): Prediction {
  if (!Number.isInteger(target) || target < 0 || target >= logits.length)
    throw RangeError('Target outside vocabulary');
  const p = softmax(logits);
  let best = 0,
    rank = 1;
  for (let i = 0; i < logits.length; i++) {
    if (logits[i]! > logits[best]!) best = i;
    if (logits[i]! > logits[target]! || (logits[i] === logits[target] && i < target)) rank++;
  }
  // A log-sum-exp shift keeps the loss finite even when a probability underflows.
  const max = logits[best]!;
  let total = 0;
  for (let j = 0; j < logits.length; j++) total += Math.exp(logits[j]! - max);
  return {
    target,
    best,
    rank,
    probability: p[target]!,
    bestProbability: p[best]!,
    loss: max - logits[target]! + Math.log(total),
    gradient: p[target]! - 1,
  };
}

export function inspectSentence(model: MiniTransformer, text: string) {
  const norm = text.toLowerCase().replace(/\s+/g, ' ').trimEnd();
  const ids = model.encode(text);
  if (ids.map((id) => model.token(id)).join('') !== norm) return { issue: 'unknown' } as const;
  if (ids.length < 2) return { issue: 'short' } as const;
  if (ids.length > model.manifest.config.context + 1)
    return { issue: 'long', size: ids.length } as const;
  const feed = model.decoder();
  // Use the actual preceding piece every time, even when the model was wrong.
  const rows = ids.slice(1).map((target, i) => targetLoss(feed(ids[i]!).logits, target));
  return {
    issue: null,
    rows,
    ids,
    summary: lossSummary(rows),
    tokens: ids.map((id) => model.token(id)),
  } as const;
}
export type Sentence = Extract<ReturnType<typeof inspectSentence>, { issue: null }>;
export function lossSummary(rows: Prediction[]) {
  if (!rows.length) throw RangeError('No scored tokens');
  const mean = rows.reduce((s, r) => s + r.loss, 0) / rows.length;
  const correct = rows.filter((r) => r.best === r.target).length;
  return {
    correct,
    mean,
    hits: correct / rows.length,
    perplexity: Math.exp(mean),
    geometric: Math.exp(-mean),
    worst: rows.reduce((k, r, i) => (r.loss > rows[k]!.loss ? i : k), 0),
    best: rows.reduce((k, r, i) => (r.loss < rows[k]!.loss ? i : k), 0),
  };
}

/** Intermediate log entries are zero-based loop indices read after the update.
 * The final point is written separately, after the loop. */
export const updatesAt = (sample: number, count: number) =>
  sample === count - 1 ? 1000 * sample : 1000 * sample + 1;
