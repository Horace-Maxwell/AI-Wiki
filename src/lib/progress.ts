export interface Progress {
  schemaVersion: 1;
  read: string[];
  bookmarks: string[];
  quizzes: Record<string, boolean>;
  projects: Record<string, boolean>;
  /** Finished lessons of the from-zero course. */
  lessons: string[];
  /** Practice questions met: how many times in a row right, and the day (since 1970) to ask again. */
  practice: Record<string, [streak: number, day: number]>;
}
export const progressKey = 'aiwiki.learning.v1';
export const emptyProgress = (): Progress => ({
  schemaVersion: 1,
  read: [],
  bookmarks: [],
  quizzes: {},
  projects: {},
  lessons: [],
  practice: {},
});
const safeId = (v: unknown): v is string =>
  typeof v === 'string' && /^[a-z0-9][a-z0-9-]{0,100}$/.test(v);
export function parseProgress(value: unknown): Progress {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw Error('Invalid progress document');
  const v = value as Record<string, unknown>;
  if (v.schemaVersion !== 1) throw Error('Unsupported schema version');
  const ids = (x: unknown) => {
    if (!Array.isArray(x) || x.length > 10000 || !x.every(safeId)) throw Error('Invalid topic IDs');
    return [...new Set(x)];
  };
  const flags = (x: unknown) => {
    if (!x || typeof x !== 'object' || Array.isArray(x)) throw Error('Invalid progress flags');
    const entries = Object.entries(x);
    if (entries.length > 10000 || entries.some(([k, v]) => !safeId(k) || typeof v !== 'boolean'))
      throw Error('Invalid flags');
    return Object.fromEntries(entries) as Record<string, boolean>;
  };
  const days = (x: unknown) => {
    if (!x || typeof x !== 'object' || Array.isArray(x)) throw Error('Invalid practice record');
    const entries = Object.entries(x);
    const whole = (n: unknown) => Number.isInteger(n) && (n as number) >= 0 && (n as number) < 1e6;
    if (
      entries.length > 10000 ||
      entries.some(([k, v]) => !safeId(k) || !Array.isArray(v) || v.length !== 2 || !v.every(whole))
    )
      throw Error('Invalid practice record');
    return Object.fromEntries(entries) as Progress['practice'];
  };
  return {
    schemaVersion: 1,
    read: ids(v.read),
    bookmarks: ids(v.bookmarks),
    quizzes: flags(v.quizzes),
    projects: flags(v.projects),
    // Records saved before the course existed have no lessons.
    lessons: ids(v.lessons ?? []),
    practice: days(v.practice ?? {}),
  };
}
export function loadProgress(): Progress {
  try {
    return parseProgress(JSON.parse(localStorage.getItem(progressKey) ?? 'null'));
  } catch {
    return emptyProgress();
  }
}
export function saveProgress(p: Progress): boolean {
  try {
    localStorage.setItem(progressKey, JSON.stringify(parseProgress(p)));
    window.dispatchEvent(new Event('aiwiki:progress'));
    return true;
  } catch {
    return false;
  }
}
export function toggleProgress(field: 'read' | 'bookmarks', id: string) {
  const p = loadProgress();
  p[field] = p[field].includes(id) ? p[field].filter((x) => x !== id) : [...p[field], id];
  return { progress: p, saved: saveProgress(p) };
}

export function finishLesson(id: string, done = true) {
  const p = loadProgress();
  p.lessons = [...p.lessons.filter((x) => x !== id), ...(done ? [id] : [])];
  return saveProgress(p);
}

export const today = () => Math.floor(Date.now() / 86_400_000);
/** Days until a question comes back, by how many times in a row it was right. */
const waits = [0, 1, 3, 7, 16, 35, 80];
export function recordPractice(key: string, right: boolean) {
  const p = loadProgress();
  const streak = right ? Math.min((p.practice[key]?.[0] ?? 0) + 1, waits.length - 1) : 0;
  p.practice[key] = [streak, today() + waits[streak]!];
  return saveProgress(p);
}
