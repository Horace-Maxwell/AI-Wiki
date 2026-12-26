import {
  byWords,
  cosine,
  cut,
  embed,
  fuse,
  ranking,
  SOFTEN,
  type Known,
  type Embedded,
  type Setup,
} from './retrieve-lab';
export const modes = ['words', 'meaning', 'both'] as const;
export type How = (typeof modes)[number];
export function retrieve(known: Known, question: string, pieces: string[], muted: string[]) {
  const tokens = cut(known, question);
  const asked = tokens.filter((w) => !muted.includes(w));
  const words = pieces.map((p) => cut(known, p));
  const q = embed(known, asked);
  const each = words.map((w) => embed(known, w));
  const bm = byWords(asked, words);
  const close = each.map((e) => cosine(q, e));
  const ranks = { words: ranking(bm.map((b) => b.score)), meaning: ranking(close) };
  const joint = fuse(pieces.length, [ranks.words, ranks.meaning]);
  return {
    asked,
    tokens,
    q,
    words,
    each,
    bm,
    close,
    ranks: { ...ranks, both: ranking(joint) },
    joint,
  };
}
export type Result = ReturnType<typeof retrieve>;
export function coordinateAdds(a: Embedded, b: Embedded) {
  return Array.from(a.v, (x, j) => {
    const q = a.length ? x / a.length : 0,
      d = b.length ? b.v[j]! / b.length : 0;
    return { q, d, term: q * d };
  });
}
export function combined(i: number, result: Result) {
  const score = (ranking: number[]) =>
    ranking.includes(i) ? 1 / (SOFTEN + ranking.indexOf(i) + 1) : 0;
  return { words: score(result.ranks.words), meaning: score(result.ranks.meaning) };
}
export const include = (order: number[], excluded: number[], take: number) =>
  order.filter((i) => !excluded.includes(i)).slice(0, take);
export function makePrompt(
  rules: string,
  source: string,
  ask: string,
  question: string,
  pass: number[],
  pieces: string[],
) {
  return [
    rules,
    ...pass.map((i, n) => `[${source} ${n + 1}] ${pieces[i]}`),
    `${ask}: ${question}`,
  ].join('\n\n');
}
export interface RetrievalSession {
  locale: 'en' | 'zh';
  text: string;
  question: string;
  size: number;
  overlap: number;
  take: number;
  how: How;
  chosen?: number;
  phase: number;
  muted: string[];
  excluded: number[];
  setup: Setup;
  answers: boolean[];
  coordinate: number;
  focusWord?: string;
  inspect: number;
}
export function validRetrieval(raw: unknown): raw is RetrievalSession {
  const s = raw as RetrievalSession;
  const num = (x: number, a: number, b: number) => Number.isFinite(x) && x >= a && x <= b;
  const whole = (x: number, a: number, b: number) => Number.isInteger(x) && num(x, a, b);
  const string = (v: string, n: number) => typeof v === 'string' && v.length <= n;
  if (!s || !s.setup || !s.setup.shop || !s.setup.tools) return false;
  const v = s.setup;
  return (
    (s.locale === 'en' || s.locale === 'zh') &&
    string(s.text, 6000) &&
    string(s.question, 200) &&
    whole(s.size, 1, 5) &&
    whole(s.overlap, 0, s.size - 1) &&
    whole(s.take, 1, 4) &&
    modes.includes(s.how) &&
    (s.chosen === undefined || whole(s.chosen, 0, 59)) &&
    whole(s.phase, 0, 3) &&
    whole(s.coordinate, 0, 31) &&
    (s.focusWord === undefined || string(s.focusWord, 200)) &&
    whole(s.inspect, -1, 10) &&
    Array.isArray(s.muted) &&
    s.muted.length <= 200 &&
    s.muted.every((w) => string(w, 200)) &&
    Array.isArray(s.excluded) &&
    s.excluded.length <= 60 &&
    s.excluded.every((x) => whole(x, 0, 59)) &&
    Array.isArray(s.answers) &&
    s.answers.length <= 2 &&
    s.answers.every((a) => typeof a === 'boolean') &&
    whole(v.books, 1, 12) &&
    whole(v.pens, 1, 12) &&
    num(v.shop.notebook, 0.5, 10) &&
    num(v.shop.pen, 0.1, 10) &&
    num(v.shop.delivery, 1, 10) &&
    num(v.shop.freeFrom, 10, 60) &&
    whole(v.limit, 1, 10) &&
    [v.approval, v.gullible, v.planted, v.tools.search, v.tools.send, v.tools.calculate].every(
      (b) => typeof b === 'boolean',
    )
  );
}
