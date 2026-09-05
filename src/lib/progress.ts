export interface Progress {
  schemaVersion: 1;
  read: string[];
  bookmarks: string[];
  quizzes: Record<string, boolean>;
  projects: Record<string, boolean>;
}
export const progressKey = 'aiwiki.learning.v1';
export const emptyProgress = (): Progress => ({
  schemaVersion: 1,
  read: [],
  bookmarks: [],
  quizzes: {},
  projects: {},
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
  return {
    schemaVersion: 1,
    read: ids(v.read),
    bookmarks: ids(v.bookmarks),
    quizzes: flags(v.quizzes),
    projects: flags(v.projects),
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
