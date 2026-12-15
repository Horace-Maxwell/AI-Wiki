import { describe, expect, it } from 'vitest';
import courses from '../src/data/courses.json';
import { explainers } from '../src/data/explainers';
import { lessonOrder } from '../src/data/lessons';
import { topicById } from '../src/lib/catalogue';

describe('courses and explainers', () => {
  it('has unique ids and secure links', () => {
    expect(new Set(courses.map((c) => c.id)).size).toBe(courses.length);
    for (const c of courses)
      for (const url of [c.url, c.videosUrl])
        if (url) expect(new URL(url).protocol, c.id).toBe('https:');
  });
  it('is complete in both languages', () => {
    for (const c of courses)
      for (const text of [c.summary.en, c.summary.zh, c.prereq.en, c.prereq.zh, c.title, c.term])
        expect(text.trim(), c.id).not.toBe('');
  });
  it('links only to known topics', () => {
    for (const id of [...courses, ...explainers].flatMap((x) => x.topics))
      expect(topicById.has(id), id).toBe(true);
  });
  it('links explainers only to known lessons', () => {
    const known = new Set(lessonOrder.map((o) => o.lesson.id));
    for (const id of explainers.flatMap((e) => e.lessons)) expect(known.has(id), id).toBe(true);
  });
});
