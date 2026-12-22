import data from '../data/plain-words.json';
import type { Locale } from './types';

export interface PlainWords {
  /** What it is, for someone who knows nothing about AI. */
  what: string;
  /** One everyday example. */
  like: string;
  /** Where the reader meets it, or what goes wrong without it. */
  why: string;
  words: { term: string; means: string }[];
}
type Entry = { lesson: string | null } & Record<Locale, PlainWords>;

export const plainWords = data as unknown as Record<string, Entry | undefined>;
