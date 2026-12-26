import { afterEach, beforeEach, describe, it, expect, vi } from 'vitest';
import {
  emptyProgress,
  finishLesson,
  loadProgress,
  parseProgress,
  recordPractice,
  writeNote,
  maxNoteLength,
  today,
} from '../src/lib/progress';
describe('learning imports', () => {
  it('deduplicates IDs', () =>
    expect(
      parseProgress({ ...emptyProgress(), read: ['transformer', 'transformer'] }).read,
    ).toEqual(['transformer']));
  it('rejects future versions without discarding data', () =>
    expect(() => parseProgress({ ...emptyProgress(), schemaVersion: 2 })).toThrow());
  it('rejects malformed flags and unsafe IDs', () => {
    expect(() => parseProgress({ ...emptyProgress(), quizzes: { constructor: 'yes' } })).toThrow();
    expect(() => parseProgress({ ...emptyProgress(), read: ['<script>'] })).toThrow();
  });
  it('reads records saved before lessons and practice existed', () => {
    const { lessons: _l, practice: _p, ...old } = { ...emptyProgress(), read: ['softmax'] };
    expect(parseProgress(old)).toEqual({ ...emptyProgress(), read: ['softmax'] });
  });
  it('keeps lessons and practice, and rejects malformed ones', () => {
    const kept = {
      ...emptyProgress(),
      lessons: ['vectors'],
      practice: { 'vectors-1': [2, 20000] },
    };
    expect(parseProgress(kept)).toEqual(kept);
    for (const practice of [
      [],
      { q: 3 },
      { q: [1] },
      { q: [1, -2] },
      { q: [1.5, 2] },
      { '<b>': [1, 2] },
    ])
      expect(() => parseProgress({ ...emptyProgress(), practice })).toThrow();
    expect(() => parseProgress({ ...emptyProgress(), lessons: ['../x'] })).toThrow();
  });
});

describe('lessons and practice', () => {
  const store = new Map<string, string>();
  beforeEach(() => {
    store.clear();
    vi.stubGlobal('localStorage', {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => void store.set(k, v),
    });
    vi.stubGlobal('window', new EventTarget());
  });
  afterEach(() => vi.unstubAllGlobals());

  it('keeps notes separate from activity and detects stale tab edits', () => {
    expect(writeNote('learn/vectors', '一条笔记\n<script>', '')).toBe('saved');
    expect(writeNote('wiki/vectors', 'other', '')).toBe('saved');
    expect(writeNote('learn/vectors', 'lost', '')).toBe('conflict');
    expect(loadProgress().notes).toEqual({
      'learn/vectors': '一条笔记\n<script>',
      'wiki/vectors': 'other',
    });
    expect(loadProgress().read).toHaveLength(0);
    expect(writeNote('wiki/vectors', '   ', 'other')).toBe('saved');
    expect(writeNote('learn/vectors', '', '一条笔记\n<script>')).toBe('saved');
    expect(loadProgress()).toEqual(emptyProgress());
  });
  it('rejects unknown notebook shapes and oversize notes', () => {
    for (const notes of [
      [],
      null,
      { 'wiki/abc': 3 },
      { '../abc': 'x' },
      { 'projects/abc': '   ' },
      { 'learn/loops': 'a'.repeat(maxNoteLength + 1) },
      Object.fromEntries(
        Array.from({ length: 80 }, (_, i) => ['papers/article-' + i, '词'.repeat(3000)]),
      ),
    ]) {
      expect(() => parseProgress({ ...emptyProgress(), notes })).toThrow();
    }
  });
  it('moves a lesson finished again to the end, and can take it back', () => {
    for (const id of ['a', 'b', 'a']) finishLesson(id);
    expect(loadProgress().lessons).toEqual(['b', 'a']);
    finishLesson('b', false);
    expect(loadProgress().lessons).toEqual(['a']);
  });
  it('asks later after each right answer, and again today after a wrong one', () => {
    const wait = () => loadProgress().practice.q![1] - today();
    const seen = Array.from({ length: 8 }, () => (recordPractice('q', true), wait()));
    expect(seen).toEqual([1, 3, 7, 16, 35, 80, 80, 80]);
    recordPractice('q', false);
    expect(loadProgress().practice.q![0]).toBe(0);
    expect(wait()).toBe(0);
  });
});
