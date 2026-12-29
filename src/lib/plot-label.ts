/** Keep the chart, accessible value and two-case comparison at the same precision. */
export const pct = (p: number) =>
  p > 0 && p < 0.001 ? '<0.1%' : p < 1 && p > 0.999 ? '>99.9%' : (100 * p).toFixed(1) + '%';
export function plotLabel(n: number) {
  if (Math.abs(n) < 1e-13) return '0';
  if (Number.isInteger(n)) return n.toLocaleString('en-US');
  if (Math.abs(n) < 0.001) return n.toExponential(1);
  return String(Number(n.toFixed(4)));
}
