/** Inputs are non-negative weights, in the displayed order. At a boundary
 * the next nonzero interval owns the point. */
export function intervals(weights: readonly number[]) {
  const total = weights.reduce((a, b) => a + b, 0);
  if (!Number.isFinite(total) || total <= 0 || weights.some((w) => w < 0))
    throw RangeError('Invalid categorical weights');
  let sum = 0;
  return weights.map((w, i) => {
    const lo = sum / total;
    sum += w;
    return { lo, hi: sum / total, probability: w / total, i };
  });
}
export function selectInterval(row: ReturnType<typeof intervals>, u: number) {
  if (!Number.isFinite(u) || u < 0 || u >= 1) throw RangeError('A draw belongs to [0,1)');
  return row.find((s) => s.hi > u)!.i;
}
export function topShares(probabilities: readonly number[], k: number) {
  const order = probabilities.map((p, i) => ({ p, i })).sort((a, b) => b.p - a.p || a.i - b.i);
  const keep = new Set(order.slice(0, k).map((x) => x.i));
  return intervals(probabilities.map((p, i) => (keep.has(i) ? p : 0))).map(
    (item) => item.probability,
  );
}
export const bag = [5, 3, 2];
export type Draw = { color: number; slot: number; u: number };
export function drawMarbles(n: number, random: () => number = Math.random) {
  const track = intervals(bag),
    counts = [0, 0, 0],
    recent: Draw[] = [];
  for (let i = 0; i < n; i++) {
    const u = random();
    const color = selectInterval(track, u);
    counts[color]!++;
    if (n - i <= 10) recent.push({ color, slot: Math.floor(u * 10), u });
  }
  return { counts, recent };
}
export const probabilityLabel = (p: number) => {
  if (p > 0 && (p < 0.001 || p >= 100000)) return p.toExponential(2).replace('-', '−');
  if (p < 1 && p > 0.999) return '>0.999';
  return String(Number(p.toFixed(3)));
};
