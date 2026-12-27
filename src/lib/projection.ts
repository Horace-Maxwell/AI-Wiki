import { row, SIZE, WIDTH, type TinyModel, type Forward } from './tiny-gpt';

export const projections = ['query', 'key', 'value'] as const;
export type Projection = (typeof projections)[number];
// Use the tensors of the selected checkpoint, including the real RMS-normalized
// input and the correct column of the concatenated two-head projection.
export function projectCell(
  model: TinyModel,
  trace: Forward,
  part: Projection,
  position: number,
  head: number,
  axis: number,
) {
  const target = { query: trace.q, key: trace.k, value: trace.v }[part];
  if (
    !projections.includes(part) ||
    ![position, head, axis].every(Number.isInteger) ||
    position < 0 ||
    position >= trace.x.rows ||
    head < 0 ||
    head >= WIDTH / SIZE ||
    axis < 0 ||
    axis >= SIZE
  )
    throw new RangeError('Projection coordinate');
  const column = head * SIZE + axis;
  const inputs = row(trace.norm, position);
  const w = model.weights[part];
  const steps = Array.from(inputs, (x, i) => {
    const value = row(w, i)[column]!;
    return { x, weight: value, product: x * value };
  });
  const vector = Array.from(row(target, position).slice(head * SIZE, (head + 1) * SIZE));
  const sum = steps.reduce((s, q) => s + q.product, 0);
  return { steps, vector, sum, column, actual: vector[axis]!, position, axis };
}

export function headContributions(trace: Forward, position: number, head: number, axis: number) {
  if (
    ![position, head, axis].every(Number.isInteger) ||
    position < 0 ||
    position >= trace.x.rows ||
    head < 0 ||
    head >= trace.heads.length ||
    axis < 0 ||
    axis >= SIZE
  )
    throw new RangeError('Attention coordinate');
  const column = head * SIZE + axis;
  const { prob } = trace.heads[head]![position]!;
  const parts = Array.from(prob, (weight, i) => {
    const v = row(trace.v, i)[column]!;
    return { weight, v, term: weight * v };
  });
  const sum = parts.reduce((s, p) => s + p.term, 0);
  return { parts, sum, actual: row(trace.out, position)[column]! };
}
