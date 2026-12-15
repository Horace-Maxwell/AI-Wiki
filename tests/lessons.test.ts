import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import courses from '../src/data/courses.json';
import { lessonOrder } from '../src/data/lessons';
import { topicById } from '../src/lib/catalogue';
import { averageMiss, guess, turn } from '../src/lib/one-knob';

const published = (locale: string) =>
  readdirSync(`src/content/lessons/${locale}`)
    .map((f) => f.replace('.mdx', ''))
    .sort();

describe('from-zero lessons', () => {
  it('has unique ids and real links', () => {
    const ids = lessonOrder.map((o) => o.lesson.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const { lesson } of lessonOrder) {
      for (const topic of lesson.topics) expect(topicById.has(topic), topic).toBe(true);
      for (const id of lesson.courses ?? [])
        expect(
          courses.some((c) => c.id === id),
          id,
        ).toBe(true);
    }
  });
  it('publishes in order and in both languages', () => {
    const ids = lessonOrder.map((o) => o.lesson.id);
    expect(published('en')).toEqual(published('zh'));
    expect(published('zh')).toEqual(ids.slice(0, published('zh').length).sort());
  });
  it('uses the same code and quiz shape in both languages', () => {
    // Drawn code may differ only in the text a reader sees.
    const shape = (locale: string, id: string) => {
      const text = readFileSync(`src/content/lessons/${locale}/${id}.mdx`, 'utf8');
      const cells = [...text.matchAll(/code=\{`([\s\S]*?)`\}/g)].map((m) =>
        m[1]!.replace(/"[^"\n]*"?/g, '""').replace(/#.*/g, '#'),
      );
      return { cells, right: [...text.matchAll(/right: true|text: /g)].map((m) => m[0]) };
    };
    for (const id of published('zh')) expect(shape('en', id), id).toEqual(shape('zh', id));
  });
  it('teaches the numbers the knob computes', () => {
    expect(averageMiss(3)).toBeCloseTo(1.6);
    expect(guess(3, 28)).toBe(84);
    let knob = 1;
    while (turn(knob) !== knob) knob = turn(knob);
    expect(knob).toBe(3);
  });
  it('avoids phrases that tell a beginner it should be easy', () => {
    for (const locale of ['zh', 'en'])
      for (const id of published(locale)) {
        const text = readFileSync(`src/content/lessons/${locale}/${id}.mdx`, 'utf8');
        expect(text, `${locale}/${id}`).not.toMatch(
          /\b(simply|obviously|of course|trivial)\b|显然|不难|众所周知|简单来说/i,
        );
      }
  });
  it('ships Python with the site', () => {
    for (const f of ['pyodide.mjs', 'pyodide.asm.mjs', 'pyodide.asm.wasm', 'python_stdlib.zip'])
      expect(existsSync(`node_modules/pyodide/${f}`), f).toBe(true);
  });
});
