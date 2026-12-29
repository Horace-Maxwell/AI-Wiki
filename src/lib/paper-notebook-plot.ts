import { plotText } from './paper-notebook-drawing';
import sharp from 'sharp';
import type { Review } from '../data/research/review';
import type { PaperDemo } from '../data/paper-experiments';
import { makePlot } from './change-plot';
import { paperStart } from './paper-equations';
import { traceValue } from './paper-trace';
import type { PredictionPrompt } from './paper-prediction';

/** Local, self-contained figure. The notebook supplies the axis titles in
 * Markdown so rendering never depends on CJK fonts on a build machine. */
export function notebookSeries(r: Review, e: PaperDemo | undefined) {
  if (r.model) return r.model.rows.map(([x, , , y]) => ({ x: x!, y: y! }));
  if (!e) throw Error('Notebook requires one calculation');
  const { mode, focus } = paperStart(e);
  const { metric, points } = makePlot(e, mode, focus);
  return points.map(({ x, y }) => ({ x, y: y * (metric.unit === 'probability' ? 100 : 1) }));
}

export async function notebookPlot(points: { x: number; y: number }[], task: PredictionPrompt) {
  // Label small numbers without discarding their leading significant digits.
  const number = (v: number) =>
    Math.abs(v) > 0 && (Math.abs(v) < 0.001 || Math.abs(v) >= 1e5)
      ? v.toExponential(3).replace(/\.?0+e/, 'e')
      : traceValue(Number(v.toPrecision(5)));
  const xs = points.map((p) => p.x),
    ys = points.map((p) => Number(traceValue(p.y)));
  const low = Math.min(0, ...ys),
    hi = Math.max(0, ...ys);
  const min = xs[0]!,
    max = xs.at(-1)!;
  const left = 151,
    right = 782,
    top = 33,
    bottom = 257;
  const X = (x: number) => left + ((x - min) / (max - min)) * (right - left);
  const Y = (v: number) =>
    hi === low ? (top + bottom) / 2 : top + ((hi - v) / (hi - low)) * (bottom - top);
  const chars = (x: number, y: number, txt: string, color = '#43516c', anchor = 'end') =>
    plotText(x, y - 5, txt, color, anchor);
  const start = xs.indexOf(task.a),
    end = xs.indexOf(task.b);
  if (start < 0 || end < 0 || max <= min || [...xs, ...ys].some((v) => !Number.isFinite(v)))
    throw Error('Invalid plot values');
  const grid = hi === low ? [low] : [hi, low + (hi - low) / 2, low];
  // Place only dots for discrete inputs. Adjacent values have no implied interpolation.
  const dots = xs.map(
    (x, i) =>
      `<circle cx="${X(x)}" cy="${Y(ys[i]!)}" r="${xs.length > 100 ? 2.25 : 4.3}" fill="#526a9f"/>`,
  );
  const x1 = X(task.a),
    y1 = Y(ys[start]!),
    x2 = X(task.b),
    y2 = Y(ys[end]!);
  const adjacent = Math.hypot(x1 - x2, y1 - y2) < 32;
  const height = adjacent ? 468 : 316;
  const shapes = [
    `<rect width="820" height="${height}" fill="#f7f9ff" rx="16"/>`,
    ...grid.flatMap((v) => [
      `<path d="M${left} ${Y(v)}H${right}" stroke="#d6def3" stroke-width="1.5"/>`,
      chars(left - 14, Y(v) + 5, number(v)),
    ]),
    `<path d="M${left} ${top}V${bottom} M${left} ${Y(0)}H${right}" stroke="#697c9d" stroke-width="1.5"/>`,
    ...[x1, x2].map(
      (x, i) =>
        `<path d="M${x} ${top}V${bottom}" stroke="${i ? '#b34806' : '#1948dc'}" stroke-dasharray="${i ? '3 5' : '6 4'}" stroke-width="1.5"/>`,
    ),
    chars(left, bottom + 32, number(min), '#334567', 'start'),
    chars(right, bottom + 32, number(max)),
    chars((left + right) / 2, bottom + 32, 'x →', '#334567', 'middle'),
    chars(25, top + 5, 'y', '#334567'),
    ...dots,
    `<circle cx="${x1}" cy="${y1}" r="${adjacent ? 14 : 9}" stroke="#193fce" stroke-width="4" fill="${adjacent ? 'none' : 'white'}"/>`,
    `<rect x="${x2 - 7}" y="${y2 - 7}" width="14" height="14" rx="1.5" stroke="#8d3902" stroke-width="2.5" fill="#ee8630"/>`,
  ];
  if (adjacent) {
    // The bottom panel is an explicitly labelled detail view with independent
    // axes and exact coordinates. A dot plot avoids a misleading cropped bar.
    const delta = ys[end]! - ys[start]!;
    const yA = 375 + Math.sign(delta) * 30,
      yB = 375 - Math.sign(delta) * 30;
    const xA = task.a < task.b ? 278 : 616,
      xB = 894 - xA;
    const label = (i: number) => '(' + traceValue(xs[i]!) + ', ' + traceValue(ys[i]!) + ')';
    shapes.push(
      '<path d="M22 311H798" stroke="#c2cee6" stroke-width="1.5"/>',
      '<g transform="translate(72 361)" stroke="#3153b8" stroke-width="3" fill="none"><circle r="17"/><path d="M12 12L26 26M-8 0H8M0 -8V8"/></g>',
      chars(72, 414, 'x, y', '#334567', 'middle'),
      '<path d="M151 335V426H782" stroke="#697c9d" fill="none" stroke-width="1.5"/>',
      `<path d="M${xA} ${yA}V426 M${xB} ${yB}V426" stroke="#96a7c5" stroke-width="1.5" stroke-dasharray="4 4"/>`,
      `<circle cx="${xA}" cy="${yA}" r="9" stroke="#193fce" stroke-width="4" fill="white"/>`,
      `<rect x="${xB - 7}" y="${yB - 7}" width="14" height="14" rx="1.5" stroke="#8d3902" stroke-width="2.5" fill="#ee8630"/>`,
      chars(xA, 451, label(start), '#193fce', 'middle'),
      chars(xB, 451, label(end), '#8d3902', 'middle'),
    );
  }
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="820" height="${height}" viewBox="0 0 820 ${height}">${shapes.join('')}</svg>`;
  const png = await sharp(Buffer.from(svg), { density: 144 })
    .flatten({ background: '#f7f9ff' })
    .png({ palette: true, colours: 16, dither: 0, effort: 5, compressionLevel: 9 })
    .toBuffer();
  return { image: png.toString('base64'), adjacent };
}
