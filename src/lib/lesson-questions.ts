import { getCollection } from 'astro:content';
import { lessonOrder } from '../data/lessons';
import type { Locale } from './types';

export interface Question {
  /** Lesson id and the question's place in it, the same in both languages. */
  key: string;
  lesson: string;
  question: string;
  options: { text: string; why: string; right?: boolean }[];
}

/** The questions already written into the lessons, in course order. */
export async function lessonQuestions(locale: Locale): Promise<Question[]> {
  const bodies = new Map((await getCollection('lessons')).map((l) => [l.id, l.body ?? '']));
  return lessonOrder.flatMap(({ lesson }) => {
    const body = bodies.get(`${locale}/${lesson.id}`) ?? '';
    return [
      ...body.matchAll(
        /<Quiz\b[^>]*?question=("[^"]*"|'[^']*'|\{`[^`]*`\}|\{'[^']*'\})\s*options=\{(\[[\s\S]*?\n\])\}\s*\/>/g,
      ),
    ].map(([, question, options], i) => ({
      key: `${lesson.id}-${i + 1}`,
      lesson: lesson.id,
      question: question!.replace(/^\{?["'`]|["'`]\}?$/g, ''),
      // Our own lesson source, read while the site is built.
      options: new Function(`return ${options}`)() as Question['options'],
    }));
  });
}
