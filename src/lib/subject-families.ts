import type { Level, Locale } from './types';
import { volumes } from '../data/volumes';

/** The illustrated shortcuts group related volumes. Legacy ?group= links still
 * use the separate six-way homepage grouping from volumes.ts. */
export const subjects = [
  { id: 'history', en: 'History & ideas', zh: '历史与思想', volumes: ['history'] },
  {
    id: 'math',
    en: 'Math & computing',
    zh: '数学与计算',
    volumes: ['math', 'probability', 'computing'],
  },
  { id: 'symbolic', en: 'Symbolic AI', zh: '符号主义', volumes: ['symbolic'] },
  { id: 'ml', en: 'Machine learning', zh: '机器学习', volumes: ['ml', 'causal'] },
  {
    id: 'neural',
    en: 'Deep learning',
    zh: '深度学习',
    volumes: ['neural', 'training', 'representation', 'vision'],
  },
  {
    id: 'nlp',
    en: 'Language & multimodal',
    zh: '语言与多模态',
    volumes: ['nlp', 'audio', 'generative', 'llm', 'retrieval'],
  },
  {
    id: 'robotics',
    en: 'Agents & robotics',
    zh: '智能体与机器人',
    volumes: ['rl', 'agents', 'robotics'],
  },
  {
    id: 'systems',
    en: 'Engineering & applications',
    zh: '工程与应用',
    volumes: ['systems', 'applications', 'evaluation'],
  },
  { id: 'safety', en: 'Safety & society', zh: '安全与社会', volumes: ['safety', 'frontiers'] },
];
export const subjectFor = (volume: string) => subjects.findIndex((s) => s.volumes.includes(volume));
export const levelNames: Record<Level, Record<Locale, string>> = {
  beginner: { en: 'Beginner', zh: '入门' },
  intermediate: { en: 'Intermediate', zh: '进阶' },
  advanced: { en: 'Advanced', zh: '研究' },
};
export const articleKinds = {
  concept: { en: 'Concepts & algorithms', zh: '概念与算法' },
  history: { en: 'History & people', zh: '历史与人物' },
  engineering: { en: 'Engineering & applications', zh: '工程与应用' },
};
export const shelves = ['all', 'saved', 'read', 'unread', 'code'] as const;
export type Shelf = (typeof shelves)[number];
export type TopicFilter = {
  q: string;
  level: string;
  kind: string;
  volume: string;
  subject: string;
  group: string;
  shelf: Shelf;
};
export const emptyFilter: TopicFilter = {
  q: '',
  level: '',
  kind: '',
  volume: '',
  subject: '',
  group: '',
  shelf: 'all',
};
export function readFilters(p: URLSearchParams): TopicFilter {
  const volume = volumes.find((v) => v.id === p.get('volume'))?.id ?? '';
  const subject = volume ? '' : (subjects.find((s) => s.id === p.get('subject'))?.id ?? '');
  const group =
    !volume && !subject && volumes.some((v) => String(v.group) === p.get('group'))
      ? p.get('group')!
      : '';
  const valid = (key: string, values: object) =>
    Object.hasOwn(values, p.get(key) ?? '') ? p.get(key)! : '';
  return {
    volume,
    subject,
    group,
    q: (p.get('q') ?? '').slice(0, 160),
    kind: valid('kind', articleKinds),
    level: valid('level', levelNames),
    shelf: shelves.find((s) => s === p.get('shelf')) ?? 'all',
  };
}
export function filterLink(f: TopicFilter) {
  const p = new URLSearchParams();
  for (const [key, v] of Object.entries(f))
    if (v && !(key === 'shelf' && v === 'all')) p.set(key, v);
  return p;
}
export function searchKey(s: string) {
  return s
    .normalize('NFKC')
    .toLowerCase()
    .replace(/[‐‑‒–—−]/g, '-')
    .replace(/\s+/g, ' ')
    .trim();
}
export function inSection(
  section: { volume: string; group: string; subject: string },
  f: TopicFilter,
) {
  return (
    (!f.volume || section.volume === f.volume) &&
    (!f.subject || section.subject === f.subject) &&
    (!f.group || section.group === f.group)
  );
}
export function shortMeaning(text: string) {
  const s = text.trim();
  return /^.+?(?:[。！？]|[.!?](?=\s+[A-Z“"0-9]|$))/s.exec(s)?.[0] ?? s;
}
