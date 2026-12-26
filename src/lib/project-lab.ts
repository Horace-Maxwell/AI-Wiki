import type inputs from '../data/project-inputs.json';
import type { Locale } from './types';
import { sigmoid } from './lesson-nets';

export type ProjectId = keyof typeof inputs;
export type ProjectData<K extends ProjectId = ProjectId> = (typeof inputs)[K][Locale];

export const asWords = (input: string) => input.split(/\s+/u).filter(Boolean);
export const total = (xs: readonly number[]) => xs.reduce((s, x) => s + x, 0);
export const mean = (xs: readonly number[]) => total(xs) / xs.length;
const positions = (n: number) => Array.from({ length: n }, (_, i) => i);
export function spam(input: string, ds: ProjectData<'text-classification'>) {
  const count = (w: string, rows: string[]) => rows.filter((r) => asWords(r).includes(w)).length;
  let product = 1;
  const rows = asWords(input).map((word) => {
    const junk = count(word, ds.junk),
      normal = count(word, ds.normal);
    const ratio = (junk + 1) / (normal + 1);
    product *= ratio;
    return { word, junk, normal, ratio, product };
  });
  return { rows, product, junk: product > 1 };
}

export function forecast(ds: ProjectData<'time-series'>, method: number) {
  const past = ds.sales,
    actual = ds.week5;
  const rise = (until: number) => mean(past.slice(7, until).map((x, i) => x - past[i]!));
  const rolling = positions(14).map((i) => {
    const day = i + 14;
    const predicted =
      method === 0 ? past[day - 1]! : past[day - 7]! + (method === 2 ? rise(day) : 0);
    return { actual: past[day]!, predicted, day, miss: Math.abs(predicted - past[day]!) };
  });
  // A day-ahead test has changing information. Week five is a single
  // seven-day forecast made at the end of week four.
  const week = actual.map((x, i) => {
    const predicted =
      method === 0
        ? past[27]!
        : method === 1
          ? past[21 + i]!
          : Number((past[21 + i]! + rise(28)).toFixed(1));
    return { day: 28 + i, actual: x, predicted, miss: Math.abs(predicted - x) };
  });
  return {
    days: ds.days,
    rise: rise(28),
    rolling,
    week,
    mae: mean(rolling.map((x) => x.miss)),
    future: mean(week.map((x) => x.miss)),
  };
}

export function recommend(
  ds: ProjectData<'recommendation'>,
  filmIndex: number,
  stars: number,
  cold: boolean,
) {
  const ratings: Record<string, Record<string, number>> = ds.ratings;
  const [mia, ...names] = Object.keys(ratings);
  const seen = { ...ratings[mia!] };
  const first = Object.keys(seen)[0]!;
  const titles = Object.keys(ratings[names[0]!]!)
    .filter((k) => !(k in seen))
    .reverse();
  const film = titles[filmIndex]!;
  seen[first] = stars;
  const rows = names
    .map((name) => {
      const view = ratings[name]!;
      const films = Object.keys(seen).filter((k) => !cold && k in view);
      const diffs = films.map((k) => Math.abs(seen[k]! - view[k]!));
      return { name, diffs, gap: diffs.length ? mean(diffs) : null, stars: view[film]! };
    })
    .sort((a, b) => (a.gap ?? Infinity) - (b.gap ?? Infinity) || a.stars - b.stars);
  // Same tie-break as sorting (gap, stars) tuples in the Python project.
  return {
    titles,
    film,
    rows,
    first,
    mia: mia!,
    estimate: cold ? null : mean(rows.slice(0, 2).map((r) => r.stars)),
  };
}

export function classify(
  ds: ProjectData<'image-classification'>,
  digit: number,
  flips: number,
  changed: number[],
) {
  const clean = Object.values(ds.digits).map((row) =>
    row
      .join('')
      .split('')
      .map((x) => x === '#'),
  );
  const source = clean[digit]!;
  const noise = new Set(ds.flips.slice(0, flips));
  const pixels = source.map((v, i) => (v !== noise.has(i)) !== changed.includes(i));
  const distance = clean.map((target) => pixels.filter((v, i) => v !== target[i]).length);
  const best = distance.indexOf(Math.min(...distance));
  return {
    pixels,
    distance,
    best,
    winner: clean[best]!,
    tied: distance.filter((d) => d === distance[best]).length > 1,
  };
}

export function generateNames(ds: ProjectData<'small-language-model'>, back: number) {
  const start = '^'.repeat(back),
    lookup = new Map<string, Map<string, number>>();
  for (const word of ds.names) {
    const full = start + word + '$';
    for (let i = 0; i < full.length - back; i++) {
      const prev = full.slice(i, i + back),
        ch = full[i + back]!;
      const row = lookup.get(prev) ?? new Map<string, number>();
      row.set(ch, (row.get(ch) ?? 0) + 1);
      lookup.set(prev, row);
    }
  }
  let at = 0;
  return positions(10).map(() => {
    let text = '';
    const trace = [];
    for (let i = 0; i < 15; i++) {
      const key = (start + text).slice(-back);
      const options = [...lookup.get(key)!.entries()];
      const sum = total(options.map(([, v]) => v));
      const u = ds.tape[at++]!;
      let remains = u * sum;
      const [pick, count] = options.find(([, v]) => (remains -= v) < 0)!;
      trace.push({ text, key, pick, count, sum, options, u });
      if (pick === '$') break;
      text += pick;
    }
    return { text, copy: ds.names.includes(text), trace };
  });
}

export function retrieve(
  ds: ProjectData<'retrieval'>,
  query: string,
  weighted: boolean,
  cut: number,
) {
  const notes = ds.notes.map(([title, text]) => ({
    title: title!,
    text: text!,
    words: asWords(text!),
  }));
  const words = asWords(query).map((w) => {
    const docs = notes.filter((n) => n.words.includes(w)).length;
    return { word: w, docs, value: docs === 0 ? 0 : weighted ? Math.log(notes.length / docs) : 1 };
  });
  const rows = notes
    .map((note) => {
      const hits = words.filter((w) => note.words.includes(w.word));
      return { ...note, hits, score: total(hits.map((h) => h.value)) };
    })
    .sort((a, b) => b.score - a.score || (a.title < b.title ? 1 : -1));
  const first = rows[0]!;
  return { words, rows, first, accepted: first.score >= cut };
}

const dy = [-1, 1, 0, 0],
  dx = [0, 0, -1, 1];
export const motion = ['↑', '↓', '←', '→'];
export function advanceRobot(plan: string[], pos: number, dir: number) {
  const r = Math.floor(pos / 5) + dy[dir]!,
    c = (pos % 5) + dx[dir]!;
  return r < 0 || r >= 4 || c < 0 || c >= 5 || plan[r]![c] === '#' ? pos : r * 5 + c;
}
const greedy = (values: number[]) => values.indexOf(Math.max(...values));
export type RobotChange = {
  ep: number;
  move: number;
  next: number;
  old: number;
  reward: number;
  future: number;
  value: number;
};
export function trainRobot(ds: ProjectData<'reinforcement-learning'>, walks: number, hole: number) {
  const table = positions(20).map(() => [0, 0, 0, 0]),
    counts: number[] = [];
  const last = table.map(() => Array<RobotChange | undefined>(4));
  const board = ds.plan.join('');
  let at = 0;
  for (let ep = 0; ep < walks; ep++) {
    let pos = 5,
      n = 0;
    while (n < 200 && board[pos] !== 'E') {
      // The saved stream covers the original 300 walks. Alternative rewards
      // can use longer paths. Continue from the same local Python draw stream.
      const toss = Number(ds.tape[at++]);
      if (!Number.isInteger(toss)) throw new Error('Missing action tape');
      const dir = toss < 4 ? toss : greedy(table[pos]!);
      const nxt = advanceRobot(ds.plan, pos, dir);
      const reward = board[nxt] === 'E' ? 10 : board[nxt] === 'H' ? hole : -1;
      const row = table[pos]!,
        old = row[dir]!;
      const future = Math.max(...table[nxt]!);
      row[dir] = old + 0.2 * (reward + 0.9 * future - old);
      last[pos]![dir] = {
        ep: ep + 1,
        move: n + 1,
        next: nxt,
        old,
        reward,
        future,
        value: row[dir]!,
      };
      pos = nxt;
      n++;
    }
    counts.push(n);
  }
  const route = [5];
  let loop = false;
  for (let i = 0; i < 20; i++) {
    const pos = route.at(-1)!;
    const next = advanceRobot(ds.plan, pos, greedy(table[pos]!));
    loop = route.includes(next);
    route.push(next);
    if (board[next] === 'E' || loop) break;
  }
  return {
    table,
    counts,
    board,
    route,
    last,
    policy: table.map(greedy),
    loop,
    reached: board[route.at(-1)!] === 'E',
  };
}

export function fruit(ds: ProjectData<'tabular'>, rounds: number) {
  let w = 0,
    v = 0,
    b = 0;
  let last: { x: number; y: number; target: number; before: number; p: number } | undefined;
  const chance = (x: number, y: number) => sigmoid(x * w + v * y + b);
  for (let r = 0; r < rounds; r++)
    for (const item of ds.mangoes) {
      const x = item[0]!,
        y = item[1]!,
        p = chance(x, y),
        err = item[2]! - p;
      if (r === rounds - 1) last = { x, y, target: item[2]!, before: w, p };
      w += 0.02 * err * x;
      v += 0.02 * err * y;
      b += 0.02 * err;
    }
  const score = (rows: number[][]) =>
    rows.filter((p) => Number(chance(p[0]!, p[1]!) >= 0.5) === p[2]).length;
  return { last, chance, w, v, b, train: score(ds.mangoes), test: score(ds.test) };
}

export function school(
  ds: ProjectData<'causal'>,
  sizeIndex: number,
  coin: boolean,
  effect: number,
) {
  const groups = ds.school[sizeIndex]![Number(coin)]!;
  const table = groups.map((row) =>
    row.map(([n, t], k) => ({ n: n!, time: t! - k * n! * effect })),
  );
  const gap = (rows: typeof table) => {
    const values = [0, 1].map((k) => {
      const n = total(rows.map((r) => r[k]!.n));
      const sum = total(rows.map((r) => r[k]!.time));
      return { n, avg: n ? sum / n : null };
    });
    const a = values[0]!,
      b = values[1]!;
    return { a, b, gap: a.avg == null || b.avg == null ? null : a.avg - b.avg };
  };
  return [gap(table), gap([table[1]!]), gap([table[0]!])];
}

export function faces(ds: ProjectData<'generative'>, index: number) {
  const training = ds.faces;
  const freqs = positions(7).map((r) =>
    positions(7).map((c) => training.filter((f) => f[r]![c] === '#').length),
  );
  const independent = freqs.map((row, r) =>
    row.map((n, c) => (ds.cellTape[index]![7 * r + c]! < n / 8 ? '#' : '.')).join(''),
  );
  const conditional: string[] = [];
  const eligible: number[][] = [];
  for (let r = 0; r < 7; r++) {
    const ids = positions(8).filter((j) => r === 0 || training[j]![r - 1] === conditional[r - 1]);
    eligible.push(ids);
    conditional.push(training[ids[ds.rowTape[index]![r]!]!]![r]!);
  }
  const copy = (s: string[]) => training.some((f) => f.join('') === s.join(''));
  return {
    independent,
    conditional,
    freqs,
    eligible,
    left: copy(independent),
    right: copy(conditional),
  };
}

export function matchStats(ds: ProjectData<'reproduction'>, round: number) {
  const [a, b] = ds.scores[round]! as [number, number];
  const ways = (n: number, k: number) => {
    if (k < 0 || k > n) return 0;
    let value = 1;
    for (let j = 1; j <= k; j++) value = (value * (n - j + 1)) / j;
    return value;
  };
  const distribution = positions(21).map((i) => {
    const hits = a + b - i;
    const p = (ways(a + b, i) * ways(40 - a - b, 20 - i)) / ways(40, 20);
    return { a: i, b: hits, p, extreme: Math.abs(i - hits) >= Math.abs(a - b) };
  });
  return { a, b, distribution, tail: total(distribution.filter((d) => d.extreme).map((d) => d.p)) };
}

export function service(raw: string, strict: boolean, zh: boolean) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  function rejected(step: number, why: string) {
    return { ok: false as const, step, why };
  }
  let data: unknown;
  try {
    data = JSON.parse(raw);
  } catch {
    return rejected(0, t('Broken JSON', 'JSON 格式坏了'));
  }
  if (!data || typeof data !== 'object' || Array.isArray(data))
    return rejected(1, t('Need an object', '需要一个对象'));
  const obj = data as Record<string, unknown>;
  for (const key of ['soft', 'smell']) {
    if (!Object.hasOwn(obj, key)) return rejected(1, t('Missing ', '缺少 ') + key);
    const x = obj[key];
    if (typeof x !== 'number' && (strict || typeof x !== 'boolean'))
      return rejected(2, key + t(' must be a number', ' 必须是数字'));
    if (!Number.isFinite(Number(x)) || Number(x) < 0 || Number(x) > 10)
      return rejected(2, key + t(' out of range', ' 超出范围'));
  }
  const score = 0.6 * Number(obj.soft) + 0.8 * Number(obj.smell) - 7;
  const rawP = sigmoid(score);
  const p = Number(rawP.toFixed(2));
  return {
    ok: true as const,
    step: 3,
    rawP,
    soft: Number(obj.soft),
    smell: Number(obj.smell),
    score,
    p,
    label: p >= 0.5 ? t('ripe', '熟了') : t('not ripe', '没熟'),
  };
}

export function comparePrint(actual: string, expected: string) {
  const tidy = (s: string) => s.replaceAll('\r\n', '\n').trimEnd().split('\n');
  const lines = tidy(actual),
    reference = tidy(expected);
  const at = positions(Math.max(lines.length, reference.length)).find(
    (i) => lines[i] !== reference[i],
  );
  return at === undefined
    ? { match: true as const, count: reference.length }
    : { match: false as const, line: at + 1, actual: lines[at], expected: reference[at] };
}
