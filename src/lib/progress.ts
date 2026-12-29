export interface Progress {
  schemaVersion: 1;
  read: string[];
  bookmarks: string[];
  /** Manual paper marks and latest prediction, separate from article progress. */
  paperBookmarks?: string[];
  paperRead?: string[];
  paperChecks?: Record<string, boolean>;
  /** Separate namespace from article IDs. Absent in earlier version 1 exports. */
  lessonBookmarks?: string[];
  quizzes: Record<string, boolean>;
  projects: Record<string, boolean>;
  /** Latest executed test suite by workshop task. Reading a solution never sets it. */
  repairs?: Record<string, boolean>;
  /** Latest answer for each study checkpoint. */
  checkpoints?: Record<string, boolean>;
  /** Latest submitted result at each reading path stop, independent of articles. */
  pathChecks?: Record<string, boolean>;
  /** Latest learner output on course challenges. Trying a provided answer is separate. */
  outputs?: Record<string, boolean>;
  /** Plain text shared by the two translations. Keys are validated section/id pairs. */
  notes?: Record<string, string>;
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
export const maxNoteLength = 4000;
export const maxNotebookBytes = 640 * 1024;
export const exportLimit = 1024 * 1024;
const encodedSize = (v: unknown) => new TextEncoder().encode(JSON.stringify(v, null, 2)).byteLength;
export function parseNotes(x: unknown): Record<string, string> {
  if (!x || typeof x !== 'object' || Array.isArray(x)) throw Error('Invalid notebook');
  const pairs = Object.entries(x);
  if (
    pairs.length > 2000 ||
    pairs.some(
      ([key, note]) =>
        !/^(wiki|learn|papers|projects|labs|explainers)\/[a-z0-9][a-z0-9-]{0,100}$/.test(key) ||
        typeof note !== 'string' ||
        !note.trim() ||
        note.length > maxNoteLength,
    ) ||
    encodedSize(x) > maxNotebookBytes
  )
    throw Error('Invalid note');
  return Object.fromEntries(pairs) as Record<string, string>;
}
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
    ...(v.lessonBookmarks === undefined ? {} : { lessonBookmarks: ids(v.lessonBookmarks) }),
    ...(v.paperBookmarks === undefined ? {} : { paperBookmarks: ids(v.paperBookmarks) }),
    ...(v.paperRead === undefined ? {} : { paperRead: ids(v.paperRead) }),
    ...(v.paperChecks === undefined ? {} : { paperChecks: flags(v.paperChecks) }),
    quizzes: flags(v.quizzes),
    projects: flags(v.projects),
    ...(v.checkpoints === undefined ? {} : { checkpoints: flags(v.checkpoints) }),
    ...(v.pathChecks === undefined ? {} : { pathChecks: flags(v.pathChecks) }),
    ...(v.outputs === undefined ? {} : { outputs: flags(v.outputs) }),
    ...(v.notes === undefined ? {} : { notes: parseNotes(v.notes) }),
    ...(v.repairs === undefined ? {} : { repairs: flags(v.repairs) }),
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
    const checked = parseProgress(p);
    if (encodedSize(checked) > exportLimit) return false;
    localStorage.setItem(progressKey, JSON.stringify(checked));
    window.dispatchEvent(new Event('aiwiki:progress'));
    return true;
  } catch {
    return false;
  }
}
/** Keep the current value in another tab if the editor started from older text. */
export function writeNote(id: string, body: string, previous: string) {
  const p = loadProgress();
  const notes = { ...p.notes };
  const current = notes[id] ?? '';
  if (current !== previous && current !== body) return 'conflict';
  if (body.trim()) notes[id] = body;
  else delete notes[id];
  if (Object.keys(notes).length) p.notes = notes;
  else delete p.notes;
  try {
    parseNotes(notes);
  } catch {
    return 'full';
  }
  return saveProgress(p) ? 'saved' : 'failed';
}

export function toggleProgress(field: 'read' | 'bookmarks', id: string) {
  const p = loadProgress();
  p[field] = p[field].includes(id) ? p[field].filter((x) => x !== id) : [...p[field], id];
  return { progress: p, saved: saveProgress(p) };
}

export function bookmarkLesson(id: string) {
  const p = loadProgress();
  const existing = p.lessonBookmarks ?? [];
  p.lessonBookmarks = existing.includes(id) ? existing.filter((x) => x !== id) : [...existing, id];
  return saveProgress(p);
}

export function recordPaperCheck(id: string, right: boolean) {
  const progress = loadProgress();
  progress.paperChecks = { ...progress.paperChecks, [id]: right };
  return saveProgress(progress);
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
