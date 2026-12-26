import type { ProjectId } from './project-lab';
import type { Bilingual, Locale } from './types';

type Lines = Record<Locale, string[]>;
/** One guided project: small steps that build one program, then tasks without help. */
export interface Project {
  id: ProjectId;
  level: 1 | 2 | 3;
  minutes: number;
  /** Lessons that explain what the project uses. */
  lessons: string[];
  /** Encyclopedia articles for afterwards. */
  topics: string[];
  title: Bilingual;
  build: Bilingual;
  scene: Bilingual;
  steps: {
    title: Bilingual;
    text: Bilingual;
    code: Lines;
    out: Lines;
    seen: Bilingual;
    try: Bilingual;
  }[];
  yours: { ask: Bilingual; hint: Bilingual; answer: Lines; out: Lines; seen: Bilingual }[];
  limits: Bilingual;
}

/** Easiest first. */
const order: ProjectId[] = [
  'text-classification',
  'time-series',
  'recommendation',
  'image-classification',
  'small-language-model',
  'retrieval',
  'reinforcement-learning',
  'tabular',
  'causal',
  'generative',
  'reproduction',
  'model-service',
];
const files = import.meta.glob<Project>('../data/projects/*.json', {
  eager: true,
  import: 'default',
});
const byId = new Map(Object.values(files).map((p) => [p.id, p]));
export const projects = order.flatMap((id) => byId.get(id) ?? []);

export const levels: Record<Project['level'], Bilingual> = {
  1: { zh: '第一次做项目', en: 'First project' },
  2: { zh: '再难一点', en: 'A bit harder' },
  3: { zh: '最难', en: 'Hardest' },
};

const escape = (text: string) =>
  text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
/** Project texts are plain sentences; only `code` and paragraphs are marked. */
export const paragraphs = (text: string) =>
  escape(text)
    .split('\n\n')
    .map((p) => `<p>${p.replaceAll(/`([^`]+)`/g, '<code>$1</code>')}</p>`)
    .join('');
