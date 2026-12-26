import { describe, expect, it } from 'vitest';
import { volumeDemo, paperActivities } from '../src/lib/study-links';
import { topicById } from '../src/lib/catalogue';
import { volumes } from '../src/data/volumes';
import { projects } from '../src/lib/projects';
import { stages, stageById } from '../src/data/study';
import { watch } from '../src/data/watch';
import { repairs } from '../src/data/repairs';
import { lessonOrder } from '../src/data/lessons';
import { miniQuestions, areas } from '../src/data/experiments';
import { labs } from '../src/data/labs';
import { explainers } from '../src/data/explainers';
import data from '../src/data/papers.json';
import type { PaperGuide } from '../src/lib/types';
import {
  cut,
  smoothed,
  suppress,
  velocity,
  smallNetwork,
  walkSlope,
} from '../src/lib/question-math';
const lessons = lessonOrder.map((l) => l.lesson.id);
const groups: Record<string, string[]> = {
  wiki: [...topicById.keys()],
  explainers: explainers.map((x) => x.id),
  labs: labs.map((x) => x.id),
  projects: projects.map((x) => x.id),
  learn: lessons,
  papers: data.map((x) => x.id),
};
const validate = (path: string) => {
  const [kind, id] = path.split('/');
  expect(groups[kind!]!, path).toContain(id);
};
describe('guided route', () => {
  it('covers each volume and shows four choices per subject', () => {
    expect([...volumeDemo.keys()].sort()).toEqual(volumes.map((v) => v.id).sort());
    areas.forEach((_, i) => expect(miniQuestions.filter((q) => q.area === i)).toHaveLength(4));
    miniQuestions.forEach((q) => validate(q.destination));
  });
  it('offers all lessons, questions, code repairs and projects through the 12 stages', () => {
    expect(stages.length).toBe(12);
    expect(stageById.size).toBe(stages.length);
    expect([...new Set(stages.flatMap((s) => s.lessons))].sort()).toEqual(lessons.slice().sort());
    expect(stages.flatMap((s) => s.experiments).sort()).toEqual(
      miniQuestions.map((q) => q.id).sort(),
    );
    expect(stages.flatMap((s) => (s.repair ? [s.repair] : [])).sort()).toEqual(
      repairs.map((r) => r.id).sort(),
    );
    expect(stages.map((s) => s.project).sort()).toEqual(groups.projects!.slice().sort());
    for (const s of stages) {
      validate(s.action);
      expect(groups.papers).toContain(s.paper);
      expect(watch.some((v) => v.stage === s.id)).toBe(true);
      for (const key of ['en', 'zh'] as const) {
        expect(s.check.answers[s.check.correct]![key]).toBeTruthy();
        expect(s.check.why[key]).toBeTruthy();
      }
    }
  });
  it('offers a matching practice route on every paper, with a verified link shape for every video', () => {
    for (const v of watch) {
      expect(v.id).toMatch(/^[\w-]{11}$/);
      expect(lessons).toContain(v.lesson);
      expect(stageById.has(v.stage)).toBe(true);
    }
    expect(new Set(watch.map((v) => v.id)).size).toBe(watch.length);
    for (const p of data as unknown as PaperGuide[]) {
      expect(paperActivities(p).stage, p.id).toBeDefined();
    }
  });
  it('handles a strict NMS threshold, unseen events and boundary classifications', () => {
    expect(suppress(4)).toEqual({ intersection: 64, union: 128, iou: 0.5, suppressed: false });
    expect(suppress(0).suppressed).toBe(true);
    expect(suppress(12).iou).toBe(0);
    expect(smoothed(0)).toEqual([0.625, 0.375, 0]);
    expect(smoothed(1)[2]).toBeCloseTo(1 / 11);
    expect(cut(1)).toMatchObject({ hits: 5, falseAlarm: 4, recall: 1 });
    expect(cut(9)).toMatchObject({ hits: 1, missed: 4, precision: 1 });
    expect(velocity(0).speeds).toEqual(velocity(0).gradients);
    expect(velocity(1).speeds.at(-1)).toBe(0);
  });
  it('verifies examples used by the calculus checkpoints independently', () => {
    expect(walkSlope(1, 2)).toEqual([-1, 1, -1]);
    const { gradient, loss } = smallNetwork(0.8);
    expect(gradient).toBeLessThan(0);
    expect(smallNetwork(0.85).loss).toBeLessThan(loss);
    expect(gradient).toBeCloseTo(
      (smallNetwork(0.80001).loss - smallNetwork(0.79999).loss) / 0.00002,
      8,
    );
    expect(smallNetwork(-0.2).gradient).toBe(0);
  });
});
