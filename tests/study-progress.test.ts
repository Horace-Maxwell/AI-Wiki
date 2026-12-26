import { describe, it, expect } from 'vitest';
import { emptyProgress } from '../src/lib/progress';
import {
  reviewQueue,
  recommend,
  nextLesson,
  initialShelf,
  shelves,
  libraryTitles,
  searchShelf,
  sameRecord,
  whichShelf,
  type EntryMap,
} from '../src/lib/study-progress';

describe('personal study plan', () => {
  const articles: EntryMap = {
    aa: ['Red banana', '红香蕉', 'math', 0, 12],
    bb: ['Blue pear', '蓝梨', 'math', 1, 12],
  };
  const titles = libraryTitles(articles, {
    'learn/aa': 'First lesson',
    'papers/apple': 'About apples',
  });
  const p = {
    ...emptyProgress(),
    read: ['aa', 'bb'],
    bookmarks: ['aa'],
    lessonBookmarks: ['aa'],
    notes: { 'learn/aa': 'My RED future', 'papers/apple': 'time Δt' },
  };
  it('keeps identical slugs in separate collections', () => {
    const { saved, read, notes } = shelves(p, titles);
    expect(saved).toEqual(['learn/aa', 'wiki/aa']);
    expect(read).toEqual(['wiki/bb', 'wiki/aa']);
    expect(notes).toEqual(['papers/apple', 'learn/aa']);
    expect(searchShelf(saved, 'AA  rEd', p, titles, articles)).toEqual(saved);
    expect(searchShelf(notes, 'Δt apple', p, titles, articles)).toEqual(['papers/apple']);
    expect(searchShelf(saved, '香蕉', p, titles, articles)).toEqual(['wiki/aa']);
  });
  it('decides where to start without manufacturing notes, marks or dates', () => {
    expect(initialShelf(emptyProgress())).toBe('saved');
    expect(initialShelf(p)).toBe('saved');
    expect(initialShelf({ ...emptyProgress(), notes: p.notes })).toBe('notes');
    expect(initialShelf({ ...emptyProgress(), read: ['aa'] })).toBe('read');
    expect(whichShelf('#read')).toBe('read');
    expect(whichShelf('#saved-lessons')).toBe('saved');
    expect(whichShelf('#__proto__')).toBeUndefined();
  });
  it('follows the last finished lesson and wraps to fill gaps', () => {
    const ids = ['a', 'b', 'c'];
    expect(nextLesson(ids, [])).toBe('a');
    expect(nextLesson(ids, ['b'])).toBe('c');
    expect(nextLesson(ids, ['a', 'c'])).toBe('b');
    expect(nextLesson(ids, ['a', 'b', 'c'])).toBeUndefined();
    expect(nextLesson(ids, ['b', 'invalid'])).toBe('a');
  });
  it('prioritizes false results before untried work and ignores unrelated marks', () => {
    const ids = ['a', 'b', 'c'];
    expect(recommend(ids, { b: true, c: false, other: true })).toEqual({
      retry: true,
      next: 'c',
      n: 1,
      size: 3,
    });
    expect(recommend(ids, { b: true, c: true }).next).toBe('a');
    expect(recommend(ids, { a: true, b: true, c: true }).next).toBeUndefined();
  });
  it('includes unasked and overdue questions only from finished lessons', () => {
    const questions = [
      { key: 'a-1', lesson: 'a' },
      { key: 'a-2', lesson: 'a' },
      { key: 'b-1', lesson: 'b' },
    ];
    const record = { lessons: ['a'], practice: { 'a-2': [3, 59] as [number, number] } };
    expect(reviewQueue(questions, record, 58)).toEqual(questions.slice(0, 1));
    expect(reviewQueue(questions, record, 59)).toEqual(questions.slice(0, 2));
    expect(reviewQueue(questions, { lessons: [], practice: {} }, 61)).toEqual([]);
  });
  it('does not undo over a different note or a changed practice result', () => {
    expect(sameRecord(p, structuredClone(p))).toBe(true);
    expect(sameRecord(p, { ...p, notes: {} })).toBe(false);
    expect(sameRecord(p, { ...p, repairs: { dot: false } })).toBe(false);
  });
});
