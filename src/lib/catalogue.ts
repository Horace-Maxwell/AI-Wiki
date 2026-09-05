import raw from '../data/catalogue.txt?raw';
import { volumes } from '../data/volumes';
import type { Topic } from './types';
import { prerequisites, relatedPairs } from '../data/relationships';
import guides from '../data/topic-guides.json';

let volume = '';
export const topics: Topic[] = raw.split('\n').flatMap((line) => {
  if (line.startsWith('# ')) {
    volume = line.slice(2).trim();
    return [];
  }
  if (!line.trim()) return [];
  const [id, zh, en] = line.split('|');
  const section = volumes.find((v) => v.id === volume);
  const guide = (
    guides as Record<
      string,
      { level: Topic['level']; objectives: Topic['objectives']; sources: string[] }
    >
  )[id];
  if (!section || !id || !zh || !en) throw new Error(`Invalid catalogue entry: ${line}`);
  return [
    {
      id,
      title: { zh, en },
      volume,
      level:
        guide?.level ??
        ((['history', 'computing'].includes(volume)
          ? 'beginner'
          : ['math', 'probability', 'ml', 'neural', 'applications'].includes(volume)
            ? 'intermediate'
            : 'advanced') as Topic['level']),
      prerequisites: prerequisites[id] ?? [],
      related: relatedPairs.flatMap(([a, b]) => (a === id ? [b] : b === id ? [a] : [])),
      aliases: [
        zh,
        en,
        id,
        ...(id === 'transformer'
          ? ['变换器', 'Transformer 模型']
          : id === 'backpropagation'
            ? ['反传', 'backprop']
            : id === 'a-star'
              ? ['A星', 'A*']
              : []),
      ],
      candidateSources: guide?.sources ?? section.sources,
      objectives: guide?.objectives ?? [],
    },
  ];
});
export const topicById = new Map(topics.map((t) => [t.id, t]));
export const topicLink = (locale: string, id: string) => `/${locale}/wiki/${id}/`;
