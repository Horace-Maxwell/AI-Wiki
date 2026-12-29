import type { Bilingual, Locale } from './types';
import type { Review } from '../data/research/review';
import type { PaperDemo } from '../data/paper-experiments';
import { paperStart } from './paper-equations';
import { makePlot } from './change-plot';
import { traceValue } from './paper-trace';
import { studioSteps } from './paper-comparison';
import { pct, plotLabel } from './plot-label';

export type PredictionPrompt = {
  a: number;
  b: number;
  prompt: Bilingual;
  why: Bilingual;
};
export type Prediction = 'up' | 'down' | 'same';

type Reading = { index: number; input: number; output: number };
const print = (x: number) => traceValue(x).replace(/^-/, '−');

/** Run during the static build. Use the very same rows as the interactive
 * walkthrough, including the default mask, pixel or tile of a Studio lab.
 * The browser only receives two settings and the explanation for one locale. */
export function preparePrediction(
  r: Review,
  demo: PaperDemo | undefined,
  task: PredictionPrompt,
  locale: Locale,
) {
  const t = r.model;
  if (
    !task ||
    ![task.a, task.b].every(Number.isFinite) ||
    task.a === task.b ||
    Boolean(t) === Boolean(demo)
  )
    throw Error('Invalid prediction inputs for ' + r.id);
  const zh = locale === 'zh';
  let input: string,
    output: string,
    series: Reading[],
    relative = false;
  if (t) {
    input = t.input[locale];
    output = t.steps[2]!.label[locale];
    series = t.rows.map((row, index) => ({ index, input: row[0]!, output: row[3]! }));
  } else {
    if (!demo || demo.paper !== r.id) throw Error('No lab for ' + r.id);
    const { mode, focus } = paperStart(demo);
    const { metric, points } = makePlot(demo, mode, focus);
    input = demo.knob[locale];
    output = metric.axis[Number(zh)]!;
    relative = metric.unit === 'probability';
    series = points.map(({ x, y }, index) => ({ index, input: x, output: y }));
  }
  const [a, b] = [task.a, task.b].map((x) => {
    const item = series.find((row) => row.input === x);
    if (!item || !Number.isFinite(item.output))
      throw Error('No exact setting for ' + r.id + ' ' + x);
    return item;
  }) as [Reading, Reading];
  const displayed = (x: number) => Number(traceValue(x));
  const result = (v: number) => (relative ? displayed(100 * v) : displayed(v));
  const from = result(a.output),
    to = result(b.output);
  // A paper comparison is about the printed precision. Do not infer equality
  // from the sign of a last-bit difference between two equivalent algorithms.
  const direction: Prediction = from < to ? 'up' : from > to ? 'down' : 'same';
  const hi = Math.max(0, from, to),
    lo = Math.min(0, from, to);
  const place = (x: number) => (hi === lo ? 50 : 100 * ((x - lo) / (hi - lo)));
  const values = [a, b].map((row, i) => {
    const value = result(row.output);
    const text = t
      ? print(value)
      : relative
        ? pct(row.output)
        : plotLabel(row.output).replace(/^-/, '−');
    const url = t
      ? '?case=' + (row.index + 1) + '&part=3#model'
      : '?sample=' + (row.index + 1) + (demo!.kind === 'flash' ? '&focus=1' : '') + '#try';
    return {
      name: i ? 'B' : 'A',
      x: print(row.input),
      y: text,
      value,
      url,
      marker: place(value),
      left: Math.min(place(value), place(0)),
      width: Math.abs(place(value) - place(0)),
    };
  });
  // Use the model's labels so the reader can follow a row into the lab.
  const steps = (row: Reading) => {
    if (t)
      return t.steps.slice(0, 2).map(({ label }, i) => ({
        label: label[locale],
        text: print(t.rows[row.index]![i + 1]!),
      }));
    const focus = demo!.kind === 'flash' ? 0 : paperStart(demo!).focus;
    return studioSteps(demo!.kind, row.input, focus).map(([en, cn, v]) => ({
      label: zh ? cn : en,
      text: plotLabel(v).replace(/^-/, '−'),
    }));
  };
  const first = steps(a),
    second = steps(b);
  const comparison = [
    ...first.map(({ label, text }, i) => ({ label, pair: [text, second[i]!.text] })),
    { label: output, pair: values.map(({ y }) => y) },
  ].map(({ label, pair }, i) => ({
    label,
    stable: pair[0] === pair[1],
    cells: pair.map((text, j) => ({
      text,
      href: t
        ? values[j]!.url.replace('part=3', 'part=' + (i + 1))
        : values[j]!.url.replace('#try', '&part=' + (i + 1) + '#studio-steps'),
    })),
  }));
  if ((values[0]!.y === values[1]!.y) !== (direction === 'same'))
    throw Error('Ambiguous display precision for ' + r.id);
  return {
    input,
    output,
    comparison,
    trace: Boolean(t),
    values,
    direction,
    origin: place(0),
    prompt: task.prompt[locale],
    why: task.why[locale],
  };
}
