import { createModel, forward, HEADS, SIZE, WIDTH, type TinyModel } from './tiny-gpt';

/** A derivative of ONE next-token loss. Use independent gradient buffers,
 * evaluate only the relevant prefix and seed the last loss alone. This
 * network has a single attention block, so earlier queries have zero gradient.
 * The caller's training gradients, parameters and optimizer never change. */
export function attentionCredit(
  net: TinyModel,
  sentence: number[],
  pos: number,
  head: number,
  axis: number,
) {
  if (
    ![pos, head, axis].every(Number.isInteger) ||
    pos < 0 ||
    pos >= sentence.length - 1 ||
    head < 0 ||
    head >= HEADS ||
    axis < 0 ||
    axis >= SIZE
  )
    throw RangeError('Attention credit');
  const copy = createModel(net.weights.output.cols);
  for (const name of Object.keys(copy.weights) as (keyof TinyModel['weights'])[])
    copy.weights[name].x.set(net.weights[name].x);
  const ids = sentence.slice(0, pos + 1),
    target = sentence[pos + 1]!;
  const trace = forward(copy, ids, sentence.slice(1, pos + 2));
  trace.logits.g.fill(0, 0, pos * trace.logits.cols);
  trace.backward();
  const h = trace.heads[head]![pos]!,
    start = head * SIZE;
  const slot = (row: number, d = axis) => row * WIDTH + start + d;
  const qi = slot(pos);
  const query = trace.q.x[qi]!,
    qGrad = trace.q.g[qi]!,
    incoming = trace.out.g[qi]!;
  const dp = ids.map((_, j) => {
    let sum = 0;
    for (let d = 0; d < SIZE; d++) sum += trace.out.g[slot(pos, d)]! * trace.v.x[slot(j, d)]!;
    return sum;
  });
  const mean = dp.reduce((s, x, j) => s + h.prob[j]! * x, 0);
  const paths = ids.map((id, j) => {
    const p = h.prob[j]!,
      ds = p * (dp[j]! - mean);
    const at = slot(j);
    const k = trace.k.x[at]!,
      v = trace.v.x[at]!;
    return {
      id,
      p,
      k,
      v,
      dp: dp[j]!,
      ds,
      dq: (ds * k) / Math.sqrt(SIZE),
      dk: (ds * query) / Math.sqrt(SIZE),
      dv: p * incoming,
      fromTapeK: trace.k.g[at]!,
      fromTapeV: trace.v.g[at]!,
    };
  });
  return {
    target,
    prediction: trace.probabilities[pos]![target]!,
    loss: trace.losses[pos]!,
    incoming,
    mean,
    query,
    qGrad,
    paths,
  };
}
