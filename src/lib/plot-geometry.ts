import { curves, stepSlope, type CurveId, type Pair } from './lesson-math';
export type Bounds = { x: Pair; y: Pair };
export const curveSteps = [1, 0.5, 0.1, 0.01] as const;
export const px = (n: number) => Number(n.toFixed(3));

export function scales({ x, y }: Bounds, left: number, top: number, width: number, height: number) {
  return {
    X: (v: number) => px(left + ((v - x[0]) / (x[1] - x[0])) * width),
    Y: (v: number) => px(top + ((y[1] - v) / (y[1] - y[0])) * height),
    xValue: (v: number, increment: number) =>
      px(
        Math.max(
          x[0],
          Math.min(
            x[1],
            Math.round((x[0] + ((v - left) / width) * (x[1] - x[0])) / increment) * increment,
          ),
        ),
      ),
  };
}

export function chord(x: number, step: number, bend: boolean, slope: number) {
  const f = bend ? curves.square.f : (v: number) => slope * v;
  const next = x + step,
    first = f(x),
    last = f(next);
  const estimate = stepSlope(f, x, step),
    exact = bend ? 2 * x : slope;
  return {
    x,
    step,
    next,
    f,
    first,
    last,
    slope: estimate,
    rise: last - first,
    exact,
    error: Math.abs(estimate - exact),
  };
}

/** Uniformly magnify the same screen coordinates as the main plot.
 * The lens keeps the chord endpoints the same distance apart. */
export function microscope(dx: number, dy: number, length = 144) {
  const zoom = length / Math.hypot(dx, dy),
    mx = (dx * zoom) / 2,
    my = (dy * zoom) / 2;
  return { zoom, ax: px(-mx), ay: px(-my), bx: px(mx), by: px(my) };
}
export function snapToCurve(id: CurveId, value: number) {
  const [low, high] = curves[id].x;
  const resolution = id === 'exp' || id === 'log' ? 10 : 2;
  return Math.max(
    id === 'log' ? 0.1 : low,
    Math.min(high, Math.round(value * resolution) / resolution),
  );
}
/** The square frame must include all four corners of either vector
 * parallelogram. Both input arrows continue to use the same ±5 limits. */
export function vectorExtent(a: Pair, b: Pair, add: boolean) {
  const needed = add ? Math.max(5, Math.abs(a[0] + b[0]), Math.abs(a[1] + b[1])) : 5;
  return needed <= 6 ? 6 : needed <= 8 ? 8 : 10;
}

/** Round only the SVG coordinates. Avoid joining disjoint pieces when a
 * sampled function leaves and later re-enters the chart. */
export function sampleLine(
  from: number,
  to: number,
  f: (x: number) => number,
  X: (x: number) => number,
  Y: (y: number) => number,
  count = 160,
) {
  const points = [];
  let active = false;
  for (let i = 0; i <= count; i++) {
    const v = from + ((to - from) * i) / count,
      height = f(v);
    if (!Number.isFinite(height)) {
      active = false;
      continue;
    }
    points.push((active ? 'L' : 'M') + X(v) + ' ' + Y(height));
    active = true;
  }
  return points.join('');
}

/** Orthographic projection of a circular portion of z = a² + b².
 * v increases away from the viewer. Angles are in degrees. */
export function projectBowl(a: number, b: number, yaw: number, z = a * a + b * b): Pair {
  const t = (yaw * Math.PI) / 180;
  const u = Math.cos(t) * a - Math.sin(t) * b;
  const v = Math.sin(t) * a + Math.cos(t) * b;
  return [px(242 + 56 * u), px(304 - 17 * v - 14.05 * z)];
}
export function floorGrid(yaw: number) {
  return Array.from({ length: 7 }, (_, i) => {
    const t = i - 3,
      end = Math.sqrt(16 - t * t);
    return `M${projectBowl(t, -end, yaw, 0)}L${projectBowl(t, end, yaw, 0)}M${projectBowl(-end, t, yaw, 0)}L${projectBowl(end, t, yaw, 0)}`;
  });
}
export function bowlSection(away: number, yaw: number) {
  const end = Math.sqrt(Math.max(0, 3.85 ** 2 - away ** 2));
  return Array.from({ length: 41 }, (_, i) =>
    projectBowl(-end + (2 * end * i) / 40, away, yaw).join(','),
  ).join(' ');
}
