import type { HeadTrace, LayerTrace } from './mini-transformer';

/** Physical order matters. MiniTransformer adds each term into a Float32Array.
 * Reproduce exactly the accumulation feeding the output projection. */
export function weightedValue(head: HeadTrace, token: number, column: number, disabled = false) {
  const contributions = head.weights[token]!.map((prob, i) => head.v[i]![column]! * prob);
  const raw = contributions.reduce((sum, v) => Math.fround(sum + v), 0);
  return { contributions, raw, actual: disabled ? 0 : raw };
}
export function headShares(
  trace: LayerTrace,
  index: number,
  focus: number,
  head: number,
  at: number,
  off: ReadonlySet<string>,
) {
  const active = trace.heads.filter((_, h) => !off.has(`${index}.${h}`));
  const reader = trace.heads[head]!.weights[at]!;
  const selected = index === focus;
  const weights = selected
    ? reader
    : reader.map(
        (_, i) => active.reduce((sum, h) => sum + h.weights[at]![i]!, 0) / (active.length || 1),
      );
  const disabled = selected ? off.has(`${index}.${head}`) : !active.length;
  return { weights, selected, disabled, live: active.length };
}
export function activeShare(probs: readonly number[]) {
  let index = 0;
  for (let k = 1; k < probs.length; k++) if (probs[k]! > probs[index]!) index = k;
  return { index, weight: probs[index]! };
}
/** Plot the active head's strongest incoming paths. A bar and numeric table
 * preserve every weight, including ones too thin to distinguish. */
export function headArcs(weights: readonly number[], at: number, col: number) {
  return weights
    .flatMap((weight, i) => {
      if (i > at || weight < 0.004) return [];
      const x = i * col + col / 2,
        y = at * col + col / 2;
      const h = 17 + 26 * Math.sqrt((at - i) / Math.max(at, 1));
      const path =
        at === i
          ? `M${x - 6} 50 C${x - 34} 16 ${x + 34} 16 ${x + 6} 50`
          : `M${x} 50 C${x + (y - x) * 0.22} ${50 - h} ${x + (y - x) * 0.83} ${50 - h} ${y - 5} 50`;
      return [{ weight, i, path }];
    })
    .sort((a, b) => a.weight - b.weight);
}
export function normalizedPrompt(text: string) {
  return text.toLowerCase().replace(/\s+/g, ' ').trimEnd();
}
export function normalizeState(params: URLSearchParams, layers: number, heads: number) {
  const layer = Number(params.get('layer')),
    head = Number(params.get('head'));
  const position = Number(params.get('position'));
  const start = Number.isInteger(layer) && layer >= 1 && layer <= layers ? layer - 1 : 0;
  const selected = Number.isInteger(head) && head >= 1 && head <= heads ? head - 1 : 0;
  const off = new Set<string>();
  for (let i = 0; i < layers; i++)
    for (let j = 0; j < heads; j++) {
      const tag = `${i}.${j}`;
      if (params.get('off')?.split(',').includes(tag)) off.add(tag);
    }
  return {
    start,
    selected,
    off,
    position: Number.isInteger(position) && position > 0 ? position - 1 : undefined,
    mlp: params.get('phase') === 'mlp',
  };
}

/** Keep edited prompts out of URLs. A locale change in the same tab can
 * consume the prompt once. It is never part of a shareable link. */
export interface HeadSelection {
  text: string;
  sequence?: number[];
  initial?: string;
  added: number;
  source?: number;
  dim: number;
  delta?: number;
  visible: boolean;
}
const selectionKey = 'aiwiki:transformer:transfer:1';
export function keepSelection(storage: Storage, state: HeadSelection) {
  storage.setItem(selectionKey, JSON.stringify({ time: Date.now(), state }));
}
export function restoreSelection(
  storage: Storage,
  vocab: number,
  width: number,
): HeadSelection | undefined {
  const raw = storage.getItem(selectionKey);
  if (!raw) return;
  storage.removeItem(selectionKey);
  try {
    const { time, state: s } = JSON.parse(raw);
    if (
      !Number.isFinite(time) ||
      time > Date.now() ||
      Date.now() - time > 60000 ||
      !s ||
      typeof s.text !== 'string' ||
      s.text.length > 64000 ||
      typeof s.visible !== 'boolean'
    )
      return;
    if (
      s.sequence !== undefined &&
      (!Array.isArray(s.sequence) ||
        !s.sequence.length ||
        s.sequence.length > 64000 ||
        !s.sequence.every((v: number) => Number.isInteger(v) && v >= 0 && v < vocab))
    )
      return;
    if (
      !Number.isInteger(s.added) ||
      s.added < 0 ||
      s.added >= (s.sequence?.length ?? 1) ||
      (s.added > 0 && typeof s.initial !== 'string')
    )
      return;
    if (
      !Number.isInteger(s.dim) ||
      s.dim < 0 ||
      s.dim >= width ||
      (s.delta !== undefined &&
        (!Number.isFinite(s.delta) || Math.abs(s.delta) > 4 || !Number.isInteger(s.delta * 10))) ||
      (s.source !== undefined && (!Number.isInteger(s.source) || s.source < 0))
    )
      return;
    return s;
  } catch {
    return;
  }
}

/** Recompute one visible row without mutating the model. The column is a
 * query feature, shared by every key compared with this query. V stays fixed.
 * Accumulate as in MiniTransformer.run. The dot-product reduction uses JS
 * doubles, while each stored activation and partial context sum is float32. */
export function inspectRow(head: HeadTrace, at: number, source: number, column: number, delta = 0) {
  const query = head.q[at];
  if (
    !query ||
    !Number.isInteger(source) ||
    source < 0 ||
    source > at ||
    !Number.isInteger(column) ||
    column < 0 ||
    column >= query.length ||
    !Number.isFinite(delta) ||
    Math.abs(delta) > 4
  )
    throw RangeError('Invalid attention probe');
  const original = query[column]!;
  const edited = Math.fround(original + delta);
  const dots = head.k
    .slice(0, at + 1)
    .map((key) => query.reduce((sum, q, i) => sum + (i === column ? edited : q) * key[i]!, 0));
  const scaled = dots.map((v) => v / Math.sqrt(query.length));
  const max = Math.max(...scaled);
  const relative = scaled.map((v) => Math.exp(v - max));
  const partition = relative.reduce((s, v) => s + v, 0);
  const weights = relative.map((v) => v / partition);
  const result = weights.reduce((s, p, i) => Math.fround(s + p * head.v[i]![column]!), 0);
  return {
    original,
    edited,
    dots,
    scaled,
    max,
    relative,
    partition,
    weights,
    result,
    product: edited * head.k[source]![column]!,
    weight: weights[source]!,
    contribution: weights[source]! * head.v[source]![column]!,
  };
}
