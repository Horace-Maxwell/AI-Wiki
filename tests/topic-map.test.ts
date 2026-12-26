import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { renderToString } from 'katex';
import { topics } from '../src/lib/catalogue';
import { relatedPairs } from '../src/data/relationships';
import { subjectFor } from '../src/lib/subject-families';
import { topicIndex, diagramPage, firstDisplay } from '../src/lib/topic-map';
const nodes = topics.map((t) => ({
  ...t,
  title: t.title.en,
  subject: subjectFor(t.volume),
  href: '/en/wiki/' + t.id + '/',
}));
const map = topicIndex(nodes);
describe('local knowledge map', () => {
  it('shows every direct relationship once, pages the entire set and never adds a link', () => {
    const incoming = new Map<string, Set<string>>();
    const add = (id: string, p: string) => {
      if (!incoming.has(id)) incoming.set(id, new Set<string>());
      incoming.get(id)!.add(p);
    };
    for (const n of nodes) for (const p of n.prerequisites) add(p, n.id);
    let also = 0;
    for (const n of nodes) {
      const branch = map.neighbors(n.id);
      expect(n.subject).toBeGreaterThanOrEqual(0);
      expect(branch.before.map((b) => b.id)).toEqual(n.prerequisites);
      expect(new Set(branch.after.map((b) => b.id))).toEqual(incoming.get(n.id) ?? new Set());
      const visited: string[] = [];
      for (const section of Object.values(branch)) {
        const total = diagramPage(section, 0).count;
        for (let i = 0; i < total; i++)
          visited.push(...diagramPage(section, i).items.map((b) => b.id));
      }
      const expected = new Set([...n.prerequisites, ...(incoming.get(n.id) ?? []), ...n.related]);
      expect(visited.length).toBe(expected.size);
      expect(new Set(visited)).toEqual(expected);
      also += branch.before.filter((b) => n.related.includes(b.id)).length;
    }
    expect(also).toEqual(
      relatedPairs.filter(
        ([a, b]) =>
          map.byId.get(a)!.prerequisites.includes(b) || map.byId.get(b)!.prerequisites.includes(a),
      ).length,
    );
  });
  it('matches abbreviations, names across languages, and full-width queries', () => {
    for (const [query, id] of Object.entries({
      ＧＱＡ: 'grouped-query-attention',
      矩阵乘法: 'matrix-multiplication',
      CNN: 'convolution',
      LLM: 'gpt',
      'KV cache': 'kv-cache',
      反传: 'backpropagation',
      'q–learning': 'q-learning',
    }))
      expect(map.match(query)[0]?.id).toBe(id);
    expect(map.match(' ')).toHaveLength(0);
    expect(map.match('xyzzyzzzzz')).toHaveLength(0);
  });
  it('uses the same first display in both languages and checks all previews under strict KaTeX', () => {
    expect(firstDisplay('```text\n$$skip$$\n```\n\n$$\nx+y\n$$')).toBe('x+y');
    expect(firstDisplay('just $x$ inline')).toBeUndefined();
    for (const { id } of nodes) {
      const [en, zh] = ['en', 'zh'].map((lang) =>
        firstDisplay(readFileSync('src/content/articles/' + lang + '/' + id + '.mdx', 'utf8')),
      );
      expect(en, id).toBe(zh);
      if (en)
        expect(
          renderToString(en, {
            throwOnError: true,
            trust: false,
            maxExpand: 300,
            maxSize: 15,
            strict: 'error',
            displayMode: true,
          }),
          id,
        ).toContain('application/x-tex');
    }
  }, 30000);
});
