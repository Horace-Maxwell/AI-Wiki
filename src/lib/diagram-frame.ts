/** Immutable scene data and SVG paint rules shared by the player and the geometry audit. */
export type Bi = { en: string; zh: string };
export type Val = number | string | Bi;
export type Attrs = Record<string, Val>;
interface El {
  id: string;
  t: string;
  a: Attrs;
}
interface Step {
  cap: Bi;
  set?: Record<string, Attrs>;
}
export interface Scene {
  v: number;
  w: number;
  h: number;
  bg: string;
  title: Bi;
  els: El[];
  steps: Step[];
}

export const NS = 'http://www.w3.org/2000/svg';
export const isBi = (v: unknown): v is Bi => typeof v === 'object' && v !== null && 'en' in v;
export function states(scene: Scene, path = ''): Record<string, Attrs>[] {
  const base: Record<string, Attrs> = {};
  for (const e of scene.els) {
    base[e.id] = { ...e.a };
    // This zero-cost reference was saved with a parent count in its color field.
    // Never coerce an arbitrary number to an SVG pigment.
    if (
      path === '/anim/evolutionary-computation/population-vs-single-climber.json' &&
      e.id === 'goal-ln' &&
      base[e.id].stroke === 10
    )
      base[e.id].stroke = '#8b97ad';
  }
  const out: Record<string, Attrs>[] = [];
  let cur = base;
  for (const s of scene.steps) {
    cur = Object.fromEntries(
      Object.entries(cur).map(([k, v]) => [k, { ...v, ...(s.set?.[k] || {}) }]),
    );
    // Two pairs genuinely quantize to identical levels. Stack the dots vertically
    // without changing their x-coordinate or the measured rounding distances.
    // Merging labels in a render copy leaves the next (four-bit) split intact.
    if (path === '/anim/quantization/round-to-grid.json') {
      const display = { ...cur };
      for (const i of [0, 2]) {
        const a = 'w' + i,
          b = 'w' + (i + 1),
          qa = 'ql' + i,
          qb = 'ql' + (i + 1);
        if (cur[a].cx === cur[b].cx && cur[qa].o === 1 && cur[qa].text === cur[qb].text) {
          display[a] = { ...cur[a], cy: Number(cur[a].cy) - 6.5 };
          display[b] = { ...cur[b], cy: Number(cur[b].cy) + 6.5 };
          display[qb] = { ...cur[qb], o: 0 };
        }
      }
      out.push(display);
    } else out.push(cur);
  }
  return out;
}

// Subscripts Unicode cannot spell (J_f, vec_F, S_{tλ}): one-letter or Greek base (or "vec"), then _x or _{...}.
// Keep in step with _SUBPAT in scripts/animkit.py, which writes the same markup into the static SVGs.
const SUB = /(?<![A-Za-z_])(vec|[A-Za-zα-ωΑ-Ω])_(\{([^{}]+)\}|([A-Za-z0-9]+)(?![A-Za-z0-9_]))/g;
export function runs(s: string): [string, boolean][] {
  const out: [string, boolean][] = [];
  let i = 0;
  for (const m of s.matchAll(SUB)) {
    out.push([s.slice(i, m.index) + m[1], false], [m[3] ?? m[4], true]);
    i = m.index! + m[0].length;
  }
  out.push([s.slice(i), false]);
  return out.filter(([x]) => x);
}
function setText(node: SVGElement, s: string) {
  if (node.getAttribute('data-t') === s) return;
  node.setAttribute('data-t', s);
  node.textContent = '';
  let down = false;
  for (const [x, sub] of runs(s)) {
    if (!sub && !down) {
      node.append(x);
      continue;
    }
    const t = document.createElementNS(NS, 'tspan');
    if (sub) {
      t.setAttribute('dy', '0.25em');
      t.setAttribute('font-size', '75%');
    } else t.setAttribute('dy', '-0.1875em');
    t.textContent = x;
    node.append(t);
    down = sub;
  }
}
// Keep the seven authored roles and numeric values. Only the interiors of
// solid shapes get light, so line dimensions, masks and axes stay exact.
export const surfaces: Record<string, [string, string, string]> = {
  '#172136': ['#273f74', '#16294e', '#122243'],
  '#6cb6ff': ['#a1edff', '#60baff', '#4597ff'],
  '#5ad1b3': ['#95ffe0', '#59d4ba', '#30baae'],
  '#c39bff': ['#e3ccff', '#c69eff', '#ab86f8'],
  '#ff7a70': ['#ffac8a', '#ff8176', '#ff636a'],
  '#ffd866': ['#fff59d', '#ffda6d', '#ffb942'],
};
export function apply(node: SVGElement, a: Attrs, lang: 'en' | 'zh') {
  for (const [k, raw] of Object.entries(a)) {
    if (raw === null) {
      node.removeAttribute(k);
      continue;
    }
    const v = isBi(raw) ? raw[lang] : raw;
    if (k === 'text') setText(node, String(v));
    else if (k === 'o') node.setAttribute('opacity', String(v));
    else if (
      k === 'fill' &&
      typeof v === 'string' &&
      Object.hasOwn(surfaces, v) &&
      ['rect', 'circle'].includes(node.tagName)
    )
      node.setAttribute('fill', 'url(#' + node.dataset.markerPrefix + 'paint' + v.slice(1) + ')');
    else if (k === 'fill' && v === '#8b97ad' && node.tagName === 'text')
      node.setAttribute('fill', '#adc3e6');
    else
      node.setAttribute(
        k,
        typeof v === 'number'
          ? String(Math.round(v * 100) / 100)
          : String(v).replace('url(#ah', 'url(#' + node.dataset.markerPrefix + 'ah'),
      );
  }
}

/** One union for the entire sequence, so a label arriving late cannot cause
 * the coordinate system to jump under the reader. Include marker clearance. */
export function cameraBounds(s: Scene, b: Pick<DOMRect, 'x' | 'y' | 'width' | 'height'>) {
  if (!b.width || !b.height) return { x: -6, y: -6, width: s.w + 12, height: s.h + 12 };
  const x = Math.floor(b.x) - 9,
    y = Math.floor(b.y) - 9;
  return {
    x,
    y,
    width: Math.ceil(b.x + b.width) + 9 - x,
    height: Math.ceil(b.y + b.height) + 9 - y,
  };
}
export function measureFrames(
  svg: SVGSVGElement,
  scene: Scene,
  timeline: ReturnType<typeof states>,
  lang: 'zh' | 'en',
) {
  const group = document.createElementNS(NS, 'g');
  group.setAttribute('visibility', 'hidden');
  const seen = new Set<string>();
  for (const frame of timeline)
    for (const { id, t } of scene.els) {
      if (!frame[id].o) continue;
      const key = id + JSON.stringify(frame[id]);
      if (seen.has(key)) continue;
      seen.add(key);
      const node = document.createElementNS(NS, t);
      apply(node, frame[id], lang);
      group.append(node);
    }
  svg.append(group);
  const box = cameraBounds(scene, group.getBBox());
  group.remove();
  return box;
}
