/** Pure calculations behind the lesson widgets, kept apart so tests can check the taught numbers. */
export const curves = {
  triple: { f: (x: number) => 3 * x, text: '3x', x: [0, 5], y: [0, 15] },
  line: { f: (x: number) => 2 * x + 1, text: '2x + 1', x: [0, 5], y: [0, 15] },
  square: { f: (x: number) => x * x, text: 'x²', x: [0, 4], y: [0, 16] },
  exp: { f: Math.exp, text: 'exp(x)', x: [-2, 3], y: [0, 20] },
  log: { f: Math.log, text: 'log(x)', x: [0.05, 10], y: [-3, 3] },
} as const;
export type CurveId = keyof typeof curves;

/** Slope between x and x + step. */
export const stepSlope = (f: (x: number) => number, x: number, step: number) =>
  (f(x + step) - f(x)) / step;

export type Pair = readonly [number, number];
export const dot = (a: Pair, b: Pair) => a[0] * b[0] + a[1] * b[1];
export const add = (a: Pair, b: Pair): Pair => [a[0] + b[0], a[1] + b[1]];
export const length = (a: Pair) => Math.hypot(a[0], a[1]);

/** The bowl used for "many knobs": height = a² + b². */
export const bowl = {
  height: (a: number, b: number) => a * a + b * b,
  gradient: (a: number, b: number): Pair => [2 * a, 2 * b],
  down: (a: number, b: number, size = 0.1): Pair => [a - size * 2 * a, b - size * 2 * b],
};

export function matmul(a: readonly (readonly number[])[], b: readonly (readonly number[])[]) {
  return a.map((row) =>
    b[0]!.map((_, c) => row.reduce((sum, value, i) => sum + value * b[i]![c]!, 0)),
  );
}

/** Draw balls with replacement and return how many of each colour came up. */
export function drawBag(chances: readonly number[], times: number, random = Math.random) {
  const counts = chances.map(() => 0);
  for (let i = 0; i < times; i++) {
    let left = random();
    const pick = chances.findIndex((chance) => (left -= chance) < 0);
    counts[pick < 0 ? chances.length - 1 : pick]!++;
  }
  return counts;
}

/** Short numbers for the page: no "-0", at most `digits` decimals, no trailing zeros. */
export const show = (value: number, digits = 2) =>
  String(Number(value.toFixed(digits)) || 0).replace('-', '−');
/** Like `show`, but a small number keeps enough decimals for two digits instead of becoming 0. */
export const showFine = (value: number, digits = 2) => {
  const size = Math.abs(value);
  if (size >= 0.1 || size < 1e-9) return show(value, digits);
  return value
    .toFixed(Math.max(digits, 1 - Math.floor(Math.log10(size))))
    .replace(/0+$/, '')
    .replace('-', '−');
};
