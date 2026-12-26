import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { lessonOrder } from '../src/data/lessons';
import { lessonPrompts } from '../src/data/lesson-prompts';
import { activityNames } from '../src/data/activity-names';
import { emptyProgress, parseProgress } from '../src/lib/progress';
import { trainingTrace } from '../src/lib/training-trace';
import { standFit, standPython } from '../src/lib/stand-fit';
import { pythonSpans } from '../src/lib/python-highlight';
import { maskFrame, causalExample } from '../src/lib/causal-example';
import { MiniTransformer } from '../src/lib/mini-transformer';
import { homePrediction } from '../src/lib/home-prediction';
const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));

describe('learn by predicting', () => {
  it('has a distinct bilingual worked answer for each lesson and labels every activity', () => {
    expect(Object.keys(lessonPrompts).sort()).toEqual(
      lessonOrder.map((row) => row.lesson.id).sort(),
    );
    const questions = new Set<string>(),
      activities = new Set<string>();
    for (const {
      lesson: { id },
    } of lessonOrder) {
      const p = lessonPrompts[id]!;
      const values = (l: 'en' | 'zh') =>
        new Set(
          ((p.tryIt[l] + p.answer[l]).match(/\d+(?:,\d{3})*(?:\.\d+)?/g) ?? []).map((k) =>
            Number(k.replaceAll(',', '')),
          ),
        );
      expect(values('en'), id).toEqual(values('zh'));
      for (const l of ['en', 'zh'] as const) {
        questions.add(p.question[l]);
        expect(p.answer[l].length).toBeGreaterThan(16);
        expect(p.tryIt[l].length).toBeGreaterThan(7);
        expect(p.title[l]).not.toBe('');
        const text = readFileSync(`src/content/lessons/${l}/${id}.mdx`, 'utf8');
        for (const m of text.matchAll(/^<(?!Quiz|PythonCell)([A-Z]\w+) client:load/gm)) {
          activities.add(m[1]);
          expect(activityNames[m[1]]).toHaveLength(2);
        }
      }
    }
    expect(questions.size).toBe(90);
    expect([...activities].sort()).toEqual(Object.keys(activityNames).sort());
  });
  it('keeps lesson bookmarks separate and accepts older exports', () => {
    const old = emptyProgress();
    expect(parseProgress(old)).toEqual(old);
    expect(parseProgress({ ...old, lessonBookmarks: ['backprop', 'backprop'] })).toEqual({
      ...old,
      lessonBookmarks: ['backprop'],
    });
    expect(() => parseProgress({ ...old, lessonBookmarks: ['<img>'] })).toThrow();
  });
  it('preserves exact source text through highlighting', () => {
    for (const s of [
      "print('a<b')\n  # 无损\n",
      'def test(x):\n\treturn f"price {x}"',
      "s='''a\\n'\nb'''\n",
      'x = 4.4e10\n'.repeat(2200),
      '',
    ])
      expect(
        pythonSpans(s)
          .map(([, v]) => v)
          .join(''),
      ).toBe(s);
  });
  it('matches sales predictions against the displayed Python', () => {
    for (const [w, b] of [
      [2.6, 3],
      [0, 0],
      [3.6, 12],
      [3, 0],
    ]) {
      const run = execFileSync('python3', ['-c', standPython(w, b)], { encoding: 'utf8' });
      const { predicted, mse, r2 } = standFit(w, b);
      const values = run.match(/(?:= |→ )-?\d+(?:\.\d+)?/g)!.map((v) => Number(v.slice(2)));
      for (const [i, n] of [mse, r2, predicted(28)].entries())
        expect(Math.abs(values[i] - n)).toBeLessThanOrEqual([0.0051, 0.00051, 0.051][i]);
    }
  });
  it('renders the miniature model’s actual attention in every plane', () => {
    const file = readFileSync('public/models/mini/weights.bin');
    const model = new MiniTransformer(
      json('public/models/mini/model.json'),
      file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength) as ArrayBuffer,
    );
    const ids = model.encode('the cat sat on the mat and the cat sat on the mat');
    const result = homePrediction(model, ids)!;
    expect(result.layers).toHaveLength(3);
    const full = model.run(ids);
    result.layers.forEach((heads, i) => {
      expect(heads).toHaveLength(4);
      heads.forEach((rows, h) =>
        rows.forEach((row, r) =>
          row.forEach((v, c) => {
            expect(v).toBeCloseTo(
              full.layers[i].heads[h].weights.at(r - rows.length)!.at(c - row.length)!,
              5,
            );
          }),
        ),
      );
    });
  });
  it('checks all mask-slider settings and the original causal-mask scene', () => {
    const scene = json('public/anim/transformer/causal-mask-blocks-future-leak.json');
    for (const i of [1, 2, 3, 4, 5]) {
      const m = maskFrame(i);
      expect(m.mix.reduce((a, b) => a + b, 0)).toBeCloseTo(1, 13);
      const step = scene.steps[i].set;
      if (step.out) expect(step.out.text.en.endsWith(m.out[0].toFixed(2))).toBe(true);
      if (step['pc-0'])
        m.mix.forEach((v, j) => expect(step['pc-' + j].text).toEqual(Math.round(v * 100) + '%'));
    }
    for (let x = -4; x <= 8; x += 0.25) {
      const raw = causalExample(x, -3, false);
      const total = Math.exp(Math.SQRT1_2) + 1 + Math.exp(x / Math.SQRT2);
      expect(raw.out[0]).toBeCloseTo(
        (Math.exp(Math.SQRT1_2) + x * Math.exp(x / Math.SQRT2)) / total,
        12,
      );
      expect(causalExample(x, 1, true).out).toEqual([1, 0]);
      expect(causalExample(x, -3, true).out).toEqual([1, 0]);
    }
  });
  it('replays snapshots and never fits on validation points', () => {
    for (const [hidden, fit, check] of [
      [1, 71, 58],
      [8, 120, 115],
    ]) {
      const trace = trainingTrace('xor', hidden);
      expect(trace.fit).not.toEqual(trace.check);
      const first = trace.advance(trace.start, 1);
      const finish = trace.advance(trace.advance(first, 1999), 1500);
      expect(finish.epoch).toBe(3000);
      expect([finish.fit.correct, finish.check.correct]).toEqual([fit, check]);
      expect(trace.advance(trace.start, 1)).toEqual(first);
      trace.check.forEach((p) => (p.side = p.side ? 0 : 1));
      const other = trace.advance(trace.start, 3000);
      expect(other.net).toEqual(finish.net);
      expect(other.check.correct).toBe(120 - check);
      expect(trace.advance(other, 10)).toEqual(other);
    }
  });
});
