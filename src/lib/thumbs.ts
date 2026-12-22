/**
 * Small drawn pictures for cards: one per explainer and one per course part.
 * They show the real shape of the idea, use the theme's colours, and are the same on every build.
 */
const W = 320,
  H = 180;

/** Same numbers on every build. */
function random(seed: number) {
  let s = seed;
  return () => {
    s = (s * 1664525 + 1013904223) % 4294967296;
    return s / 4294967296;
  };
}
const r1 = (n: number) => Math.round(n * 10) / 10;
const line = (x1: number, y1: number, x2: number, y2: number, c = 'line', w = 1.5, more = '') =>
  `<line x1="${r1(x1)}" y1="${r1(y1)}" x2="${r1(x2)}" y2="${r1(y2)}" style="stroke:var(--${c});stroke-width:${w}" ${more}/>`;
const dot = (x: number, y: number, r: number, c = 'blue', o = 1) =>
  `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r)}" style="fill:var(--${c})"${o < 1 ? ` opacity="${r1(o * 10) / 10}"` : ''}/>`;
const ring = (x: number, y: number, r: number, c = 'ink', w = 2) =>
  `<circle cx="${r1(x)}" cy="${r1(y)}" r="${r}" style="fill:var(--paper);stroke:var(--${c});stroke-width:${w}"/>`;
const box = (x: number, y: number, w: number, h: number, c: string, o = 1, rx = 2) =>
  `<rect x="${r1(x)}" y="${r1(y)}" width="${r1(w)}" height="${r1(h)}" rx="${rx}" style="fill:var(--${c})"${o < 1 ? ` opacity="${Math.round(o * 100) / 100}"` : ''}/>`;
const frame = (x: number, y: number, w: number, h: number, c: string, sw = 2, rx = 2) =>
  `<rect x="${r1(x)}" y="${r1(y)}" width="${w}" height="${h}" rx="${rx}" style="fill:none;stroke:var(--${c});stroke-width:${sw}"/>`;
const path = (d: string, c: string, w = 2, fill = 'none', o = 1) =>
  `<path d="${d}" style="fill:${fill === 'none' ? 'none' : `var(--${fill})`};stroke:${c === 'none' ? 'none' : `var(--${c})`};stroke-width:${w};stroke-linecap:round;stroke-linejoin:round"${o < 1 ? ` opacity="${o}"` : ''}/>`;
const text = (x: number, y: number, s: string, c = 'ink', size = 14, more = '') =>
  `<text x="${x}" y="${y}" style="fill:var(--${c});font:600 ${size}px var(--mono)" ${more}>${s}</text>`;

function transformer() {
  const xs = Array.from({ length: 8 }, (_, i) => 34 + i * 36);
  const weights = [0.6, 0.4, 2.2, 0.8, 1.2, 6.5, 3.4];
  return [
    ...xs.map((x) => line(x, 26, x, 158)),
    ...weights.map((w, i) =>
      path(
        `M${xs[i]} 44C${xs[i]} 104 ${xs[7]} 74 ${xs[7]} 136`,
        'blue',
        w,
        'none',
        w > 2 ? 0.95 : 0.4,
      ),
    ),
    ...xs.map((x) => dot(x, 38, 4.5, 'ink')),
    ...xs.slice(0, 7).map((x) => ring(x, 142, 5, 'muted')),
    dot(xs[7]!, 142, 8),
  ].join('');
}
function backpropagation() {
  const layers = [[60, 120], [40, 90, 140], [90]].map((ys, l) =>
    ys.map((y) => [56 + l * 104, y] as const),
  );
  const out: string[] = [];
  const strong = new Set(['0.1-1.0', '1.0-2.0', '0.0-1.1', '1.1-2.0']);
  for (let l = 0; l < 2; l++)
    layers[l]!.forEach(([x1, y1], i) =>
      layers[l + 1]!.forEach(([x2, y2], j) => {
        const hot = strong.has(`${l}.${i}-${l + 1}.${j}`);
        out.push(line(x1, y1, x2, y2, hot ? 'orange' : 'line', hot ? 3.5 : 1.5));
      }),
    );
  layers.flat().forEach(([x, y]) => out.push(ring(x, y, 13, 'ink')));
  out.push(path('M278 90H296', 'ink'), path('M298 128H214M224 119L213 128L224 137', 'orange', 2.5));
  return out.join('');
}
function convolution() {
  const rows = ['0011100', '0100010', '0000010', '0001100', '0010000', '0111110'];
  const out: string[] = [];
  rows.forEach((row, r) =>
    [...row].forEach((v, c) =>
      out.push(
        box(28 + c * 21, 27 + r * 21, 19, 19, v === '1' ? 'ink' : 'line', v === '1' ? 0.9 : 0.7),
      ),
    ),
  );
  out.push(frame(25.5, 45.5, 66, 66, 'blue', 3.5, 3));
  out.push(line(92, 46, 212, 74, 'blue', 1.5, 'stroke-dasharray="4 4"'));
  out.push(line(92, 111, 212, 96, 'blue', 1.5, 'stroke-dasharray="4 4"'));
  const shade = [0.15, 0.5, 0.25, 0.1, 0.9, 0.35, 0.2, 0.6, 0.3, 0.75, 0.15, 0.45];
  shade.forEach((s, i) =>
    out.push(box(212 + (i % 3) * 25, 49 + Math.floor(i / 3) * 25, 22, 22, 'blue', s)),
  );
  return out.join('');
}
function memory() {
  const out: string[] = [];
  [
    [52, (i: number) => 0.95 * 0.55 ** i, 'orange'],
    [118, (i: number) => 0.95 - i * 0.045, 'blue'],
  ].forEach(([y, fade, c]) => {
    for (let i = 0; i < 7; i++) {
      const x = 28 + i * 39;
      if (i < 6) out.push(line(x + 27, (y as number) + 14, x + 39, (y as number) + 14, 'muted'));
      out.push(box(x, y as number, 27, 27, c as string, (fade as (i: number) => number)(i), 4));
      out.push(frame(x, y as number, 27, 27, c as string, 1.5, 4));
    }
  });
  return out.join('');
}
function classic() {
  const next = random(9);
  const edge = (x: number) => 96 + 34 * Math.sin((x - 40) / 46);
  const curve = Array.from({ length: 33 }, (_, i) => `${i * 10} ${r1(edge(i * 10))}`).join('L');
  const out = [
    path(`M0 0L${curve}L320 0Z`, 'none', 0, 'blue-soft'),
    path(`M0 180L${curve}L320 180Z`, 'none', 0, 'orange-soft'),
    path(`M${curve}`, 'ink', 2),
  ];
  for (let i = 0; i < 34; i++) {
    const x = 18 + next() * 284,
      gap = 16 + next() * 46,
      up = i % 2 === 0,
      y = edge(x) + (up ? -gap : gap);
    if (y > 12 && y < 168) out.push(dot(x, y, 5, up ? 'blue' : 'orange'));
  }
  return out.join('');
}
function search() {
  const wall = new Set(['3.1', '3.2', '3.3', '3.4', '7.3', '7.4', '7.5', '7.6', '8.3', '9.3']);
  const way = [
    [1, 3],
    [1, 4],
    [2, 5],
    [3, 5],
    [4, 5],
    [5, 4],
    [5, 3],
    [6, 2],
    [7, 2],
    [8, 2],
    [9, 2],
    [10, 2],
    [10, 3],
    [10, 4],
  ];
  const out: string[] = [];
  for (let c = 0; c < 12; c++)
    for (let r = 0; r < 7; r++) {
      const seen = Math.hypot(c - 1, r - 3) < 7.4 && !wall.has(`${c}.${r}`);
      out.push(
        box(
          22 + c * 23,
          10 + r * 23,
          21,
          21,
          wall.has(`${c}.${r}`) ? 'ink' : seen ? 'blue' : 'line',
          wall.has(`${c}.${r}`) ? 0.85 : seen ? 0.28 - 0.02 * Math.hypot(c - 1, r - 3) : 0.6,
        ),
      );
    }
  const at = (c: number, r: number) => `${32.5 + c * 23} ${20.5 + r * 23}`;
  out.push(path(`M${way.map(([c, r]) => at(c!, r!)).join('L')}`, 'blue', 4));
  out.push(dot(55.5, 89.5, 7), dot(262.5, 112.5, 7, 'green'));
  return out.join('');
}
function rewards() {
  const out: string[] = [];
  const turn: Record<string, string> = {
    '4.0': '>',
    '3.1': '^',
    '4.1': '^',
    '0.2': '^',
    '2.2': '<',
    '4.2': '<',
    '5.2': '<',
    '0.1': '^',
  };
  for (let r = 0; r < 3; r++)
    for (let c = 0; c < 6; c++) {
      const x = 28 + c * 45,
        y = 24 + r * 45,
        key = `${c}.${r}`;
      if (key === '5.0')
        out.push(
          box(x, y, 42, 42, 'green', 1, 5),
          path(`M${x + 12} ${y + 21}L${x + 19} ${y + 28}L${x + 31} ${y + 14}`, 'paper', 4),
        );
      else if (key === '5.1')
        out.push(
          box(x, y, 42, 42, 'orange', 1, 5),
          path(
            `M${x + 14} ${y + 14}L${x + 28} ${y + 28}M${x + 28} ${y + 14}L${x + 14} ${y + 28}`,
            'paper',
            4,
          ),
        );
      else if (key === '1.1') out.push(box(x, y, 42, 42, 'ink', 0.85, 5));
      else {
        out.push(box(x, y, 42, 42, 'blue', 0.08 + 0.075 * (c + (2 - r)), 5));
        const spin = { '>': 0, '^': -90, '<': 180 }[turn[key] ?? (r === 0 ? '>' : '^')]!;
        out.push(
          `<g transform="rotate(${spin} ${x + 21} ${y + 21})">${path(`M${x + 11} ${y + 21}H${x + 31}M${x + 24} ${y + 14}L${x + 31} ${y + 21}L${x + 24} ${y + 28}`, 'ink', 2.5)}</g>`,
        );
      }
    }
  return out.join('');
}
function generate() {
  const next = random(23);
  const gauss = () => Math.sqrt(-2 * Math.log(next() || 0.5)) * Math.cos(2 * Math.PI * next());
  const out: string[] = [];
  const points = Array.from({ length: 90 }, (_, i) => {
    const t = (i / 90) * 4.1 * Math.PI;
    return [6 + t * 2.75, t, gauss() * 21, gauss() * 21];
  });
  [1, 0.42, 0].forEach((noise, k) => {
    const cx = 58 + k * 102;
    points.forEach(([r, t, nx, ny]) => {
      const x = Math.cos(t!) * r! * (1 - noise) + nx! * noise,
        y = Math.sin(t!) * r! * (1 - noise) + ny! * noise;
      out.push(dot(cx + x, 90 + y, 2.4, k === 2 ? 'blue' : 'muted', k === 2 ? 1 : 0.8));
    });
    if (k < 2)
      out.push(
        path(`M${cx + 45} 90H${cx + 57}M${cx + 52} 85L${cx + 57} 90L${cx + 52} 95`, 'ink', 2),
      );
  });
  return out.join('');
}
function retrieval() {
  const out = [
    frame(20, 70, 92, 40, 'blue', 2.5, 6),
    box(32, 84, 52, 5, 'blue', 1, 2),
    box(32, 94, 34, 5, 'blue', 0.5, 2),
  ];
  const near = [0.25, 1, 0.35, 0.8, 0.15];
  near.forEach((n, i) => {
    const y = 14 + i * 32,
      hot = n > 0.6;
    out.push(
      path(
        `M112 90C150 90 150 ${y + 12} 186 ${y + 12}`,
        hot ? 'blue' : 'line',
        hot ? 1 + 3 * n : 1.5,
      ),
    );
    out.push(frame(186, y, 112, 25, hot ? 'blue' : 'line', hot ? 2 : 1.5, 4));
    out.push(
      box(195, y + 7, 60 + ((i * 17) % 30), 4, hot ? 'ink' : 'muted', hot ? 1 : 0.5),
      box(195, y + 15, 38 + ((i * 29) % 40), 4, hot ? 'ink' : 'muted', hot ? 1 : 0.5),
    );
  });
  return out.join('');
}
function chance() {
  const out: string[] = [];
  for (let r = 0; r < 8; r++)
    for (let c = 0; c < 15; c++) {
      const i = r * 15 + c,
        ill = i < 2,
        flagged = i >= 2 && i < 12;
      out.push(
        dot(
          27 + c * 19,
          23 + r * 19,
          6.5,
          ill ? 'blue' : flagged ? 'orange' : 'line',
          ill || flagged ? 1 : 0.9,
        ),
      );
    }
  out.push(frame(16, 12, 232, 22, 'ink', 2, 11));
  return out.join('');
}
function optimizers() {
  const out: string[] = [];
  for (let i = 6; i >= 1; i--)
    out.push(
      `<ellipse cx="206" cy="98" rx="${i * 33}" ry="${i * 15}" transform="rotate(-14 206 98)" style="fill:var(--blue);stroke:var(--line);stroke-width:1.2;fill-opacity:0.05"/>`,
    );
  out.push(path('M36 40L66 122L88 64L112 126L132 78L152 118L168 86L184 108L206 98', 'orange', 2.5));
  out.push(path('M36 40C70 74 92 112 134 116S186 104 206 98', 'blue', 3.5));
  out.push(dot(36, 40, 6, 'ink'), dot(206, 98, 7, 'green'));
  return out.join('');
}
function partStart() {
  const pts = [
    [70, 126],
    [112, 104],
    [150, 92],
    [196, 62],
    [240, 44],
  ];
  return [
    line(44, 152, 286, 152, 'muted'),
    line(44, 20, 44, 152, 'muted'),
    ...pts.map(([x, y]) => line(x!, y!, x!, 146 - (x! - 44) * 0.36, 'orange', 3)),
    path('M44 146L282 60', 'blue', 4),
    ...pts.map(([x, y]) => dot(x!, y!, 6, 'ink')),
    path('M268 96A44 44 0 0 0 284 40', 'muted', 2),
    path('M276 44L284 39L289 48', 'muted', 2),
  ].join('');
}
function partCode() {
  return [
    frame(26, 24, 268, 82, 'line', 2, 6),
    text(
      42,
      56,
      '<tspan style="fill:var(--blue)">for</tspan> day <tspan style="fill:var(--blue)">in</tspan> [1, 2, 3]:',
      'ink',
      15,
      'xml:space="preserve"',
    ),
    text(
      42,
      84,
      '    print(day * <tspan style="fill:var(--orange)">10</tspan>)',
      'ink',
      15,
      'xml:space="preserve"',
    ),
    path('M44 126L56 135L44 144Z', 'none', 0, 'blue'),
    text(70, 141, '10  20  30', 'muted', 16, 'xml:space="preserve"'),
  ].join('');
}
function partMath() {
  const f = (x: number) => 148 - (x - 60) ** 2 / 330;
  return [
    line(30, 156, 296, 156, 'muted'),
    line(44, 18, 44, 168, 'muted'),
    path(
      `M${Array.from({ length: 24 }, (_, i) => `${60 + i * 9} ${r1(f(60 + i * 9))}`).join('L')}`,
      'ink',
      3,
    ),
    path('M104 170L262 47', 'blue', 3.5),
    line(150, f(176) + 20.2, 202, f(176) + 20.2, 'orange', 3),
    line(202, f(176) + 20.2, 202, f(176) - 20.2, 'orange', 3),
    dot(176, f(176), 7),
  ].join('');
}
function partLearn() {
  const steps = [
    [56, 34],
    [84, 74],
    [112, 101],
    [142, 120],
    [174, 132],
    [208, 140],
  ];
  const y = (x: number) => 30 + 118 * (1 - Math.exp(-(x - 48) / 62));
  return [
    line(36, 156, 296, 156, 'muted'),
    line(40, 18, 40, 160, 'muted'),
    path(
      `M${Array.from({ length: 26 }, (_, i) => `${48 + i * 9} ${r1(y(48 + i * 9))}`).join('L')}`,
      'line',
      5,
    ),
    ...steps.map(([x], i) => dot(x!, y(x!), 6.5, 'blue', 0.35 + i * 0.13)),
  ].join('');
}
function partNets() {
  const layers = [3, 5, 5, 2].map((n, l) =>
    Array.from({ length: n }, (_, i) => [44 + l * 77, 90 + (i - (n - 1) / 2) * 31] as const),
  );
  const next = random(5);
  const out: string[] = [];
  for (let l = 0; l < 3; l++)
    for (const [x1, y1] of layers[l]!)
      for (const [x2, y2] of layers[l + 1]!) {
        const w = next();
        out.push(
          line(
            x1,
            y1,
            x2,
            y2,
            w > 0.72 ? 'blue' : w < 0.12 ? 'orange' : 'line',
            w > 0.72 || w < 0.12 ? 2.2 : 1.2,
          ),
        );
      }
  layers.forEach((ys, l) =>
    ys.forEach(([x, y]) => out.push(l === 3 ? dot(x, y, 10) : ring(x, y, 9))),
  );
  return out.join('');
}
function partLanguage() {
  const out = [28, 92, 142].map((x, i) => box(x, 26, [58, 44, 74][i]!, 28, 'blue-soft', 1, 5));
  out.push(
    text(39, 45, 'the', 'ink', 14),
    text(101, 45, 'cat', 'ink', 14),
    text(153, 45, 'sat on', 'ink', 14),
  );
  out.push(frame(222, 26, 70, 28, 'blue', 2, 5), text(251, 46, '?', 'blue', 16));
  [
    ['the', 0.92],
    ['a', 0.5],
    ['my', 0.28],
  ].forEach(([w, p], i) => {
    const y = 78 + i * 29;
    out.push(
      text(28, y + 14, w as string, 'ink', 14),
      box(76, y, 216, 18, 'line', 0.6, 3),
      box(76, y, 216 * (p as number) * 0.8, 18, 'blue', i ? 0.45 : 1, 3),
    );
  });
  return out.join('');
}

const thumbs: Record<string, () => string> = {
  transformer,
  backpropagation,
  convolution,
  memory,
  classic,
  search,
  rewards,
  generate,
  retrieval,
  chance,
  optimizers,
  'part-start': partStart,
  'part-code': partCode,
  'part-math': partMath,
  'part-learning': partLearn,
  'part-networks': partNets,
  'part-llm': partLanguage,
};
export function thumb(id: string) {
  const draw = thumbs[id];
  if (!draw) throw new Error(`No picture for ${id}`);
  return `<svg viewBox="0 0 ${W} ${H}" aria-hidden="true" focusable="false">${draw()}</svg>`;
}
