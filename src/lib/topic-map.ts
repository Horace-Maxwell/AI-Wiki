import { normalize } from './browse';

export type MapNode = {
  id: string;
  title: string;
  aliases: string[];
  volume: string;
  subject: number;
  prerequisites: string[];
  related: string[];
  href: string;
  formula?: string;
};

export type Direction = 'before' | 'after' | 'across';
export type Neighbors = Record<Direction, MapNode[]>;
/** Prefer an immediate architectural connection before distant applications.
 * Never add an edge or change prerequisite direction to achieve that order. */
const highlights: Record<string, string[]> = {
  transformer: ['self-attention', 'multihead-attention', 'contextual-embeddings'],
  backpropagation: ['automatic-differentiation', 'gradient-descent', 'vanishing-gradients'],
  softmax: ['attention', 'cross-entropy', 'temperature-sampling'],
  'matrix-multiplication': ['attention', 'linear-regression', 'matrix-calculus'],
  'chain-rule': ['backpropagation', 'automatic-differentiation', 'computational-graphs'],
};

// Broad terms can have a useful starting point even when the exact title is absent.
const starts: Record<string, string[]> = {
  convolution: ['cnn', 'convolutional neural networks', '卷积神经网络'],
  gpt: ['llm', 'llms', 'large language model', 'large language models', '大语言模型'],
  'multilayer-perceptron': ['mlp'],
  backpropagation: ['backprop', '反传'],
  'next-token-prediction': ['next token'],
};
export function topicIndex(nodes: MapNode[]) {
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const next = new Map<string, MapNode[]>();
  for (const node of nodes) {
    for (const id of node.prerequisites) {
      let rows = next.get(id);
      if (!rows) {
        rows = [];
        next.set(id, rows);
      }
      rows.push(node);
    }
  }
  const search = nodes.map((n) => ({
    n,
    keys: [...new Set([n.id, n.title, ...n.aliases, ...(starts[n.id] ?? [])].map(normalize))],
  }));
  function match(query: string) {
    const needle = normalize(query);
    if (!needle) return [];
    const words = needle.split(' ');
    return search
      .flatMap(({ n, keys }) => {
        const score = keys.includes(needle)
          ? 0
          : keys.some((k) => k.startsWith(needle))
            ? 1
            : words.every((w) => keys.some((k) => k.includes(w)))
              ? 2
              : 3;
        return score < 3 ? [{ n, score }] : [];
      })
      .sort((a, b) => a.score - b.score || a.n.title.length - b.n.title.length)
      .map((r) => r.n);
  }
  function neighbors(id: string): Neighbors {
    const center = byId.get(id)!;
    const priority = highlights[id] ?? [];
    const score = (n: MapNode) =>
      priority.includes(n.id) ? priority.indexOf(n.id) : priority.length;
    const sorted = (ns: MapNode[]) => [...ns].sort((a, b) => score(a) - score(b));
    const before = center.prerequisites.map((id) => byId.get(id)!);
    const after = sorted(next.get(id) ?? []);
    const shown = new Set([...center.prerequisites, ...after.map((n) => n.id)]);
    const across = sorted(
      [...new Set(center.related)].filter((id) => !shown.has(id)).map((id) => byId.get(id)!),
    );
    return { before, after, across };
  }
  return { byId, match, neighbors };
}

export const windowSize = 3;
export function diagramPage(items: MapNode[], index: number) {
  const count = Math.ceil(items.length / windowSize);
  const at = Math.min(Math.max(index, 0), Math.max(0, count - 1));
  return { count, at, items: items.slice(at * windowSize, (at + 1) * windowSize) };
}

/** Read the exact first display from our Markdown convention. Math inside
 * code samples is literal. Static QA also compares the compiled annotation. */
export function firstDisplay(mdx: string) {
  const tex = /^\$\$([\s\S]*?)\$\$$/m.exec(mdx.replace(/```[\s\S]*?```/g, ''))?.[1]?.trim();
  return tex || undefined;
}
