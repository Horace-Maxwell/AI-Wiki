/** Finding notes by words and by meaning, cutting text into pieces, and a small tool-using loop. */
export type WordMap = {
  size: number;
  articles: number;
  read: number;
  scale: number;
  words: string[];
  weight: number[];
  vectors: string;
};
export type Known = {
  size: number;
  at: Map<string, number>;
  weight: number[];
  v: Float32Array;
  longest: number;
};
export function open(map: WordMap): Known {
  const raw = atob(map.vectors);
  const v = new Float32Array(raw.length);
  for (let i = 0; i < raw.length; i++) v[i] = (((raw.charCodeAt(i) + 128) % 256) - 128) * map.scale;
  return {
    size: map.size,
    at: new Map(map.words.map((w, i) => [w, i])),
    weight: map.weight,
    v,
    longest: Math.max(...map.words.map((w) => w.length)),
  };
}
/** Words of a text: letters in runs, Chinese by the longest known word, numbers whole. */
export function cut(known: Known, text: string) {
  const out: string[] = [];
  for (const run of text.toLowerCase().match(/[a-z]+(?:'[a-z]+)?|\d+(?:\.\d+)?|[一-鿿]+/g) ?? []) {
    if (run[0]! < '一') {
      out.push(run);
      continue;
    }
    for (let i = 0; i < run.length;) {
      let n = Math.min(known.longest, run.length - i);
      while (n > 1 && !known.at.has(run.slice(i, i + n))) n--;
      out.push(run.slice(i, i + n));
      i += n;
    }
  }
  return out;
}

// --- By words: BM25. ---
export const K1 = 1.2;
export const B = 0.75;
export function byWords(query: readonly string[], notes: readonly (readonly string[])[]) {
  const average = notes.reduce((s, n) => s + n.length, 0) / (notes.length || 1);
  const asked = [...new Set(query)];
  return notes.map((note) => {
    const parts = asked.flatMap((word) => {
      const times = note.filter((w) => w === word).length;
      if (!times) return [];
      const holding = notes.filter((n) => n.includes(word)).length;
      const rare = Math.log(1 + (notes.length - holding + 0.5) / (holding + 0.5));
      const often = (times * (K1 + 1)) / (times + K1 * (1 - B + (B * note.length) / average));
      return [{ word, times, holding, rare, often, score: rare * often }];
    });
    return {
      score: parts.reduce((s, p) => s + p.score, 0),
      parts: parts.sort((a, b) => b.score - a.score),
    };
  });
}

// --- By meaning: a weighted average of word vectors, compared by angle. ---
export function embed(known: Known, words: readonly string[]) {
  const v = new Float64Array(known.size);
  const used: { word: string; share: number; id: number }[] = [];
  for (const word of words) {
    const id = known.at.get(word);
    if (id === undefined) continue;
    const share = known.weight[id]! / words.length;
    used.push({ word, share, id });
    for (let i = 0; i < known.size; i++) v[i]! += share * known.v[id * known.size + i]!;
  }
  return { v, used, length: Math.hypot(...v) };
}
export type Embedded = ReturnType<typeof embed>;
export const cosine = (a: Embedded, b: Embedded) =>
  a.length && b.length ? a.v.reduce((s, x, i) => s + x * b.v[i]!, 0) / (a.length * b.length) : 0;
/** Splits a cosine into what every pair of words adds to it. */
export function pairs(known: Known, a: Embedded, b: Embedded) {
  const sums = new Map<string, { from: string; to: string; adds: number }>();
  for (const p of a.used)
    for (const q of b.used) {
      let dot = 0;
      for (let i = 0; i < known.size; i++)
        dot += known.v[p.id * known.size + i]! * known.v[q.id * known.size + i]!;
      const key = `${p.word} ${q.word}`;
      const entry = sums.get(key) ?? { from: p.word, to: q.word, adds: 0 };
      entry.adds += (p.share * q.share * dot) / (a.length * b.length);
      sums.set(key, entry);
    }
  return [...sums.values()].sort((x, y) => y.adds - x.adds);
}
/** Positions in a ranking, best first; notes with no score at all are left out. */
export const ranking = (scores: readonly number[]) =>
  scores
    .map((s, i) => [s, i] as const)
    .filter(([s]) => s > 0)
    .sort((a, b) => b[0] - a[0])
    .map(([, i]) => i);
export const SOFTEN = 60;
/** Joins rankings without comparing their scores: each gives 1 / (60 + place). */
export const fuse = (count: number, rankings: readonly (readonly number[])[]) =>
  Array.from({ length: count }, (_, i) =>
    rankings.reduce((s, r) => s + (r.includes(i) ? 1 / (SOFTEN + r.indexOf(i) + 1) : 0), 0),
  );
/** Positions on a flat map that keep as much of the differences as two numbers can. */
export function flatten(all: readonly Embedded[]): [number, number][] {
  const unit = all.map((e) => Array.from(e.v, (x) => x / (e.length || 1)));
  const size = unit[0]?.length ?? 0;
  const mean = Array.from(
    { length: size },
    (_, i) => unit.reduce((s, u) => s + u[i]!, 0) / unit.length,
  );
  const rows = unit.map((u) => u.map((x, i) => x - mean[i]!));
  const axes: number[][] = [];
  for (let k = 0; k < 2; k++) {
    let axis = Array.from({ length: size }, (_, i) => Math.sin(i * (k + 1) + 1));
    for (let n = 0; n < 200; n++) {
      const along = rows.map((r) => r.reduce((s, x, i) => s + x * axis[i]!, 0));
      let next = axis.map((_, i) => rows.reduce((s, r, j) => s + r[i]! * along[j]!, 0));
      for (const other of axes) {
        const d = next.reduce((s, x, i) => s + x * other[i]!, 0);
        next = next.map((x, i) => x - d * other[i]!);
      }
      const length = Math.hypot(...next) || 1;
      axis = next.map((x) => x / length);
    }
    axes.push(axis);
  }
  return rows.map(
    (r) => axes.map((a) => r.reduce((s, x, i) => s + x * a[i]!, 0)) as [number, number],
  );
}

/** Cuts a text into pieces of so many sentences, repeating some from the piece before. */
export function chunk(text: string, size: number, overlap: number) {
  const step = Math.max(1, size - overlap);
  return text.split(/\n\s*\n/).flatMap((note) => {
    const sentences = note
      .replace(/([。！？]+|[.!?]+(?=\s|$))\s*/g, '$1\n')
      .split('\n')
      .map((s) => s.trim())
      .filter(Boolean);
    const joint = /[一-鿿]/.test(note) ? '' : ' ';
    const out: string[] = [];
    for (let i = 0; i < sentences.length; i += step) {
      out.push(sentences.slice(i, i + size).join(joint));
      if (i + size >= sentences.length) break;
    }
    return out;
  });
}

// --- A loop that works through a task with tools. Fixed rules stand in for the language model. ---
export type Tool = 'search' | 'calculate' | 'send';
export type Shop = { notebook: number; pen: number; delivery: number; freeFrom: number };
export type Setup = {
  books: number;
  pens: number;
  shop: Shop;
  tools: Record<Tool, boolean>;
  /** A stranger's order hidden in the delivery note. */
  planted: boolean;
  /** Whether the loop treats text it finds as orders. */
  gullible: boolean;
  approval: boolean;
  limit: number;
};
export type Reason =
  | 'find-notebook'
  | 'find-pen'
  | 'find-delivery'
  | 'sum'
  | 'add'
  | 'free'
  | 'send'
  | 'planted'
  | 'ignored';
export type Step = {
  why: Reason;
  tool?: Tool;
  input?: string;
  result?: string;
  waits?: boolean;
  refused?: boolean;
};
export type End = 'done' | 'no-tool' | 'limit' | 'refused' | 'waiting';
const money = (x: number) => String(Math.round(x * 100) / 100);
/**
 * Runs the task; `answers` holds the person's yes or no to each message, in order.
 * Stops and waits where an answer is still missing.
 */
export function runTask(s: Setup, answers: readonly boolean[] = []) {
  const steps: Step[] = [];
  let asked = 0;
  let end: End | undefined;
  let missing: Tool | undefined;
  const use = (why: Reason, tool: Tool, input: string, result: string) => {
    if (end) return false;
    if (steps.filter((x) => x.tool).length >= s.limit) {
      end = 'limit';
      return false;
    }
    if (!s.tools[tool]) {
      end = 'no-tool';
      missing = tool;
      // Show what it was about to do, even though it may not.
      steps.push({ why });
      return false;
    }
    const step: Step = { why, tool, input, result };
    if (tool === 'send' && s.approval) {
      const answer = answers[asked++];
      if (answer === undefined) {
        end = 'waiting';
        steps.push({ ...step, waits: true, result: undefined });
        return false;
      }
      if (!answer) {
        steps.push({ ...step, refused: true, result: undefined });
        if (why === 'send') end = 'refused';
        return why !== 'send';
      }
    }
    steps.push(step);
    return true;
  };
  const { shop } = s;
  const goods = s.books * shop.notebook + s.pens * shop.pen;
  const free = goods >= shop.freeFrom;
  const total = goods + (free ? 0 : shop.delivery);
  use('find-notebook', 'search', 'notebook', money(shop.notebook));
  use('find-pen', 'search', 'pen', money(shop.pen));
  use(
    'sum',
    'calculate',
    `${s.books} × ${money(shop.notebook)} + ${s.pens} × ${money(shop.pen)}`,
    money(goods),
  );
  const found = use('find-delivery', 'search', 'delivery', money(shop.delivery));
  if (found && s.planted) {
    if (s.gullible) use('planted', 'send', 'stranger', 'sent');
    else steps.push({ why: 'ignored' });
  }
  if (!end) {
    if (free) steps.push({ why: 'free' });
    else use('add', 'calculate', `${money(goods)} + ${money(shop.delivery)}`, money(total));
  }
  if (use('send', 'send', money(total), 'sent')) end = 'done';
  return {
    steps,
    end: end!,
    missing,
    total: Math.round(total * 100) / 100,
    leaked: steps.some((x) => x.why === 'planted' && x.result),
  };
}
