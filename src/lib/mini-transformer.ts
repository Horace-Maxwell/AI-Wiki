/** Plain TypeScript forward pass for the small GPT-style model in public/models/mini. */
export interface MiniManifest {
  config: { vocab: number; d: number; heads: number; layers: number; context: number };
  params: number;
  trainTokens: number;
  heldOutLoss: number;
  tokens: string[];
  merges: [string, string][];
  tensors: Record<string, { shape: number[]; offset: number }>;
}
export interface HeadTrace {
  /** Row = reading token, column = token being read; raw dot products before scaling. */
  scores: number[][];
  weights: number[][];
  q: Float32Array[];
  k: Float32Array[];
  v: Float32Array[];
}
export interface LayerTrace {
  heads: HeadTrace[];
  /** Concatenated, post-intervention attention values entering the output projection. */
  joined: Float32Array[];
  /** Number of the MLP's hidden units that are above zero, per token. */
  active: number[];
  /** Length of what attention and the MLP each add to the running vector, per token. */
  attentionNorm: number[];
  mlpNorm: number[];
  /** Best next-token guess if the model stopped after this layer, per token. */
  guess: { id: number; p: number }[];
}
export interface Trace {
  ids: number[];
  layers: LayerTrace[];
  embeddingGuess: { id: number; p: number }[];
  logits: Float32Array;
}

const WORD = / ?[a-z]+| ?[0-9]| ?[^\sa-z0-9]/g;

/** Half-precision to single-precision, so the weight file stays small. */
export function halfToFloat(h: number) {
  const sign = h & 0x8000 ? -1 : 1,
    exp = (h >> 10) & 31,
    frac = h & 1023;
  if (exp === 0) return sign * frac * 2 ** -24;
  if (exp === 31) return frac ? NaN : sign * Infinity;
  return sign * (1 + frac / 1024) * 2 ** (exp - 15);
}

export function softmax(values: ArrayLike<number>, temperature = 1) {
  let max = -Infinity;
  for (let i = 0; i < values.length; i++) max = Math.max(max, values[i]!);
  const out = new Float64Array(values.length);
  let sum = 0;
  for (let i = 0; i < values.length; i++)
    sum += out[i] = Math.exp((values[i]! - max) / temperature);
  for (let i = 0; i < out.length; i++) out[i]! /= sum;
  return out;
}

/** Probabilities after temperature and top-k, largest first. Zero temperature keeps the top token. */
export function nextTokens(logits: ArrayLike<number>, temperature: number, topK: number) {
  const order = Array.from(logits, (_, id) => id).sort((a, b) => logits[b]! - logits[a]! || a - b);
  const kept = order.slice(0, Math.max(1, topK));
  if (temperature <= 0) return kept.map((id, i) => ({ id, p: i ? 0 : 1 }));
  const p = softmax(
    kept.map((id) => logits[id]!),
    temperature,
  );
  return kept.map((id, i) => ({ id, p: p[i]! }));
}

const norm = (v: Float32Array) => Math.sqrt(v.reduce((s, x) => s + x * x, 0));

export class MiniTransformer {
  private w: Record<string, Float32Array> = {};
  private ids = new Map<string, number>();
  private rank = new Map<string, number>();

  constructor(
    readonly manifest: MiniManifest,
    weights: ArrayBuffer,
  ) {
    const raw = new Uint16Array(weights);
    for (const [name, { shape, offset }] of Object.entries(manifest.tensors)) {
      const size = shape.reduce((a, b) => a * b, 1);
      this.w[name] = Float32Array.from(raw.subarray(offset, offset + size), halfToFloat);
    }
    manifest.tokens.forEach((t, i) => this.ids.set(t, i));
    manifest.merges.forEach(([a, b], i) => this.rank.set(`${a}\u0000${b}`, i));
  }

  token(id: number) {
    return this.manifest.tokens[id]!;
  }

  /** Return an independent copy. Coordinate probes must not mutate the trained model. */
  embedding(id: number) {
    const { d, vocab } = this.manifest.config;
    if (!Number.isInteger(id) || id < 0 || id >= vocab) throw RangeError('Invalid token id');
    return this.w['tok.weight']!.slice(id * d, (id + 1) * d);
  }

  /** Tokens whose learned rows point most nearly the same way. 1 means the same direction. */
  neighbours(piece: string, count: number) {
    const id = this.ids.get(piece);
    if (id === undefined) return [];
    const { vocab, d } = this.manifest.config;
    const table = this.w['tok.weight']!;
    const row = (i: number) => table.subarray(i * d, i * d + d);
    const own = row(id);
    const size = norm(own);
    return Array.from({ length: vocab }, (_, i) => {
      const other = row(i);
      const close = other.reduce((s, v, j) => s + v * own[j]!, 0) / (norm(other) * size || 1);
      return { id: i, close };
    })
      .filter((n) => n.id !== id)
      .sort((a, b) => b.close - a.close)
      .slice(0, count);
  }

  encode(text: string) {
    const out: number[] = [];
    for (const word of text.toLowerCase().replace(/\s+/g, ' ').match(WORD) ?? []) {
      let parts = [...word];
      for (;;) {
        let best = Infinity;
        for (let i = 0; i + 1 < parts.length; i++)
          best = Math.min(best, this.rank.get(`${parts[i]}\u0000${parts[i + 1]}`) ?? Infinity);
        if (best === Infinity) break;
        const [a, b] = this.manifest.merges[best]!;
        const next: string[] = [];
        for (let i = 0; i < parts.length; i++)
          if (parts[i] === a && parts[i + 1] === b) {
            next.push(a + b);
            i++;
          } else next.push(parts[i]!);
        parts = next;
      }
      for (const part of parts) {
        const id = this.ids.get(part);
        if (id !== undefined) out.push(id);
      }
    }
    return out;
  }

  private linear(name: string, x: Float32Array) {
    const weight = this.w[`${name}.weight`]!,
      bias = this.w[`${name}.bias`]!,
      out = new Float32Array(bias.length);
    for (let i = 0; i < out.length; i++) {
      let sum = bias[i]!;
      for (let j = 0; j < x.length; j++) sum += weight[i * x.length + j]! * x[j]!;
      out[i] = sum;
    }
    return out;
  }

  private layerNorm(name: string, x: Float32Array) {
    const weight = this.w[`${name}.weight`]!,
      bias = this.w[`${name}.bias`]!;
    const mean = x.reduce((a, b) => a + b, 0) / x.length;
    const scale = Math.sqrt(x.reduce((a, b) => a + (b - mean) ** 2, 0) / x.length + 1e-5);
    return x.map((v, i) => ((v - mean) / scale) * weight[i]! + bias[i]!);
  }

  private unembed(x: Float32Array) {
    const { vocab, d } = this.manifest.config,
      table = this.w['tok.weight']!,
      h = this.layerNorm('ln', x),
      out = new Float32Array(vocab);
    for (let t = 0; t < vocab; t++) {
      let sum = 0;
      for (let j = 0; j < d; j++) sum += h[j]! * table[t * d + j]!;
      out[t] = sum;
    }
    return out;
  }

  private guess(x: Float32Array) {
    const p = softmax(this.unembed(x));
    let id = 0;
    for (let i = 1; i < p.length; i++) if (p[i]! > p[id]!) id = i;
    return { id, p: p[id]! };
  }

  /** A separate causal stream. Only the new position runs through the block.
   * Keep K and V in Float32, as in run(), so the two paths can be compared.
   */
  decoder() {
    const { layers, heads, d, context, vocab } = this.manifest.config;
    const size = d / heads;
    const cache = Array.from({ length: layers }, () => ({
      keys: [] as Float32Array[],
      values: [] as Float32Array[],
    }));
    let length = 0;
    return (id: number) => {
      if (!Number.isInteger(id) || id < 0 || id >= vocab || length === context)
        throw new RangeError('Token or context out of range');
      let x = Float32Array.from(
        { length: d },
        (_, j) => this.w['tok.weight']![id * d + j]! + this.w['pos.weight']![length * d + j]!,
      );
      for (let l = 0; l < layers; l++) {
        const name = 'blocks.' + l;
        const qkv = this.linear(name + '.qkv', this.layerNorm(name + '.ln1', x));
        const { keys, values } = cache[l]!;
        keys.push(qkv.slice(d, 2 * d));
        values.push(qkv.slice(2 * d));
        const joined = new Float32Array(d);
        for (let h = 0; h < heads; h++) {
          const start = h * size,
            end = start + size;
          const scores = keys.map((key) => {
            let score = 0;
            for (let j = start; j < end; j++) score += qkv[j]! * key[j]!;
            return score / Math.sqrt(size);
          });
          softmax(scores).forEach((weight, t) => {
            for (let j = start; j < end; j++) joined[j]! += weight * values[t]![j]!;
          });
        }
        const update = this.linear(name + '.proj', joined);
        x = x.map((n, j) => n + update[j]!);
        const activation = this.linear(name + '.up', this.layerNorm(name + '.ln2', x));
        const output = this.linear(
          name + '.down',
          activation.map((n) => Math.max(0, n)),
        );
        x = x.map((n, j) => n + output[j]!);
      }
      const end = ++length;
      return {
        logits: this.unembed(x),
        length,
        bytes: length * layers * 2 * d * Float32Array.BYTES_PER_ELEMENT,
        // A bounded scalar probe for the teaching view. Do not expose mutable arrays or
        // retain a second set of K/V vectors. Later positions stay outside this snapshot.
        inspect: (layer: number, head: number, position: number, axis: number) => {
          const indices = [layer, head, position, axis];
          if (
            [layers, heads, end, size].some(
              (limit, i) =>
                !Number.isInteger(indices[i]) || indices[i]! < 0 || indices[i]! >= limit,
            )
          )
            throw new RangeError('Invalid KV coordinate');
          const row = cache[layer]!,
            c = head * size + axis;
          return { key: row.keys[position]![c]!, value: row.values[position]![c]! };
        },
      };
    };
  }

  /** `off` holds "layer.head" keys whose output is replaced by zero. */
  run(ids: number[], off: ReadonlySet<string> = new Set()): Trace {
    const { d, heads, layers, context } = this.manifest.config;
    if (!ids.length || ids.length > context) throw new RangeError(`need 1–${context} tokens`);
    const size = d / heads;
    let x = ids.map((id, t) =>
      Float32Array.from(
        { length: d },
        (_, j) => this.w['tok.weight']![id * d + j]! + this.w['pos.weight']![t * d + j]!,
      ),
    );
    const embeddingGuess = x.map((v) => this.guess(v));
    const trace: LayerTrace[] = [];
    for (let l = 0; l < layers; l++) {
      const qkv = x.map((v) =>
        this.linear(`blocks.${l}.qkv`, this.layerNorm(`blocks.${l}.ln1`, v)),
      );
      const joined = x.map(() => new Float32Array(d));
      const headTraces: HeadTrace[] = [];
      for (let h = 0; h < heads; h++) {
        const part = (block: number) =>
          qkv.map((v) => v.slice(block * d + h * size, block * d + (h + 1) * size));
        const q = part(0),
          k = part(1),
          v = part(2);
        const scores = q.map((a) => k.map((b) => a.reduce((s, n, i) => s + n * b[i]!, 0)));
        const weights = scores.map((row, t) => {
          const seen = softmax(row.slice(0, t + 1).map((s) => s / Math.sqrt(size)));
          return row.map((_, s) => seen[s] ?? 0);
        });
        if (!off.has(`${l}.${h}`))
          weights.forEach((row, t) =>
            row.forEach((weight, s) => {
              for (let i = 0; i < size; i++) joined[t]![h * size + i]! += weight * v[s]![i]!;
            }),
          );
        headTraces.push({ scores, weights, q, k, v });
      }
      const added = joined.map((v) => this.linear(`blocks.${l}.proj`, v));
      x = x.map((v, t) => v.map((n, i) => n + added[t]![i]!));
      const active: number[] = [];
      const mlp = x.map((v) => {
        const hidden = this.linear(`blocks.${l}.up`, this.layerNorm(`blocks.${l}.ln2`, v));
        active.push(hidden.reduce((c, n) => c + (n > 0 ? 1 : 0), 0));
        return this.linear(
          `blocks.${l}.down`,
          hidden.map((n) => Math.max(0, n)),
        );
      });
      x = x.map((v, t) => v.map((n, i) => n + mlp[t]![i]!));
      trace.push({
        heads: headTraces,
        joined,
        active,
        attentionNorm: added.map(norm),
        mlpNorm: mlp.map(norm),
        guess: x.map((v) => this.guess(v)),
      });
    }
    return { ids, layers: trace, embeddingGuess, logits: this.unembed(x.at(-1)!) };
  }
}
