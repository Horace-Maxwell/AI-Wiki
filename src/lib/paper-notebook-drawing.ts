/** The diagrams are rendered at build time. A notebook must be legible on a
 * fresh machine, including renderers which strip SVG and remote fonts. */
import { readFileSync } from 'node:fs';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import sharp from 'sharp';
import { PaperDrawing } from '../components/studio/PaperVisual';
import type { Mark } from './paper-picture';

type Glyph = [string, number, number, number, number, number, string];
const shapes: Glyph[] = JSON.parse(readFileSync('vendor/paper-labels/glyphs.json', 'utf8'));
const alphabet = new Map(shapes.map((g) => [g[0], g]));
const colors: Record<string, string> = {
  ink: '#101b36',
  muted: '#50617d',
  blue: '#1245d9',
  green: '#006e57',
  gold: '#a24b00',
  edge: '#b3c6ed',
  raised: '#f7f9ff',
};

function label(
  x: number,
  y: number,
  txt: string,
  size: number,
  anchor: string,
  fill: string,
  width: number,
) {
  const chars = Array.from(txt, (c) => {
    const glyph = alphabet.get(c);
    if (!glyph) throw new Error('Update the paper label alphabet for ' + c);
    return glyph;
  });
  let w = 0,
    left = Infinity,
    right = -Infinity,
    top = Infinity,
    bottom = -Infinity;
  const paths = chars.map(([, advance, l, t, r, b, d]) => {
    const offset = w;
    w += advance;
    if (!d) return '';
    left = Math.min(left, l + offset);
    right = Math.max(right, r + offset);
    top = Math.min(top, t);
    bottom = Math.max(bottom, b);
    return `<path transform="translate(${offset} 0)" d="${d}"/>`;
  });
  if (right <= left) throw Error('Empty graphic label');
  const start = anchor === 'start' ? left : anchor === 'end' ? right : (left + right) / 2;
  const scale = Math.min(
    size / 1000,
    (x - 1) / (start - left || 1),
    (width - 1 - x) / (right - start || 1),
  );
  const dx = x - scale * start,
    dy = y - (scale * (top + bottom)) / 2;
  const svg = `<g fill="${fill}" transform="translate(${dx} ${dy}) scale(${scale})">${paths.join('')}</g>`;
  return {
    svg,
    txt,
    l: dx + left * scale,
    r: dx + right * scale,
    t: dy + top * scale,
    b: dy + bottom * scale,
    scale,
  };
}

export function plotText(x: number, y: number, text: string, color: string, anchor: string) {
  return label(x, y, text, 17, anchor, color, 820).svg;
}

export function pictureSVG(marks: Mark[]) {
  const base = renderToStaticMarkup(
    createElement(PaperDrawing, { marks: marks.filter((m) => m.kind !== 'label') }),
  );
  const geometry = base
    .slice(base.indexOf('>') + 1, -6)
    .replace(/var\(--(?:draw-)?([\w-]+)\)/g, (_, key: string) => {
      if (!colors[key]) throw Error('Unknown drawing color ' + key);
      return colors[key];
    });
  const labels = marks
    .filter((m) => m.kind === 'label')
    .map((m) => label(m.x, m.y, m.value, m.size, m.align, colors[m.tone]!, 320));
  for (const [i, a] of labels.entries()) {
    if (a.scale < 0.01 || a.t < 0 || a.b > 160) throw Error('Clipped or small label ' + a.txt);
    for (const b of labels.slice(0, i)) {
      if (
        Math.min(a.r, b.r) - Math.max(a.l, b.l) > 0.5 &&
        Math.min(a.b, b.b) - Math.max(a.t, b.t) > 1
      )
        throw Error('Overlapping diagram labels ' + a.txt + ' and ' + b.txt);
    }
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="320" height="160" viewBox="0 0 320 160"><rect width="320" height="160" rx="8" fill="${colors.raised}"/>${geometry}${labels.map((l) => l.svg).join('')}</svg>`;
}

export async function notebookDrawing(marks: Mark[]) {
  const bytes = await sharp(Buffer.from(pictureSVG(marks)), { density: 126 })
    // Keep the 560 × 280 outlines sharp. A four-bit indexed PNG leaves
    // space for all six steps inside the downloadable archive.
    .flatten({ background: colors.raised! })
    .png({ palette: true, colours: 16, dither: 0, effort: 5, compressionLevel: 9 })
    .toBuffer();
  return bytes.toString('base64');
}
