import type { Progress } from './progress';
import { today } from './progress';

/** Move forward from the last completed lesson. After the end, visit
 * earlier gaps. All course entry points should use the same rule. */
export function nextLesson(ids: readonly string[], finished: string[]) {
  const done = new Set(finished);
  const after = ids.indexOf(finished.at(-1) ?? '') + 1;
  return [...ids.slice(after), ...ids.slice(0, after)].find((id) => !done.has(id));
}
export function reviewQueue<T extends { key: string; lesson: string }>(
  questions: readonly T[],
  p: Pick<Progress, 'lessons' | 'practice'>,
  day = today(),
) {
  const done = new Set(p.lessons);
  return questions.filter((q) => done.has(q.lesson) && (p.practice[q.key]?.[1] ?? 0) <= day);
}
export function recommend(ids: readonly string[], results: Record<string, boolean> = {}) {
  const retry = ids.find((id) => results[id] === false);
  const next = retry ?? ids.find((id) => results[id] !== true);
  return {
    retry: retry !== undefined,
    next,
    n: ids.filter((id) => results[id] === true).length,
    size: ids.length,
  };
}
export function sameRecord(a: Progress, b: Progress) {
  return JSON.stringify(a) === JSON.stringify(b);
}
export type Shelf = 'saved' | 'notes' | 'read';
export const whichShelf = (hash: string): Shelf | undefined =>
  hash === '#notes'
    ? 'notes'
    : hash === '#read'
      ? 'read'
      : hash === '#saved-lessons' || hash === '#saved'
        ? 'saved'
        : undefined;
export function initialShelf(p: Progress): Shelf {
  if (p.bookmarks.length || p.lessonBookmarks?.length || p.paperBookmarks?.length) return 'saved';
  if (Object.keys(p.notes ?? {}).length) return 'notes';
  return p.read.length || p.paperRead?.length ? 'read' : 'saved';
}

export type BookEntry = [
  title: string,
  other: string,
  volume: string,
  index: number,
  length: number,
];
export type EntryMap = Record<string, BookEntry>;
export function libraryTitles(entries: EntryMap, otherTitles: Record<string, string>) {
  return {
    ...otherTitles,
    ...Object.fromEntries(Object.entries(entries).map(([k, [title]]) => ['wiki/' + k, title])),
  };
}
export function shelves(p: Progress, titles: Record<string, string>) {
  const known = (id: string) => Object.hasOwn(titles, id);
  return {
    saved: [
      ...(p.lessonBookmarks ?? []).map((id) => 'learn/' + id).reverse(),
      ...(p.paperBookmarks ?? []).map((id) => 'papers/' + id).reverse(),
      ...p.bookmarks.map((id) => 'wiki/' + id).reverse(),
    ].filter(known),
    notes: Object.keys(p.notes ?? {})
      .filter(known)
      .reverse(),
    read: [
      ...(p.paperRead ?? []).map((id) => 'papers/' + id).reverse(),
      ...p.read.map((id) => 'wiki/' + id).reverse(),
    ].filter(known),
  };
}
export function searchShelf(
  ids: string[],
  query: string,
  p: Progress,
  titles: Record<string, string>,
  articles: EntryMap,
) {
  const words = query.trim().toLocaleLowerCase().split(/\s+/);
  if (!query.trim()) return ids;
  return ids.filter((key) => {
    const title = titles[key];
    const other = key.startsWith('wiki/') ? articles[key.slice(5)]?.[1] : '';
    const text = [key, title, other, p.notes?.[key]].join(' ').toLocaleLowerCase();
    return words.every((w) => text.includes(w));
  });
}
