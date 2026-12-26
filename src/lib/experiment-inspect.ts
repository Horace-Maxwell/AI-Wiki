import type { LabDefinition } from '../data/labs';
import type { LabResult, Point } from './lab-engine';
import type { Locale } from './types';
export type Frame = { a: number; b: number; stage: number; pick: number };
export type Display = Frame & {
  id: string;
  r: LabResult;
  zh: boolean;
  t: (en: string, zh: string) => string;
  set: (a: number, b: number, stage?: number) => void;
  inspect: (n: number) => void;
};
export const metric = (v: number | string, digits = 4) => {
  if (typeof v === 'string') return v;
  const n = Math.abs(v);
  if (n > 0 && (n < 0.5 * 10 ** -digits || n >= 1e5)) return v.toExponential(2).replace('-', '−');
  return Number(v.toFixed(digits)).toString().replace('-', '−');
};
export const term = (s: string, zh: boolean) =>
  !zh
    ? s
    : ((
        {
          yes: '是',
          no: '否',
          unreachable: '无法到达',
          Alarm: '报警',
          'No alarm': '未报警',
          Pulls: '次数',
          'Mean reward': '平均奖励',
          Relevant: '相关',
          Score: '得分',
          Returned: '返回',
          Input: '输入',
          Kernel: '卷积核',
          query: '查询',
          projection: '投影',
        } as Record<string, string>
      )[s] ?? s);
export const fmt = (n: number | string, zh: boolean, digits = 4) => term(metric(n, digits), zh);
export const sum = (v: number[]) => v.reduce((s, x) => s + x, 0);
export const text = (v: readonly number[], d = 3) =>
  '[' + v.map((x) => metric(x, d)).join(', ') + ']';
export const pt = (p: Point, d = 2) => text([p.x, p.y], d);
export const atStart = (lab: LabDefinition): Frame => ({
  a: lab.a.value,
  b: lab.b.value,
  stage: 3,
  pick: defaultInspect(lab.id),
});
export function defaultInspect(id: string) {
  return (
    (
      {
        search: 2,
        resolution: 8,
        projection: 0,
        convolution: 4,
        backprop: 0,
        attention: 2,
        'gradient-descent': 1,
        overfitting: 7,
        svm: 0,
        rnn: 3,
        sampling: 0,
        bandits: 19,
      } as Record<string, number>
    )[id] ?? 0
  );
}
export function readFrame(lab: LabDefinition, value: unknown) {
  const v = value as Frame;
  const ok = (c: LabDefinition['a'], n: number) =>
    Number.isFinite(n) &&
    n >= c.min &&
    n <= c.max &&
    Math.abs((n - c.min) / c.step - Math.round((n - c.min) / c.step)) < 1e-6;
  if (
    !v ||
    !ok(lab.a, v.a) ||
    !ok(lab.b, v.b) ||
    !Number.isInteger(v.stage) ||
    v.stage < 0 ||
    v.stage > 3 ||
    !Number.isInteger(v.pick) ||
    v.pick < 0 ||
    v.pick > 500
  )
    return;
  // A shared value very close to a valid tick can still be a fractional index.
  // Restore exactly the point representable by the corresponding range input.
  const tick = (c: LabDefinition['a'], x: number) =>
    Number((c.min + Math.round((x - c.min) / c.step) * c.step).toFixed(8));
  return { a: tick(lab.a, v.a), b: tick(lab.b, v.b), stage: v.stage, pick: v.pick };
}
export function readUrl(lab: LabDefinition, query: string) {
  const p = new URLSearchParams(query);
  const v = atStart(lab);
  for (const k of ['a', 'b', 'stage', 'pick'] as const)
    if (p.has(k)) {
      const raw = p.get(k)?.trim();
      if (!raw || !/^[-+]?(?:\d+\.?\d*|\.\d+)$/.test(raw)) return;
      v[k] = Number(raw);
    }
  return readFrame(lab, v);
}
export function labUrl(locale: Locale, id: string, frame: Frame) {
  const params = new URLSearchParams();
  for (const k of ['a', 'b', 'stage', 'pick'] as const) params.set(k, String(frame[k]));
  return `/${locale}/labs/${id}/?${params.toString()}`;
}
export const nearest = (points: Point[], a: number) =>
  points
    .slice(0, -1)
    .map((p, i) => ({ p, i, d: Math.hypot(p.x - a, p.y - 0.7) }))
    .sort((x, y) => x.d - y.d);
export function splitScore(ys: Point[], a: number) {
  const side = (points: Point[]) => {
    const n = points.length,
      n1 = points.filter((p) => p.y === 1).length;
    return { n, n1, g: n ? (2 * n1 * (n - n1)) / (n * n) : 0 };
  };
  return [side(ys.filter((p) => p.x <= a)), side(ys.filter((p) => p.x > a))];
}
export const signals = ['The', 'cat', 'sat'];
export const vectors = [
  [1, 0],
  [0, 1],
  [1, 1],
];
export const kernel = (result: LabResult, selected: number) => {
  const i = Math.floor(selected / 3),
    j = selected % 3;
  const t = result.trace!,
    w = t.kernel!,
    input = t.input!;
  const patch = w.map((row, k) => row.map((_, l) => input[i + k]![j + l]!));
  const work = w.map((row, k) => row.map((v, l) => v * patch[k]![l]!));
  return { i, j, w, input, patch, work, answer: sum(work.flat()) };
};

/** A second timeline sweeps one quantity in native slider increments.
 * The walk through the explanation stays separate from the simulation. */
export function sweep(lab: LabDefinition, f: Frame, r: LabResult) {
  const { id } = lab;
  type Row = [number, string, string, number?];
  const trace: Record<string, Row> = {
    'gradient-descent': [20, 'Update', '更新', 0],
    search: [(r.trace?.visits?.length ?? 1) - 1, 'Queue', '队列'],
    resolution: [(r.trace?.links?.length ?? 1) - 1, 'Inference', '推导'],
    convolution: [8, 'Window', '窗口'],
    rnn: [7, 'Time', '时间步'],
    attention: [2, 'Key', '键'],
    bandits: [f.b - 1, 'Pull', '拉杆次数'],
  };
  const row = trace[id];
  const chooseB = ['minimax', 'constraints', 'knn', 'kmeans', 'retrieval'].includes(id);
  const key = row ? 'pick' : chooseB ? 'b' : 'a';
  const control = chooseB ? lab.b : lab.a;
  const min = row ? 0 : control.min,
    unit = row ? 1 : control.step;
  const n = row ? row[0] : Math.round((control.max - control.min) / control.step);
  const offset = row ? (row[3] ?? 1) : 0;
  const name = row ? { en: row[1], zh: row[2] } : control.label;
  const at = Math.max(0, Math.min(n, Math.round((f[key] - min) / unit)));
  const label = (i: number) =>
    key === 'pick' && id === 'attention' ? signals[i]! : metric(min + unit * i + offset);
  const next = (i: number): Frame => ({
    ...f,
    [key]: Number((min + unit * Math.max(0, Math.min(i, n))).toFixed(6)),
    stage: id === 'search' ? 2 : id === 'resolution' ? 2 : id === 'kmeans' ? 3 : f.stage,
  });
  return {
    name,
    key,
    at,
    n,
    label,
    next,
    stride: Math.max(1, Math.ceil(n / 55)),
    delay: Math.min(1850, Math.max(280, Math.round(10000 / Math.max(1, n)))),
  };
}
