import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import audit from '../editorial/learning-studio/paper-reviews/teaching.json';
import { describe, it, expect } from 'vitest';
import katex from 'katex';
import { paperProgram } from '../src/lib/paper-python';
import { recipes } from '../src/data/paper-python';
import { equationNotes } from '../src/data/paper-lines';
import { mainLines, paperFormula } from '../src/lib/paper-formula';
import { research, reviewFor } from '../src/data/research';
import { paperLens, illustrated } from '../src/data/paper-visuals';
import { demoFor } from '../src/data/paper-experiments';
import { drawPaper } from '../src/lib/paper-pictures';
import { readNote } from '../src/lib/paper-picture';
import { notation } from '../src/lib/notation';
import { traceMath, traceValue } from '../src/lib/paper-trace';

describe('Interactive paper library', () => {
  it('keeps the teaching record tied to the checked files', () => {
    expect(audit.status).toBe('ai-self-check');
    // The bilingual search button is part of the paper reader's shared shell.
    expect(audit.sha256).toHaveProperty(['src/layouts/Shell.astro']);
    expect(audit.sha256).toHaveProperty(['src/lib/reveal-comparison.ts']);
    for (const [path, hash] of Object.entries(audit.sha256)) {
      expect(path).toMatch(/^src\/(?:(?:components|lib|data|pages|styles)\/|layouts\/Shell\.astro$)/);
      expect(path).not.toContain('..');
      const value = readFileSync(path, 'utf8').replaceAll('\r\n', '\n');
      expect(createHash('sha256').update(value).digest('hex'), path).toBe(hash);
    }
  });
  const ids = research.map((r) => r.id);
  const interactive = research.filter((r) => r.model);
  it('covers each catalogued paper once and keeps the two kinds of example distinct', () => {
    expect(new Set(ids).size).toBe(200);
    expect(Object.keys(equationNotes).sort()).toEqual([...ids].sort());
    const computed = interactive.map((r) => r.id).sort();
    expect([...illustrated].sort()).toEqual(computed);
    expect(Object.keys(recipes).sort()).toEqual(computed);
    expect(computed.filter((id) => demoFor.has(id))).toEqual([]);
    expect(new Set([...computed, ...demoFor.keys()]).size).toBe(200);
    expect(new Set(computed.map((id) => paperLens(id, 'en')!.kind)).size).toBe(computed.length);
  });
  it('explains each line and preserves variable names and operators across languages', () => {
    const notes = { en: new Set<string>(), zh: new Set<string>() };
    let count = 0;
    for (const p of research) {
      const plain = (s: string) => s.replace(/\\text\{[^{}]+\}/g, '');
      const lines = mainLines(p.formula);
      count += lines;
      for (const locale of ['en', 'zh'] as const) {
        const tex = paperFormula(p.formula, locale);
        if (locale === 'zh') expect(tex).not.toMatch(/\\text\{[^{}]*[a-z]/i);
        expect(plain(tex), p.id).toBe(plain(p.formula));
        expect(notation(tex).length, p.id).toBeGreaterThan(0);
        expect(notation(tex), p.id).toEqual(notation(p.formula));
        const html = katex.renderToString(tex, {
          displayMode: true,
          throwOnError: true,
          trust: false,
          strict: 'error',
        });
        expect(html, p.id).toContain('application/x-tex');
        const linesForPaper = equationNotes[p.id]![locale];
        expect(linesForPaper, p.id).toHaveLength(lines);
        for (const note of linesForPaper) {
          expect(note, p.id).toMatch(locale === 'zh' ? /\p{Script=Han}/u : /[a-z]/i);
          expect(note, p.id).not.toMatch(/TODO|TBD|^undefined$|NaN|FIXME|@[xabc]/);
          expect(notes[locale].has(note), p.id).toBe(false);
          notes[locale].add(note);
        }
      }
    }
    console.log(count, 'main equation lines in each language');
  }, 30000);
  it('pairs dynamic captions with a working diagram and an executable snapshot', () => {
    const lenses = new Set<string>();
    let inputs = 0;
    for (const { id, model: t } of interactive) {
      if (!t) throw Error(id);
      const en = paperLens(id, 'en')!,
        zh = paperLens(id, 'zh')!;
      const symbols = (s: string) => (s.match(/@[xabc]/g) ?? []).sort().join('');
      expect(en.kind, id).toBe(zh.kind);
      const patterns = new Set<string>();
      for (let k = 0; k < 3; k++) {
        expect(symbols(en.notes[k]!), id + ' ' + k).toBe(symbols(zh.notes[k]!));
        for (const note of [en.notes[k]!, zh.notes[k]!]) {
          expect(lenses.has(note), id).toBe(false);
          lenses.add(note);
        }
      }
      for (const [index, row] of t.rows.entries()) {
        inputs++;
        const rx = recipes[id]!;
        const strings = (l: 'zh' | 'en') => paperProgram(t, rx, index, l).split('\n');
        const enCode = strings('en'),
          cnCode = strings('zh');
        const math = (lines: string[]) => lines.filter((l) => !l.startsWith('# '));
        expect(math(enCode), id).toEqual(math(cnCode));
        expect(math(enCode).join('\n')).toContain(rx.names[0] + ' = ' + String(row[0]));
        expect(
          enCode.filter((line) => line.startsWith('print(')),
          id,
        ).toHaveLength(3);
        const sample = drawPaper(en.kind, 'en', row, 2);
        patterns.add(JSON.stringify(sample.filter((s) => s.kind !== 'label')));
        for (const lens of [en, zh])
          for (const s of lens.notes) {
            if (/@|NaN|Infinity|undefined/.test(readNote(s, row)))
              throw Error(id + ' caption ' + s);
          }
      }
      expect(patterns.size, id + ' geometry never changes').toBeGreaterThan(1);
    }
    console.log(inputs, 'numerical settings,', lenses.size, 'unique localized cues');
  }, 30000);
  it('handles very small probabilities, negative values and exact threshold ties', () => {
    expect(traceValue(255.5 / 256)).toBe('0.998046875');
    expect(traceValue(-0)).toBe('0');
    expect(Number(traceValue(1 / 16 ** 5))).toBeCloseTo(1 / 16 ** 5, 12);
    expect(() => traceValue(Number.POSITIVE_INFINITY)).toThrow();
    const m = reviewFor.get('intriguing-properties-neural-networks')!.model!;
    expect(m.rows.find((r) => r[0] === 0.1)![3]).toBe(0);
    const p = reviewFor.get('long-short-term-memory')!.model!;
    expect(traceMath(p, 2, 0)).toContain('\\approx');
    expect(() => paperProgram(p, recipes['long-short-term-memory']!, 999, 'en')).toThrow();
    expect(() => drawPaper('missing', 'zh', [1, 2, 3, 4], 0)).toThrow();
  });
});
