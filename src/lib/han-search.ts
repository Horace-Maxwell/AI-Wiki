/** Exact contiguous Han substrings supplement Pagefind's word segmentation. */
export function hanQueryText(query: string) {
  const value = query.trim();
  const text = value.startsWith('"') && value.endsWith('"') ? value.slice(1, -1) : value;
  return /^\p{Script=Han}+$/u.test(text) ? text : '';
}
export const isHanQuery = (query: string) => Boolean(hanQueryText(query));
export function hanShardKey(term: string) {
  let h = 0;
  for (const c of term) h = (Math.imul(h, 31) + c.codePointAt(0)!) >>> 0;
  return h % 64;
}
type Manifest = { version: number; documents: string[]; shards: string[] };
type Posting = [number, number[]];
type Shard = Record<string, Posting[]>;
export function matchHanPostings(query: string, shards: Shard[], documents: string[]) {
  const chars = Array.from(hanQueryText(query));
  const terms = chars.length === 1 ? chars : chars.slice(0, -1).map((c, i) => c + chars[i + 1]);
  if (!terms.length) return [];
  const lists = terms.map((term, i) => new Map(shards[i][term] ?? []));
  const matches: string[] = [];
  for (const [id, positions] of lists[0]) {
    if (lists.some(list => !list.has(id))) continue;
    const following = lists.slice(1).map(list => new Set(list.get(id)));
    if (positions.some(position => following.every((set, i) => set.has(position + i + 1)))) {
      if (typeof documents[id] !== 'string') throw Error('Invalid Han document ID');
      matches.push(documents[id]);
    }
  }
  return matches;
}
export function createHanSearch(fetcher: typeof fetch = fetch) {
  let manifest: Promise<Manifest> | undefined;
  const cache = new Map<string, Promise<Shard>>();
  async function json<T>(url: string): Promise<T> {
    const response = await fetcher(url);
    if (!response.ok) throw Error('Chinese text index unavailable');
    return response.json();
  }
  return async (query: string): Promise<string[]> => {
    if (!isHanQuery(query)) return [];
    manifest ??= json<Manifest>('/han-search/manifest.json').then(value => {
      if (value.version !== 1 || !Array.isArray(value.documents) || value.documents.some(v => typeof v !== 'string') || !Array.isArray(value.shards) || value.shards.length !== 64 || value.shards.some(v => !/^\d+-[a-f0-9]{16}\.json$/.test(v))) throw Error('Invalid Chinese text index');
      return value;
    }).catch(error => { manifest = undefined; throw error; });
    const data = await manifest;
    const chars = Array.from(hanQueryText(query));
    const terms = chars.length === 1 ? chars : chars.slice(0, -1).map((c, i) => c + chars[i + 1]);
    const shards = await Promise.all(terms.map(term => {
      const filename = data.shards[hanShardKey(term)];
      if (!cache.has(filename)) cache.set(filename, json<Shard>('/han-search/' + filename).catch(error => { cache.delete(filename); throw error; }));
      return cache.get(filename)!;
    }));
    return matchHanPostings(query, shards, data.documents);
  };
}
