import { NS, surfaces, type Scene } from './diagram-frame';

/** The player and the two comparison panes use the very same geometry.
 * Each drawing owns its paint servers so a hidden or retired copy cannot
 * steal marker URLs from an active SVG elsewhere in the document. */
export function drawScene(scene: Scene, prefix: string, lang: 'en' | 'zh', label?: string | null) {
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', `0 0 ${scene.w} ${scene.h}`);
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', label || scene.title[lang]);
  svg.classList.add('anim-svg');
  svg.style.setProperty('--scene-height', String(scene.h));
  const defs = document.createElementNS(NS, 'defs');
  defs.innerHTML = [
    '#8b97ad',
    '#ffd866',
    '#6cb6ff',
    '#5ad1b3',
    '#ff7a70',
    '#c39bff',
    '#eef2f8',
    '#3a4866',
    '#ffa657',
    '#9bd0ff',
  ]
    .map(
      (c) =>
        `<marker id="${prefix}ah${c.slice(1)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${c}"/></marker>`,
    )
    .join('');
  defs.innerHTML += Object.entries(surfaces)
    .map(
      ([id, [rim, face, shade]]) =>
        `<linearGradient id="${prefix}paint${id.slice(1)}" x2="0" y2="1"><stop stop-color="${rim}"/><stop offset=".33" stop-color="${face}"/><stop offset="1" stop-color="${shade}"/></linearGradient>`,
    )
    .join('');
  svg.append(defs);
  const nodes: Record<string, SVGElement> = {};
  for (const e of scene.els) {
    const n = document.createElementNS(NS, e.t) as SVGElement;
    n.dataset.markerPrefix = prefix;
    nodes[e.id] = n;
    svg.append(n);
  }
  return { svg, nodes };
}
