import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import courses from '../src/data/courses.json';
import { lessonOrder } from '../src/data/lessons';
import { topicById } from '../src/lib/catalogue';
import { bowl, curves, dot, drawBag, length, matmul, stepSlope } from '../src/lib/lesson-math';
import { attend, followers, lossLog, mergePair, mix, pairCounts } from '../src/lib/lesson-llm';
import {
  backprop,
  bendyFit,
  dots,
  fade,
  line,
  makeNet,
  oneWeight,
  runNet,
  softmax,
  trainStep,
  xorNet,
} from '../src/lib/lesson-nets';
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
      return { cells, right: [...text.matchAll(/right: true|\{ text: /g)].map((m) => m[0]) };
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

describe('lesson widgets', () => {
  it('compute the numbers the lessons teach', () => {
    const { square, line, exp, log } = curves;
    expect([0, 1, 2, 3].map(line.f)).toEqual([1, 3, 5, 7]);
    expect([1, 0.1, 0.01].map((s) => Number(stepSlope(square.f, 3, s).toFixed(4)))).toEqual([
      7, 6.1, 6.01,
    ]);
    expect(exp.f(2)).toBeCloseTo(7.389, 3);
    expect(log.f(7.389)).toBeCloseTo(2, 3);
    expect(bowl.height(2, 1)).toBe(5);
    expect(bowl.gradient(2, 1)).toEqual([4, 2]);
    expect(bowl.height(...bowl.down(2, 1))).toBeCloseTo(3.2);
    expect(dot([4, 1], [5, 1])).toBe(21);
    expect(length([3, 4])).toBe(5);
    expect(
      matmul(
        [
          [5, 1],
          [1, 4],
        ],
        [
          [2, 4],
          [3, 1],
        ],
      ),
    ).toEqual([
      [13, 21],
      [14, 8],
    ]);
  });
  it('draws every ball exactly once', () => {
    let n = 0;
    const counts = drawBag([0.5, 0.3, 0.2], 1000, () => (n++ % 1000) / 1000);
    expect(counts.reduce((a, b) => a + b)).toBe(1000);
    expect(counts[0]).toBe(500);
  });
});

describe('language-model widgets', () => {
  it('compute the numbers the lessons teach', () => {
    expect([...followers('the cat sat on the mat the cat ran').get('the')!]).toEqual([
      ['cat', 2],
      ['mat', 1],
    ]);
    let words: string[][] = ['low', 'lower', 'lowest'].map((w) => [...w]);
    while (pairCounts(words)[0]![1] > 1) words = mergePair(words, pairCounts(words)[0]![0]);
    expect(words).toEqual([['low'], ['lowe', 'r'], ['lowe', 's', 't']]);
    expect(
      mix(softmax([2, 1, 0]), [
        [1, 0],
        [0, 1],
        [1, 1],
      ]).map((v) => Number(v.toFixed(3))),
    ).toEqual([0.755, 0.335]);
    const cat = attend(1);
    expect([cat.q, cat.scores]).toEqual([
      [1, 2],
      [3, 5],
    ]);
    expect(cat.out.map((v) => Number(v.toFixed(3)))).toEqual([1.196, 2.413]);
    expect(softmax([2, 1, 0], 0.5).map((v) => Number(v.toFixed(3)))).toEqual([0.867, 0.117, 0.016]);
    expect(softmax([2, 1, 0], 2).map((v) => Number(v.toFixed(3)))).toEqual([0.506, 0.307, 0.186]);
  });
  it('uses the training record of the model that ships', () => {
    const model = JSON.parse(readFileSync('public/models/mini/model.json', 'utf8'));
    expect(lossLog.at(-1)).toBeCloseTo(model.heldOutLoss, 3);
    expect(lossLog.length - 1).toBe(model.steps / 1000);
  });
});

describe('learning and network widgets', () => {
  it('compute the numbers the lessons teach', () => {
    expect(line.squares(3, 0)).toBeCloseTo(2.8);
    expect(oneWeight.slope(2)).toBe(-914);
    expect([0, 1, 2, 3].map((i) => xorNet(i >> 1, i & 1).out)).toEqual([0, 1, 1, 0]);
    expect(backprop(2, 3, 4, 20)).toMatchObject({ loss: 16, dOut: 8, dW2: 48, dH: 32, dW1: 64 });
    expect(bendyFit(6).train).toBeCloseTo(0, 6);
    expect(bendyFit(6).test).toBeGreaterThan(3 * bendyFit(1).test);
    expect(fade([1, 0, 0], 0.5)).toEqual([1, 0.5, 0.25]);
    const data = dots('xor');
    let net = makeNet(8);
    for (let i = 0; i < 3000; i++) net = trainStep(net, data, 0.5);
    expect(data.filter((d) => runNet(net, d.x, d.y).out > 0.5 === (d.side === 1))).toHaveLength(
      120,
    );
  });
});
