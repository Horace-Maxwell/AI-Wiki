import { traceValue } from './paper-trace';
import type { Locale } from './types';

export type Ink = 'blue' | 'gold' | 'green' | 'muted' | 'ink' | 'edge';
export type Mark =
  | {
      kind: 'box';
      x: number;
      y: number;
      w: number;
      h: number;
      r: number;
      tone: Ink;
      solid: boolean;
      stroke: boolean;
    }
  | { kind: 'dot'; x: number; y: number; r: number; tone: Ink; ring: boolean }
  | {
      kind: 'line';
      x: number;
      y: number;
      u: number;
      v: number;
      tone: Ink;
      weight: number;
      dash: boolean;
    }
  | {
      kind: 'label';
      x: number;
      y: number;
      value: string;
      tone: Ink;
      align: 'start' | 'middle' | 'end';
      size: number;
    }
  | { kind: 'curve'; d: string; tone: Ink; weight: number; dash: boolean };
export type Explanations = [string, string, string];
export interface Lens {
  kind: string;
  notes: Explanations;
}
export type PaperLesson = { kind: string; en: Explanations; zh: Explanations };
export const lesson = (kind: string, en: Explanations, zh: Explanations): PaperLesson => ({
  kind,
  en,
  zh,
});
export const times = (n: number, fn: (j: number) => void) => {
  for (let i = 0; i < n; i++) fn(i);
};
export const clamp = (t: number) => Math.max(0, Math.min(1, t));
export const num = (v: number, precision = 4) => {
  if (v === 0) return '0';
  const s = String(Number(v.toPrecision(precision)));
  return (s.length > 9 ? v.toExponential(2).replace('e+', 'e') : s).replace('-', '−');
};
export function readNote(s: string, row: number[]) {
  return s.replace(/@([xabc])/g, (_, letter: string) =>
    traceValue(row['xabc'.indexOf(letter)]!).replace('-', '−'),
  );
}
/** Coordinates use a 320 by 160 drawing surface. Only authored labels are drawn.
 * The prose and working remain in HTML with accessible numbers and MathML. */
export function pen(locale: Locale, row: number[], step: number) {
  const marks: Mark[] = [];
  const [x, a, b, c] = row as [number, number, number, number];
  const zh = locale === 'zh';
  const t = (en: string, cn: string) => (zh ? cn : en);
  const focus = (k: number): Ink => (k === step ? 'blue' : 'muted');
  const box = (
    x: number,
    y: number,
    w: number,
    h: number,
    tone: Ink = 'blue',
    solid = false,
    r = 5,
    stroke = true,
  ) => {
    marks.push({ kind: 'box', x, y, w, h, tone, solid, r: Math.min(r, w / 2, h / 2), stroke });
  };
  const label = (
    x: number,
    y: number,
    value: string | number,
    tone: Ink = 'ink',
    size = 15,
    align: 'start' | 'end' | 'middle' = 'middle',
  ) => {
    marks.push({
      kind: 'label',
      x,
      y,
      value: typeof value === 'number' ? num(value) : value,
      tone,
      size,
      align,
    });
  };
  const dot = (x: number, y: number, tone: Ink = 'blue', r = 5, ring = false) => {
    marks.push({ kind: 'dot', x, y, tone, r, ring });
  };
  const line = (
    x: number,
    y: number,
    u: number,
    v: number,
    tone: Ink = 'muted',
    weight = 2,
    dash = false,
  ) => {
    marks.push({ kind: 'line', x, y, u, v, tone, weight, dash });
  };
  const arrow = (x: number, y: number, u: number, v: number, tone: Ink = 'blue', weight = 2.3) => {
    const angle = Math.atan2(v - y, u - x),
      length = Math.min(7, Math.hypot(u - x, v - y) * 0.42);
    line(x, y, u, v, tone, weight);
    for (const d of [-0.54, 0.54])
      line(u, v, u - length * Math.cos(angle + d), v - length * Math.sin(angle + d), tone, weight);
  };
  const curve = (d: string, tone: Ink = 'blue', weight = 2.2, dash = false) => {
    marks.push({ kind: 'curve', d, tone, weight, dash });
  };
  const path = (points: number[][], tone: Ink = 'blue', weight = 2.2, dash = false) =>
    curve(
      points.map(([i, j], k) => (k ? 'L' : 'M') + i!.toFixed(3) + ' ' + j!.toFixed(3)).join(''),
      tone,
      weight,
      dash,
    );
  const cell = (cx: number, cy: number, v: string | number, tone: Ink = 'blue', w = 40, h = 29) => {
    box(cx - w / 2, cy - h / 2, w, h, tone);
    label(cx, cy, v, tone);
  };
  const ruler = (lo: number, hi: number, y: number, min = 26, max = 294) => {
    line(min, y, max, y, 'muted', 1.5);
    for (const [p, k] of [
      [min, lo],
      [max, hi],
    ] as const) {
      line(p, y - 4, p, y + 4);
      label(p, y + 17, k, 'muted', 13);
    }
    return (v: number) => min + ((max - min) * (v - lo)) / (hi - lo);
  };
  const strip = (
    y: number,
    amounts: number[],
    inks: Ink[] = ['blue', 'gold', 'green', 'muted'],
    h = 20,
    start = 14,
    width = 292,
  ) => {
    const denom = amounts.reduce((s, n) => s + n, 0) || 1;
    let pos = start;
    for (const [i, n] of amounts.entries()) {
      const w = (width * n) / denom;
      box(pos, y, Math.max(0, w), h, inks[i % inks.length]!, true, 0, false);
      pos += w;
    }
    box(start, y, width, h, 'muted', false, 0, true);
  };
  const meter = (
    cy: number,
    name: string,
    v: number,
    full: number,
    tone: Ink = 'blue',
    display = num(v),
  ) => {
    label(14, cy - 11, name, 'ink', 14, 'start');
    label(306, cy - 11, display, tone, 15, 'end');
    box(14, cy + 3, 292, 11, 'edge', true, 4, false);
    box(14, cy + 3, 292 * clamp(v / full), 11, tone, true, 4, false);
  };
  const meters = (
    names: string[],
    values: number[],
    full = Math.max(...values, 1e-9),
    inks?: Ink[],
  ) => {
    values.forEach((v, j) =>
      meter(80 + (j - (values.length - 1) / 2) * 48, names[j]!, v, full, inks?.[j] ?? focus(j)),
    );
  };
  const share = (y: number, name: string, p: number, tone: Ink = 'blue') => {
    label(14, y - 16, name, 'ink', 14, 'start');
    label(306, y - 16, num(100 * p) + '%', tone, 15, 'end');
    strip(y, [clamp(p), 1 - clamp(p)], [tone, 'edge'], 18);
  };
  // A bounded, signed number line with a dashed zero or reference and a moving value.
  const gauge = (
    y: number,
    lo: number,
    hi: number,
    now: number,
    name: string,
    ref = 0,
    tone: Ink = 'blue',
  ) => {
    label(14, y - 24, name, 'ink', 14, 'start');
    label(306, y - 24, now, tone, 16, 'end');
    const at = ruler(lo, hi, y, 35, 285);
    line(at(ref), y - 9, at(ref), y + 9, 'gold', 2);
    line(at(ref), y, at(now), y, tone, 4);
    dot(at(now), y, tone, 5);
  };
  // Sample a continuous analytic function. Discrete settings use tiles or columns instead.
  const graph = (
    lo: number,
    hi: number,
    bottom: number,
    top: number,
    fn: (v: number) => number,
    p: number,
    desc: string,
    baseline?: number,
  ) => {
    const X = (v: number) => 36 + ((v - lo) * 252) / (hi - lo),
      Y = (v: number) => 124 - ((v - bottom) * 88) / (top - bottom);
    label(14, 14, desc, 'ink', 14, 'start');
    label(306, 14, num(fn(p)), 'blue', 15, 'end');
    for (const z of [bottom, (bottom + top) / 2, top]) line(36, Y(z), 288, Y(z), 'edge', 1);
    line(36, 36, 36, 124, 'muted', 1);
    line(36, 124, 288, 124, 'muted', 1);
    if (baseline !== undefined) line(36, Y(baseline), 288, Y(baseline), 'gold', 1.8, true);
    path(
      Array.from({ length: 101 }, (_, i) => {
        const v = lo + ((hi - lo) * i) / 100;
        return [X(v), Y(fn(v))];
      }),
    );
    line(X(p), Y(fn(p)), X(p), 124, 'muted', 1.5, true);
    dot(X(p), Y(fn(p)), 'blue', 5);
    label(36, 143, lo, 'muted', 13);
    label(288, 143, hi, 'muted', 13);
    if (X(p) > 81 && X(p) < 243) label(X(p), 143, num(p), 'blue', 14);
  };
  // Frame-specific guides outline the part used in this step. Keep the
  // original data marks, dimensions and scale when the reader moves on.
  const outline = (
    left: number,
    top: number,
    width: number,
    height: number,
    tone: Ink = 'blue',
  ) => {
    box(left, top, width, height, tone, false, 5);
  };
  const heading = (name: string, v: string | number, cy = 16, tone: Ink = 'blue') => {
    label(14, cy, name, 'ink', 14, 'start');
    label(306, cy, v, tone, 15, 'end');
  };
  return {
    outline,
    heading,
    marks,
    t,
    zh,
    x,
    a,
    b,
    c,
    step,
    focus,
    box,
    label,
    dot,
    line,
    arrow,
    curve,
    path,
    cell,
    ruler,
    strip,
    meter,
    meters,
    share,
    gauge,
    graph,
  };
}
export type Pen = ReturnType<typeof pen>;
