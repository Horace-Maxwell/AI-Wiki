import type { Sketch } from './notation-drawings';
const NS = 'http://www.w3.org/2000/svg';
function icon(tag: string, attrs: Record<string, string | number>) {
  const item = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) item.setAttribute(k, String(v));
  return item;
}
export function drawSketch(sketch: Sketch) {
  const svg = icon('svg', {
    viewBox: '0 0 240 ' + sketch.height,
    width: 240,
    height: sketch.height,
    'aria-hidden': 'true',
    focusable: 'false',
    preserveAspectRatio: 'xMidYMid meet',
  });
  const fg = 'var(--blue-strong)',
    base = 'var(--muted)';
  for (const item of sketch.marks) {
    const color = item.focus ? fg : base;
    if (item.type === 'label') {
      const txt = icon('text', {
        x: item.x,
        y: item.y,
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        fill: item.focus ? fg : 'var(--ink)',
        'font-size': 16,
        'font-weight': item.focus ? 730 : 570,
      });
      txt.textContent = item.value;
      svg.append(txt);
    } else if (item.type === 'line') {
      svg.append(
        icon('path', {
          d: item.path,
          fill: 'none',
          stroke: color,
          'stroke-width': item.weight,
          'stroke-dasharray': item.dash ? '4 4' : 'none',
          'vector-effect': 'non-scaling-stroke',
          'stroke-linecap': 'round',
          'stroke-linejoin': 'round',
        }),
      );
    } else if (item.type === 'point') {
      svg.append(
        icon('circle', {
          cx: item.x,
          cy: item.y,
          r: item.size,
          fill: color,
          stroke: 'var(--paper)',
          'stroke-width': 1.3,
        }),
      );
    } else {
      const bar = item.bar;
      svg.append(
        icon('rect', {
          x: item.x,
          y: item.y,
          width: item.w,
          height: item.h,
          rx: Math.min(item.w / 2, bar ? 3 : 5),
          fill: item.outline
            ? 'none'
            : bar
              ? color
              : item.focus
                ? 'var(--blue-soft)'
                : 'var(--raised)',
          stroke: color,
          'stroke-width': item.focus ? 1.8 : 1,
          'vector-effect': 'non-scaling-stroke',
        }),
      );
    }
  }
  const view = document.createElement('div');
  view.className = 'mr-evidence';
  const words = document.createElement('div');
  words.className = 'mr-takeaway';
  words.textContent = sketch.caption;
  view.append(svg, words);
  return view;
}
