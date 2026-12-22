export type Locale = 'zh' | 'en';
export type Bilingual = Record<Locale, string>;
export type Level = 'beginner' | 'intermediate' | 'advanced';
export interface Volume {
  id: string;
  title: Bilingual;
  target: number;
  group: number;
  sources: string[];
}
export interface Topic {
  id: string;
  title: Bilingual;
  volume: string;
  level: Level;
  prerequisites: string[];
  related: string[];
  aliases: string[];
  candidateSources: string[];
  objectives: Bilingual[];
}
export interface Source {
  id: string;
  title: string;
  authors: string;
  url: string;
  kind: 'paper' | 'book' | 'course' | 'documentation' | 'archive' | 'project';
  year?: number;
  accessed?: string;
  note: Bilingual;
}
export interface TimelineEvent {
  id: string;
  year: number;
  endYear?: number;
  date?: string;
  precision: 'year' | 'month' | 'day' | 'range';
  title: Bilingual;
  description: Bilingual;
  category: 'ideas' | 'research' | 'systems' | 'society';
  topics: string[];
  sources: string[];
  directions: TimelineDirection[];
}
export type TimelineDirection =
  | 'foundations'
  | 'logic'
  | 'control'
  | 'learning'
  | 'vision'
  | 'language'
  | 'search'
  | 'decision'
  | 'generation'
  | 'evaluation';
export interface LearningPath {
  id: string;
  title: Bilingual;
  description: Bilingual;
  prerequisites: Bilingual;
  stages: { title: Bilingual; topics: string[]; task: Bilingual }[];
}
export interface Lab {
  id: string;
  title: Bilingual;
  description: Bilingual;
  topic: string;
  group: string;
}
export interface PaperGuide {
  id: string;
  theme: string;
  year: number;
  source: string;
  url: string;
  topics: string[];
  title: string;
  venue: string;
  lesson: string | null;
  /** Where in the paper each result stands; the last entry is for the limits. */
  where: { at: string; page?: number }[];
  en: PaperText;
  zh: PaperText;
}
export interface PaperText {
  one: string;
  stuck: string;
  idea: string;
  like: string;
  found: string[];
  limits: string;
  read: { at: string; why: string }[];
  words: { term: string; means: string }[];
}
export const locales: Locale[] = ['zh', 'en'];
export const isLocale = (v: string | undefined): v is Locale => v === 'zh' || v === 'en';
export const edition = {
  cutoff: '2026-09-04',
  topics: 1000,
  articles: 2000,
  timeline: 300,
  papers: 200,
  labs: 24,
  projects: 12,
};
