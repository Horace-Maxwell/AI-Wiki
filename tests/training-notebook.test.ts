import { it, expect } from 'vitest';
import { renderToString } from 'katex';
import { readFileSync } from 'node:fs';
import { trainingNotebook } from '../src/lib/training-notebook';
import { corpora, readData } from '../src/lib/tiny-gpt';
import { pythonSnapshot } from '../src/lib/tiny-snapshot';
const base = readFileSync('public/examples/tiny-gpt.py', 'utf8');
const en = trainingNotebook(base, 'en'),
  zh = trainingNotebook(base, 'zh');
const code = (b: typeof en) => b.cells.filter((c) => c.cell_type === 'code');
const math = (raw: string) => [...raw.matchAll(/(\${1,2})([^$]+?)\1/g)].map((m) => m[2]);
it('keeps runnable cells, sources and LaTeX steps paired in Markdown', () => {
  expect(zh.cells.map((c) => c.id)).toEqual(en.cells.map((c) => c.id));
  expect(new Set(en.cells.map((c) => c.id)).size).toBe(en.cells.length);
  expect(code(en)).toHaveLength(9);
  expect(code(zh)).toEqual(code(en));
  for (const c of code(en)) {
    expect(c.outputs).toEqual([]);
    expect(c.execution_count).toBeNull();
  }
  let lines = 0;
  let headings = 0;
  for (const [i, c] of en.cells.entries()) {
    if (c.cell_type === 'code') continue;
    if (/^## \d\./.test(c.source)) headings++;
    const paired = zh.cells[i]!;
    expect(paired.source).not.toEqual(c.source);
    const links = (s: string) => s.match(/https:[^)]+/g) ?? [];
    expect(links(paired.source)).toEqual(links(c.source));
    expect(math(c.source), c.id).toEqual(math(paired.source));
    for (const tex of math(c.source)) {
      expect(renderToString(tex!, { strict: 'error', throwOnError: true, trust: false })).toContain(
        'application/x-tex',
      );
      lines++;
    }
  }
  expect(headings).toBe(7);
  expect(lines).toBe(54);
});
it('only substitutes literals in the data cell for a custom run', () => {
  const d = readData(corpora[1]!);
  if (typeof d === 'string') throw Error(d);
  const s = pythonSnapshot(base, d, '红色 的 球', [0.003, 0.03, 0.01]);
  const cells = trainingNotebook(s, 'zh').cells;
  expect(cells.filter((c) => c.id !== 'corpus')).toEqual(zh.cells.filter((c) => c.id !== 'corpus'));
  const data = cells.find((c) => c.id === 'corpus')!.source;
  expect(data).toContain('prompt = "红色 的 球"');
  expect(data).toContain('rates = [0.003,0.03,0.01]');
  expect(data).not.toContain('red ball');
  expect(() => trainingNotebook(base.replace('# 3.', '# III.'), 'en')).toThrow();
});
