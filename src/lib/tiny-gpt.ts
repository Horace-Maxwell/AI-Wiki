/**
 * One pre-norm decoder block. All numbers on the training desk come from this
 * model, including the attention map and the finite-difference check.
 * Matrices are row-major. The tape is per sentence; only parameter gradients
 * survive until the end of a full batch. No autograd library or remote model.
 */

export const WIDTH = 8,
  HEADS = 2,
  SIZE = WIDTH / HEADS,
  CONTEXT = 9;
export const END = '↵';
export const LIMIT_STEPS = 400;
export const corpora = [
  {
    train:
      'red ball rolls away\nblue ball rolls back\nred wheel rolls away\nblue wheel rolls back\nred car rolls away\nblue bus rolls back',
    test: 'red bus rolls away\nblue car rolls back',
  },
  {
    train:
      '红色 的 球 滚 远了\n蓝色 的 球 滚 回来\n红色 的 轮子 滚 远了\n蓝色 的 轮子 滚 回来\n红色 的 汽车 滚 远了\n蓝色 的 车轮 滚 回来',
    test: '红色 的 车轮 滚 远了\n蓝色 的 汽车 滚 回来',
  },
  {
    train:
      'a small cat sleeps\na big cat sleeps\na small dog runs\na big dog runs\na grey cat sleeps\na white dog runs',
    test: 'a white cat sleeps\na grey dog runs',
  },
];
export type Corpus = { train: string; test: string };
const words = (line: string) => line.trim().split(/\s+/u).filter(Boolean);
const split = (text: string) =>
  text
    .split(/\r?\n/)
    .map(words)
    .filter((row) => row.length);
export function readData(raw: Corpus) {
  const train = split(raw.train),
    test = split(raw.test);
  if (train.length < 2 || train.length > 16 || !test.length || test.length > 6) return 'count';
  const all = train.concat(test);
  if (all.some((row) => row.length < 2 || row.length >= CONTEXT)) return 'length';
  if (
    all
      .flat()
      .some(
        (word) =>
          [...word].length > 14 || word.includes(END) || /[\u0000-\u001F\u007F]/u.test(word),
      )
  )
    return 'word';
  const vocab = [END, ...new Set(train.flat())];
  if (vocab.length > 33) return 'vocab';
  if (test.flat().some((word) => !vocab.includes(word))) return 'unknown';
  if (test.some((row) => train.some((other) => other.join(' ') === row.join(' ')))) return 'leak';
  const ids = (rows: string[][]) => rows.map((row) => [0, ...row.map((w) => vocab.indexOf(w)), 0]);
  return { vocab, train: ids(train), test: ids(test) };
}
export type Data = Exclude<ReturnType<typeof readData>, string>;
export type DataError = Exclude<ReturnType<typeof readData>, Data>;
export function promptTokens(data: Data, text: string) {
  const ids = [0, ...words(text).map((w) => data.vocab.indexOf(w))];
  return ids.includes(-1) || ids.length > CONTEXT ? null : ids;
}

export function distribution(scores: ArrayLike<number>, temperature = 1) {
  const best = Math.max(...Array.from(scores));
  if (temperature === 0) {
    const greedy = new Float64Array(scores.length);
    greedy[Array.from(scores).indexOf(best)] = 1;
    return greedy;
  }
  const values = Float64Array.from(scores, (x) => Math.exp((x - best) / temperature));
  const total = values.reduce((s, n) => s + n, 0);
  return values.map((v) => v / total);
}
export function choose(prob: ArrayLike<number>, draw: number) {
  let last = 0;
  for (let i = 0; i < prob.length; i++) {
    if (prob[i]! > 0) last = i;
    if ((draw -= prob[i]!) < 0) return i;
  }
  return last;
}

function matrix(rows: number, cols: number) {
  const n = rows * cols;
  return { rows, cols, x: new Float64Array(n), g: new Float64Array(n) };
}
type Matrix = ReturnType<typeof matrix>;
export function row(a: Matrix, i: number) {
  return a.x.subarray(i * a.cols, (i + 1) * a.cols);
}
function parameter(rows: number, cols: number, rng: () => number) {
  const w = matrix(rows, cols);
  for (let i = 0; i < w.x.length; i++) w.x[i] = (rng() - 0.5) * 0.5;
  return { ...w, m: new Float64Array(w.x.length), v: new Float64Array(w.x.length) };
}
export function createModel(vocabSize: number, seed = 17) {
  const rand = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
  const square = () => parameter(WIDTH, WIDTH, rand);
  const weights = {
    token: parameter(vocabSize, WIDTH, rand),
    position: parameter(CONTEXT, WIDTH, rand),
    query: square(),
    key: square(),
    value: square(),
    mix: square(),
    expand: parameter(WIDTH, WIDTH * 2, rand),
    reduce: parameter(WIDTH * 2, WIDTH, rand),
    output: parameter(WIDTH, vocabSize, rand),
  };
  return { weights, steps: 0 };
}
export type TinyModel = ReturnType<typeof createModel>;
export type Parameter = keyof TinyModel['weights'];
export function parameters(net: TinyModel) {
  return Object.values(net.weights).reduce((n, w) => n + w.x.length, 0);
}

class Tape {
  readonly ops: (() => void)[] = [];
  /** The output gradient of the last operation is supplied by cross-entropy. */
  reverse() {
    for (let i = this.ops.length - 1; i >= 0; i--) this.ops[i]!();
  }
  plus(a: Matrix, b: Matrix) {
    const c = matrix(a.rows, a.cols);
    for (let i = 0; i < c.x.length; i++) c.x[i] = a.x[i]! + b.x[i]!;
    this.ops.push(() => {
      for (let i = 0; i < c.g.length; i++) {
        a.g[i]! += c.g[i]!;
        b.g[i]! += c.g[i]!;
      }
    });
    return c;
  }
  lookup(w: Matrix, ids: number[]) {
    const a = matrix(ids.length, w.cols);
    ids.forEach((id, i) => a.x.set(row(w, id), i * w.cols));
    this.ops.push(() =>
      ids.forEach((id, i) => {
        for (let j = 0; j < w.cols; j++) w.g[id * w.cols + j]! += a.g[i * w.cols + j]!;
      }),
    );
    return a;
  }
  multiply(a: Matrix, b: Matrix) {
    const y = matrix(a.rows, b.cols);
    for (let i = 0; i < a.rows; i++)
      for (let k = 0; k < a.cols; k++)
        for (let j = 0; j < b.cols; j++)
          y.x[i * b.cols + j]! += a.x[i * a.cols + k]! * b.x[k * b.cols + j]!;
    this.ops.push(() => {
      for (let i = 0; i < a.rows; i++)
        for (let k = 0; k < a.cols; k++)
          for (let j = 0; j < b.cols; j++) {
            const upstream = y.g[i * b.cols + j]!;
            a.g[i * a.cols + k]! += upstream * b.x[k * b.cols + j]!;
            b.g[k * b.cols + j]! += a.x[i * a.cols + k]! * upstream;
          }
    });
    return y;
  }
  rms(a: Matrix) {
    const y = matrix(a.rows, a.cols),
      r = new Float64Array(a.rows);
    for (let i = 0; i < a.rows; i++) {
      const start = i * a.cols,
        end = start + a.cols;
      let s = 0;
      for (let k = start; k < end; k++) s += a.x[k]! ** 2;
      r[i] = 1 / Math.sqrt(s / a.cols + 1e-5);
      for (let k = start; k < end; k++) y.x[k] = a.x[k]! * r[i]!;
    }
    this.ops.push(() => {
      for (let i = 0; i < a.rows; i++) {
        const start = i * a.cols,
          end = start + a.cols;
        let dot = 0;
        for (let k = start; k < end; k++) dot += y.g[k]! * y.x[k]!;
        for (let k = start; k < end; k++) a.g[k]! += r[i]! * (y.g[k]! - (y.x[k]! * dot) / a.cols);
      }
    });
    return y;
  }
  tanh(a: Matrix) {
    const y = matrix(a.rows, a.cols);
    for (let k = 0; k < a.x.length; k++) y.x[k] = Math.tanh(a.x[k]!);
    this.ops.push(() => {
      for (let k = 0; k < y.x.length; k++) a.g[k]! += y.g[k]! * (1 - y.x[k]! ** 2);
    });
    return y;
  }
  attention(q: Matrix, k: Matrix, v: Matrix) {
    const out = matrix(q.rows, WIDTH),
      scale = 1 / Math.sqrt(SIZE);
    // Row i has exactly i + 1 keys. No future logit enters the denominator.
    const heads = Array.from({ length: HEADS }, (_, h) =>
      Array.from({ length: q.rows }, (_, i) => {
        const qi = i * WIDTH + h * SIZE;
        const scores = new Float64Array(i + 1);
        for (let j = 0; j <= i; j++)
          for (let d = 0; d < SIZE; d++)
            scores[j]! += q.x[qi + d]! * k.x[j * WIDTH + h * SIZE + d]! * scale;
        const prob = distribution(scores);
        for (let j = 0; j <= i; j++)
          for (let d = 0; d < SIZE; d++)
            out.x[qi + d]! += prob[j]! * v.x[j * WIDTH + h * SIZE + d]!;
        this.ops.push(() => {
          const dp = new Float64Array(i + 1);
          let mean = 0;
          for (let j = 0; j <= i; j++) {
            for (let d = 0; d < SIZE; d++) {
              const vi = j * WIDTH + h * SIZE + d;
              dp[j]! += out.g[qi + d]! * v.x[vi]!;
              v.g[vi]! += out.g[qi + d]! * prob[j]!;
            }
            mean += prob[j]! * dp[j]!;
          }
          for (let j = 0; j <= i; j++) {
            const ds = (dp[j]! - mean) * prob[j]! * scale;
            for (let d = 0; d < SIZE; d++) {
              const kj = j * WIDTH + h * SIZE + d;
              q.g[qi + d]! += ds * k.x[kj]!;
              k.g[kj]! += ds * q.x[qi + d]!;
            }
          }
        });
        return { scores, prob };
      }),
    );
    return { heads, out };
  }
}

/** Input starts with ↵. Call with targets shifted one step left to measure loss. */
export function forward(net: TinyModel, ids: number[], targets?: number[], normalizer = 1) {
  const w = net.weights,
    t = new Tape();
  if (
    !ids.length ||
    ids.length > CONTEXT ||
    ids.some((i) => !Number.isInteger(i) || i < 0 || i >= w.token.rows)
  )
    throw new RangeError('Invalid token sequence');
  const token = t.lookup(w.token, ids),
    position = t.lookup(
      w.position,
      ids.map((_, i) => i),
    );
  const x = t.plus(token, position),
    norm = t.rms(x);
  const q = t.multiply(norm, w.query),
    k = t.multiply(norm, w.key),
    v = t.multiply(norm, w.value);
  const { heads, out } = t.attention(q, k, v);
  const mix = t.multiply(out, w.mix);
  const residual = t.plus(x, mix);
  const hidden = t.tanh(t.multiply(t.rms(residual), w.expand));
  const ff = t.multiply(hidden, w.reduce);
  const states = t.rms(t.plus(residual, ff)),
    logits = t.multiply(states, w.output);
  const probabilities = ids.map((_, i) => distribution(row(logits, i)));
  const losses =
    targets?.map((target, i) => {
      const z = row(logits, i),
        best = Math.max(...z);
      const logZ = best + Math.log(z.reduce((sum, a) => sum + Math.exp(a - best), 0));
      for (let j = 0; j < z.length; j++)
        logits.g[i * z.length + j] = (probabilities[i]![j]! - Number(target === j)) / normalizer;
      return logZ - z[target]!;
    }) ?? [];
  return {
    token,
    position,
    x,
    norm,
    q,
    k,
    v,
    heads,
    out,
    mix,
    residual,
    hidden,
    ff,
    states,
    logits,
    probabilities,
    losses,
    backward: () => t.reverse(),
  };
}
export type Forward = ReturnType<typeof forward>;
export const countTargets = (rows: number[][]) => rows.reduce((n, r) => n + r.length - 1, 0);
export function meanLoss(net: TinyModel, rows: number[][], gradients = false) {
  if (gradients) for (const w of Object.values(net.weights)) w.g.fill(0);
  const n = countTargets(rows);
  let sum = 0;
  for (const sentence of rows) {
    const trace = forward(net, sentence.slice(0, -1), sentence.slice(1), n);
    for (const l of trace.losses) sum += l;
    if (gradients) trace.backward();
  }
  return sum / n;
}
export function adam(w: TinyModel['weights'][Parameter], i: number, step: number, rate: number) {
  const g = w.g[i]!,
    m = 0.9 * w.m[i]! + 0.1 * g,
    v = 0.999 * w.v[i]! + 0.001 * g * g;
  const correctedM = m / (1 - 0.9 ** step),
    correctedV = v / (1 - 0.999 ** step);
  const update = (-rate * correctedM) / (Math.sqrt(correctedV) + 1e-8);
  return { m, v, correctedM, correctedV, update, next: w.x[i]! + update };
}
export function trainOne(net: TinyModel, train: number[][], rate: number) {
  if (!(rate > 0 && rate <= 0.2)) throw new RangeError('Invalid learning rate');
  meanLoss(net, train, true);
  net.steps++;
  for (const w of Object.values(net.weights))
    for (let i = 0; i < w.x.length; i++) {
      const a = adam(w, i, net.steps, rate);
      w.x[i] = a.next;
      w.m[i] = a.m;
      w.v[i] = a.v;
    }
}
export function probe(
  net: TinyModel,
  rows: number[][],
  name: Parameter,
  i: number,
  rate: number,
  epsilon = 0.00001,
) {
  const loss = meanLoss(net, rows, true);
  const w = net.weights[name],
    value = w.x[i]!;
  try {
    w.x[i] = value + epsilon;
    const hi = meanLoss(net, rows);
    w.x[i] = value - epsilon;
    const lo = meanLoss(net, rows);
    w.x[i] = value;
    return {
      value,
      loss,
      gradient: w.g[i]!,
      hi,
      lo,
      epsilon,
      slope: (hi - lo) / (2 * epsilon),
      ...adam(w, i, net.steps + 1, rate),
    };
  } finally {
    w.x[i] = value;
  }
}
export const measure = (net: TinyModel, data: Data) => ({
  step: net.steps,
  train: meanLoss(net, data.train),
  test: meanLoss(net, data.test),
});
export type Measurement = ReturnType<typeof measure>;
