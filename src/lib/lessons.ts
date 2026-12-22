import { getCollection } from 'astro:content';
import { lessonOrder } from '../data/lessons';

/**
 * Rough reading and doing time: English words at 170 a minute, two minutes for every part the
 * reader operates or code cell they run, and one for each question. Both languages show the same time.
 */
export async function lessonMinutes() {
  const bodies = new Map(
    (await getCollection('lessons'))
      .filter((l) => l.id.startsWith('en/'))
      .map((l) => [l.id.slice(3), l.body ?? '']),
  );
  return new Map(
    lessonOrder.map(({ lesson }) => {
      const body = (bodies.get(lesson.id) ?? '').replace(/^import .*$/gm, '');
      const parts = body.match(/<[A-Z][A-Za-z]*/g) ?? [];
      const questions = parts.filter((p) => p === '<Quiz').length;
      const prose = body.replace(/<[A-Z][A-Za-z]*[\s\S]*?\/>/g, ' ');
      const words = prose.split(/\s+/).length;
      const minutes = words / 170 + (parts.length - questions) * 2 + questions;
      return [lesson.id, Math.max(5, Math.round(minutes))] as const;
    }),
  );
}
