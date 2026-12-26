/** Ideal tensor payload, no block padding, allocator overhead, weights or workspace. */
export function kvBytes(tokens: number, heads: number, layers = 8, width = 64, precision = 2) {
  for (const n of [tokens, heads, layers, width, precision])
    if (!Number.isSafeInteger(n) || n < 1) throw new RangeError('Expected positive dimensions');
  const result = 2 * tokens * heads * layers * width * precision;
  if (!Number.isSafeInteger(result)) throw new RangeError('Payload too large');
  return result;
}
export function groupOf(query: number, keys: number) {
  if (![1, 2, 4, 8].includes(keys) || query < 0 || query >= 8 || !Number.isInteger(query))
    throw new RangeError('Invalid head');
  return Math.floor((query * keys) / 8);
}
export const formatNumber = (x: number) => x.toLocaleString('en-US', { maximumFractionDigits: 3 });
export function formatBytes(b: number) {
  for (const [name, base] of [
    ['GiB', 2 ** 30],
    ['MiB', 2 ** 20],
    ['KiB', 1024],
  ] as const)
    if (b >= base) return formatNumber(b / base) + ' ' + name;
  return b + ' B';
}

/** Two requests in a block pool. Physical page numbers deliberately do not
 * imply adjacency. A fork duplicates references until a shared tail is written.
 */
export type PagePool = {
  size: number;
  map: number[][];
  slots: number[][];
  event: 'start' | 'fork' | 'copy' | 'grow' | 'write' | 'finish';
};
export function newPool(size = 4, prefix = 6): PagePool {
  if (![2, 4, 8].includes(size) || prefix < 1 || prefix > 16 || !Number.isInteger(prefix))
    throw new RangeError('Invalid page layout');
  let pool: PagePool = { size, map: [[], []], slots: [], event: 'start' };
  for (let n = 0; n < prefix; n++) pool = updatePages(pool, 0);
  return { ...pool, event: 'start' };
}
export function references(s: PagePool, page: number) {
  return s.map.reduce((n, pages) => n + Number(pages.includes(page)), 0);
}
export function updatePages(
  pool: PagePool,
  request: 0 | 1,
  act: 'fork' | 'append' | 'finish' = 'append',
): PagePool {
  const s = {
    ...pool,
    map: pool.map.map((row) => row.slice()),
    slots: pool.slots.map((row) => row.slice()),
  };
  const pages = s.map[request]!;
  if (act === 'fork') {
    if (!s.map[0]!.length || s.map[1]!.length) return pool;
    s.map[1] = s.map[0]!.slice();
    s.event = 'fork';
    return s;
  }
  if (act === 'finish') {
    s.map[request] = [];
    for (const page of pages) if (!references(s, page)) s.slots[page] = [];
    s.event = 'finish';
    return s;
  }
  if (request === 1 && !pages.length) return pool;
  const count = pages.reduce((n, i) => n + s.slots[i]!.length, 0);
  if (count >= 24) return pool;
  const last = pages.at(-1);
  const fresh = () => {
    // Reuse a released page before growing the pool.
    const free = s.slots.findIndex((row) => row.length === 0);
    if (free >= 0) return free;
    s.slots.push([]);
    return s.slots.length - 1;
  };
  if (last === undefined || s.slots[last]!.length === s.size) {
    pages.push(fresh());
    s.event = 'grow';
  } else if (references(s, last) > 1) {
    const i = fresh();
    s.slots[i] = s.slots[last]!.slice();
    pages[pages.length - 1] = i;
    s.event = 'copy';
  } else s.event = 'write';
  s.slots[pages.at(-1)!]!.push((request === 1 ? -1 : 1) * (count + 1));
  return s;
}
export function pageStats(s: PagePool) {
  const used = s.slots.filter((r) => r.length > 0);
  const logical = s.map.map((r) => r.reduce((n, i) => n + s.slots[i]!.length, 0));
  const count = used.reduce((n, p) => n + p.length, 0);
  return {
    pages: used.length,
    slots: count,
    logical,
    unused: used.length * s.size - count,
    saved: s.map.flat().length - used.length,
  };
}
/** Positions are zero-based. Resolve a logical offset through the live table.
 * Addresses label the scattered pages, not offsets into a contiguous tensor. */
export function resolveSlot(pool: PagePool, request: 0 | 1, position: number) {
  if (!Number.isInteger(position) || position < 0 || (request !== 0 && request !== 1))
    throw new RangeError('Invalid token position');
  const block = Math.floor(position / pool.size);
  const page = pool.map[request]![block];
  const offset = position % pool.size;
  if (page === undefined || pool.slots[page]?.[offset] === undefined)
    throw new RangeError('Unassigned slot');
  return {
    block,
    page,
    offset,
    token: pool.slots[page]![offset]!,
    shared: references(pool, page) === 2,
  };
}
export const pageNumber = (i: number) => (i * 7 + 2) % 29;

/** A single head's content path. The extra positional pair is kept separately.
 * This is an algebra check for learned low-rank projections, not a compressor
 * applied after training to an arbitrary full model.
 */
export function latentCheck(a: number, b: number) {
  const U = [
    [1, 2],
    [0, 1],
    [1, -1],
    [0.5, 0.5],
  ];
  const V = [
    [1, -1],
    [1, 1],
    [0.5, 0],
    [0, -2],
  ];
  const q = [1, -0.5, 0.25, 2];
  const latent = [a, b];
  const dot = (x: number[], y: number[]) => x.reduce((s, v, i) => s + v * y[i]!, 0);
  const k = U.map((r) => dot(r, latent)),
    v = V.map((r) => dot(r, latent));
  const compressed = latent.map((_, j) =>
    dot(
      q,
      U.map((r) => r[j]!),
    ),
  );
  const direct = dot(q, k),
    absorbed = dot(compressed, latent);
  return { U, V, q, k, v, latent, compressed, direct, absorbed };
}
export function affineQuantize(values: number[], bits: number) {
  if (!values.length || ![2, 4, 8].includes(bits) || values.some((v) => !Number.isFinite(v)))
    throw new RangeError('Invalid quantization');
  const low = Math.min(...values),
    high = Math.max(...values);
  const scale = (high - low) / (2 ** bits - 1);
  const indices = values.map((v) => (scale ? Math.round((v - low) / scale) : 0));
  const recovered = indices.map((i) => low + i * scale);
  const error = Math.max(...values.map((v, i) => Math.abs(recovered[i]! - v)));
  return {
    indices,
    scale,
    low,
    recovered,
    error,
    bytes: Math.ceil((values.length * bits) / 8) + 8,
  };
}

/** Validate a short page history received from another language in this tab.
 * The oldest frame might have been trimmed, so validate every frame. */
export function restorePages(value: unknown): PagePool[] | undefined {
  if (!Array.isArray(value) || value.length < 1 || value.length > 121) return;
  const pages: PagePool[] = [];
  const valid = (n: unknown, lo: number, hi: number): n is number =>
    Number.isInteger(n) && Number(n) >= lo && Number(n) <= hi;
  for (const raw of value) {
    if (!raw || typeof raw !== 'object') return;
    const { size, slots, map, event } = raw as PagePool;
    if (
      ![2, 4, 8].includes(size) ||
      !['start', 'fork', 'write', 'copy', 'grow', 'finish'].includes(event) ||
      (pages.length && size !== pages[0]!.size) ||
      !Array.isArray(slots) ||
      slots.length > 2 * Math.ceil(24 / size) ||
      !Array.isArray(map) ||
      map.length !== 2 ||
      !map.every((r) => Array.isArray(r) && new Set(r).size === r.length) ||
      !map[0]!.length ||
      !slots.every((r) => Array.isArray(r) && r.length <= size)
    )
      return;
    const frame = { size, slots, map, event };
    if (slots.some((s, i) => Boolean(s.length) !== Boolean(references(frame, i)))) return;
    for (const [sequence, row] of map.entries()) {
      let count = 0;
      for (const [block, i] of row.entries()) {
        if (!valid(i, 0, slots.length - 1)) return;
        const slot = slots[i]!;
        if (!slot.length || (block < row.length - 1 && slot.length !== size)) return;
        for (const id of slot) {
          count++;
          if (
            count > 24 ||
            !valid(id, -24, 24) ||
            Math.abs(id) !== count ||
            (sequence === 0 && id < 0)
          )
            return;
        }
      }
    }
    pages.push(frame);
  }
  return pages;
}
