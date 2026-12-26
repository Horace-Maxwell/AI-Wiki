import { type Scene, states, type Attrs } from './diagram-frame';
/** Miniature only. Keep actual plotted positions in one uniformly scaled camera.
 * Decoration and long labels stay in the large figure. Label-heavy tables instead
 * get short lines corresponding to the actual occupied cells, never invented data. */
type Mark = { tag: string; attrs: Attrs; id: string };
const inks: Record<string, string> = {
  '#172136': '#132d56',
  '#8b97ad': '#8facdc',
  '#3a4866': '#5278af',
  '#6cb6ff': '#61ddff',
  '#c39bff': '#c49cff',
  '#ff7a70': '#ff8077',
  '#5ad1b3': '#4ef7d5',
  '#ffd866': '#ffdd69',
};
const safeTag = new Set(['line', 'rect', 'polyline', 'circle', 'path']);
const allowed = new Set([
  'stroke',
  'fill',
  'stroke-width',
  'stroke-dasharray',
  'stroke-linecap',
  'stroke-linejoin',
  'fill-opacity',
  'x',
  'y',
  'x1',
  'y1',
  'x2',
  'y2',
  'cx',
  'cy',
  'rx',
  'width',
  'height',
  'r',
  'd',
  'points',
]);
function serialize(m: Mark) {
  if (!safeTag.has(m.tag)) throw Error('Unsupported thumbnail geometry');
  const pairs: string[] = [];
  for (const [key, value] of Object.entries(m.attrs)) {
    if (!allowed.has(key) || value == null || value === '') continue;
    const v = String(value);
    if (!/^[ #0-9a-z.,-]+$/i.test(v)) throw Error('Unexpected value in ' + key);
    if ((key === 'stroke' || key === 'fill') && !/^(#[a-f0-9]{6}|none)$/i.test(v))
      throw Error('Unexpected pigment');
    pairs.push(`${key}="${inks[v] ?? v}"`);
  }
  if (Number(m.attrs.o) < 1) pairs.push(`opacity="${Number(m.attrs.o)}"`);
  return `<${m.tag} ${pairs.join(' ')}/>`;
}
function bounds(marks: Mark[]) {
  let x0 = Infinity,
    x1 = -Infinity,
    y0 = Infinity,
    y1 = -Infinity;
  function add(x: number, y: number) {
    x0 = Math.min(x0, x);
    x1 = Math.max(x1, x);
    y0 = Math.min(y0, y);
    y1 = Math.max(y1, y);
  }
  for (const { tag, attrs: a } of marks) {
    if (tag === 'rect') {
      add(+a.x, +a.y);
      add(+a.x + +a.width, +a.y + +a.height);
    }
    if (tag === 'circle') {
      add(+a.cx - +a.r, +a.cy - +a.r);
      add(+a.cx + +a.r, +a.cy + +a.r);
    }
    if (tag === 'line') {
      add(+a.x1, +a.y1);
      add(+a.x2, +a.y2);
    }
    if (tag === 'polyline' || tag === 'path') {
      const d = String(a.d ?? a.points);
      if (/[a-z]/.test(d)) return null;
      const coords = d.match(/-?\d*\.?\d+/g)!.map(Number);
      for (let i = 0; i < coords.length - 1; i += 2) add(coords[i], coords[i + 1]);
    }
  }
  if (!Number.isFinite(x0) || x1 - x0 < 12 || y1 - y0 < 12) return null;
  return [x0 - 8, y0 - 8, x1 - x0 + 16, y1 - y0 + 16].map((n) => +n.toFixed(2)).join(' ');
}
export function thumbnail(s: Scene, path: string) {
  const last = states(s, path).at(-1)!;
  let marks: Mark[] = [];
  const snippets: Mark[] = [];
  for (const { id, t } of s.els) {
    const a = { ...last[id] };
    if (Number(a.o) < 0.15) continue;
    if (t === 'text') {
      const v = typeof a.text === 'object' ? a.text.en : String(a.text);
      if (!v || Number(a.y) > s.h * 0.83) continue;
      const w = Math.min(v.length * 5, 56);
      const x = Math.max(
        2,
        Math.min(
          399 - w,
          Number(a.x) -
            (a['text-anchor'] === 'middle' ? w / 2 : a['text-anchor'] === 'end' ? w : 0),
        ),
      );
      snippets.push({
        tag: 'rect',
        attrs: { x, y: Number(a.y) - 6, width: w, height: 4.8, rx: 2, fill: a.fill ?? '#8b97ad' },
        id,
      });
      continue;
    }
    if (
      t === 'rect' &&
      (id === 'bar' || id === 'card' || (Number(a.width) > 310 && Number(a.y) > s.h * 0.59))
    )
      continue;
    if (t === 'line' || t === 'path' || t === 'polyline') {
      a['stroke-width'] = Math.max(+a['stroke-width'] || 1, id.includes('ax-') ? 2.5 : 3.5);
      a['stroke-linecap'] = 'round';
      a['stroke-linejoin'] = 'round';
    } else if (t === 'circle' && Number(a.r) < 3.6) a.r = 3.6;
    else if (a.stroke && a.stroke !== 'none')
      a['stroke-width'] = Math.max(Number(a['stroke-width']) || 1, 2);
    marks.push({ tag: t, attrs: a, id });
  }
  if (
    marks.length < 4 ||
    !marks.some(
      ({ tag, attrs }) =>
        tag === 'circle' ||
        tag === 'polyline' ||
        tag === 'path' ||
        (tag === 'rect' &&
          attrs.fill &&
          !['none', '#172136', '#0f1626'].includes(String(attrs.fill))),
    )
  ) {
    marks = marks.concat(snippets);
  }
  if (!marks.length) throw Error('Missing thumbnail geometry for ' + path);
  const view = bounds(marks) ?? `-9 -9 ${s.w + 18} ${s.h + 18}`;
  return { view, body: marks.map(serialize).join('') };
}
/** Five columns. Browsers share one renderable sheet between all thumbnails in a
 * volume. Each mini SVG has its own viewport, so no mark spills into another tile. */
import { coverColumns } from './cover-grid';
export function coverSheet(pics: { scene: Scene; path: string }[]) {
  const cols = coverColumns,
    rows = Math.ceil(pics.length / cols);
  const cells = pics.map(({ scene, path }, i) => {
    const { view, body } = thumbnail(scene, path);
    return `<svg x="${(i % cols) * 300 + 15}" y="${Math.floor(i / cols) * 170 + 12}" width="270" height="146" viewBox="${view}">${body}</svg>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${cols * 300} ${rows * 170}" width="${cols * 300}" height="${rows * 170}">${cells.join('')}</svg>`;
}
