import { it, expect, describe } from 'vitest';
import { renderToString } from 'katex';
import { signs, notation, type Sign } from '../src/lib/notation';
import { drawNotation } from '../src/lib/notation-drawings';
import { symbols } from '../src/data/notation-examples';

const m = String.raw;
describe('The notation reader', () => {
  it('has two worked cases and a bilingual explanation for every control', () => {
    const keys = Object.keys(signs) as Sign[];
    expect(Object.keys(symbols).sort()).toEqual([...keys].sort());
    expect(new Set(Object.values(signs)).size).toBe(keys.length);
    for (const k of keys) {
      const x = symbols[k];
      expect(x.en[0]).toMatch(/[a-z]/i);
      expect(x.zh[0]).toMatch(/\p{Script=Han}/u);
      expect(x.en[1].length).toBeGreaterThan(24);
      expect(x.zh[1].length).toBeGreaterThan(10);
      expect(x.cases[0]).not.toEqual(x.cases[1]);
      expect(
        x.cases.some((c) => notation(c).includes(k)),
        k,
      ).toBe(true);
      for (const s of x.cases)
        expect(
          renderToString(s, {
            strict: 'error',
            trust: false,
            throwOnError: true,
            maxExpand: 300,
            maxSize: 15,
            output: 'htmlAndMathml',
          }),
        ).toContain('application/x-tex');
    }
  });
  it('distinguishes commands, operator limits and superscripts', () => {
    expect(
      notation(m`A=\operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}+M\right),\quad O=AV`),
    ).toEqual(['softmax', 'transpose', 'root', 'fraction', 'index']);
    expect(notation(m`a^\top b + b^{\!\top}a`)).toEqual(['transpose']);
    expect(notation(m`\sum_{i=1}^4 t_i`)).toEqual(['sum', 'index']);
    expect(notation(m`\sum_{i=1}^4 t_i^2`)).toContain('power');
    expect(notation(m`\bigwedge_{i=0}^{4}C_i`)).toEqual(['conjunction', 'index']);
    expect(notation(m`\mathbb R^2`)).toEqual(['real']);
    expect(notation(m`\mathbb{R}^{4\times 4}`)).toEqual(['real']);
    expect(notation(m`\mathbb{E}_p[X]`)).toEqual(['expectation', 'index']);
    expect(notation(m`\arg\max_x s(x)`)).toEqual(['argmax', 'index']);
    expect(notation(m`\operatorname*{argmin}_{w} L(w)`)).toEqual(['argmin', 'index']);
    expect(notation(m`\widehat{y} \ne \hat y`)).toEqual(['hat', 'unequal']);
    expect(notation(m`p(x\mid y)`)).toContain('given');
  });
  it('does not invent definitions for bare letters or match text and unrelated commands', () => {
    for (const s of [
      m`\infty`,
      m`\infty+\text{max_cost}`,
      m`\sqrt[3]{8}`,
      m`\operatorname{logits}(x)`,
      m`\theta + \pi + W`,
      m`A\mid B`,
      m`\left(x\right)`,
      m`\top`,
      m`A^{-1}`,
      '',
    ]) {
      expect(notation(s), s).toEqual([]);
    }
  });
  it('keeps every visual case on the canvas and every caption in the selected language', () => {
    for (const key of Object.keys(signs) as Sign[]) {
      for (const b of [false, true]) {
        const a = drawNotation(key, 'en', b),
          z = drawNotation(key, 'zh', b);
        const name = key + (b ? ' B' : ' A');
        expect(a.height).toBe(z.height);
        expect(a.caption, name).toMatch(/[a-zA-Z]/);
        expect(z.caption, name).toMatch(/\p{Script=Han}/u);
        expect(JSON.stringify(a.marks), name).not.toEqual(
          JSON.stringify(drawNotation(key, 'en', !b).marks),
        );
        const geometry = (s: typeof a) =>
          s.marks.map((m) => (m.type === 'label' ? { ...m, value: null } : m));
        expect(geometry(a), name).toEqual(geometry(z));
        for (const scene of [a, z]) {
          expect(JSON.stringify(scene), name).not.toMatch(/NaN|undefined|Infinity|null/);
          expect(scene.marks.length).toBeGreaterThan(1);
          expect(
            scene.marks.some((d) => d.focus),
            name,
          ).toBe(true);
          function inside(x: number, y: number) {
            expect(
              x >= 0 && y >= 0 && x <= 240 && y <= scene.height,
              name + ' (' + x + ',' + y + ')',
            ).toBe(true);
          }
          for (const m of scene.marks) {
            if (m.type === 'line')
              for (const pair of m.path.split(/[ML]/).slice(1)) {
                const [x, y] = pair.split(' ').map(Number);
                inside(x!, y!);
              }
            else {
              inside(m.x, m.y);
              if (m.type === 'box') inside(m.x + m.w, m.y + m.h);
              if (m.type === 'point') {
                inside(m.x - m.size, m.y - m.size);
                inside(m.x + m.size, m.y + m.size);
              }
            }
          }
        }
      }
    }
  });
  it('derives the highlighted lengths, positions and labels from the worked case', () => {
    const chart = (key: Sign, b = false) => drawNotation(key, 'en', b).marks;
    const labels = (key: Sign, b = false) =>
      chart(key, b).flatMap((m) => (m.type === 'label' && m.focus ? [m.value] : []));
    for (const b of [false, true]) {
      const share = chart('softmax', b).flatMap((m) =>
        m.type === 'box' && m.bar && !m.outline ? [m.w] : [],
      );
      expect(share.reduce((a, c) => a + c)).toBeCloseTo(126, 8);
      expect(share[1]! / 126).toBeCloseTo(b ? 3 / 4 : 1 / 2, 8);
      expect(labels('transpose', b)).toEqual(b ? ['9', '9'] : ['2', '2']);
      expect(labels('gradient', b)[1]).toBe(b ? 'slope 4' : 'slope 2');
      expect(labels('partial', b)[1]).toBe(b ? 'slope 3' : 'slope 2');
      expect(chart('matrix', b).filter((m) => m.type === 'box')).toHaveLength(6);
      expect(chart('root', b).filter((m) => m.type === 'box')).toHaveLength(b ? 36 : 9);
      expect(chart('integral', b).filter((m) => m.type === 'box')).toHaveLength(b ? 12 : 6);
      expect(chart('fraction', b).filter((m) => m.type === 'point')).toHaveLength(12);
      expect(chart('fraction', b).filter((m) => m.type === 'box')).toHaveLength(b ? 6 : 3);
      expect(chart('choose', b).filter((m) => m.type === 'box')).toHaveLength(b ? 6 : 4);
      expect(labels('maximum', b).at(-1)).toBe(b ? '3' : '2');
      expect(labels('minimum', b).at(-1)).toBe(b ? '3' : '1');
      expect(labels('index', b)[0]).toBe(b ? '7' : '4');
      expect(labels('pairwise', b).at(-1)).toBe(b ? '0' : '15');
      expect(labels('argmax', b)).toEqual([b ? '5' : '2']);
      expect(labels('argmin', b)).toEqual([b ? '5' : '2']);
    }
  });
  it('checks illustrative arithmetic without the renderer', () => {
    for (const b of [0, Math.log(3)]) {
      const weights = [1, Math.exp(b)].map((i) => i / (1 + Math.exp(b)));
      expect(weights[0]).toBeCloseTo(b ? 0.25 : 0.5, 12);
      expect(weights[1]).toBeCloseTo(b ? 0.75 : 0.5, 12);
    }
    const f = (x: number, y: number) => x * x + 3 * y,
      h = 1e-5;
    for (const x of [1, 2]) {
      expect((f(x + h, 1) - f(x - h, 1)) / (2 * h)).toBeCloseTo(2 * x, 7);
      expect((f(x, 1 + h) - f(x, 1 - h)) / (2 * h)).toBeCloseTo(3, 7);
    }
    expect(
      [
        [1, 3],
        [0, 4],
      ].map((a) => a.reduce((s, x) => s + (x - 2) ** 2, 0) / a.length),
    ).toEqual([1, 4]);
    expect([Math.tanh(-1), Math.tanh(1)].map((y) => +y.toFixed(3))).toEqual([-0.762, 0.762]);
  });
});
