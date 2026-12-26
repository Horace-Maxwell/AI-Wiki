/** Build-time only. A static chapter file keeps lesson and prerequisite lookups
 * local and small. A failed request leaves the SSR index usable. */
import { lessonOrder } from '../data/lessons';
import { topics, topicById } from './catalogue';
import { plainWords } from './plain-words';
import type { Locale } from './types';

export type TopicSketch = {
  example: string;
  why: string;
  lesson?: { id: string; title: string };
  before: [string, string][];
};
export function atlasVolume(volume: string, locale: Locale) {
  const entries: Record<string, TopicSketch> = {};
  for (const t of topics.filter((t) => t.volume === volume)) {
    const entry = plainWords[t.id];
    if (!entry) throw Error('Missing example for ' + t.id);
    const example = entry[locale];
    const lesson = lessonOrder.find((o) => o.lesson.id === entry.lesson)?.lesson;
    if (entry.lesson && !lesson) throw Error('Unknown lesson for ' + t.id);
    entries[t.id] = {
      example: example.like,
      why: example.why,
      ...(lesson ? { lesson: { id: lesson.id, title: lesson.title[locale] } } : {}),
      before: t.prerequisites.map((id) => [id, topicById.get(id)!.title[locale]]),
    };
  }
  return entries;
}
