import { topics } from './catalogue';
import { plainWords } from './plain-words';
import type { Locale } from './types';

export interface GlossaryEntry {
  term: string;
  /** A word can mean different things in different topics; each meaning keeps its topic. */
  meanings: { topic: string; title: string; means: string }[];
}
const MOST = 4;

// The first character, in pinyin order, of every letter that starts a syllable.
const starts = [...'阿八嚓哒妸发旮哈讥咔垃妈拏噢妑七呥仨他屲夕丫帀'];
const initials = 'ABCDEFGHJKLMNOPQRSTWXYZ';

/** Every hard word explained above an article, in alphabetical order under its first letter. */
export function glossary(locale: Locale) {
  const order = new Intl.Collator(locale === 'zh' ? 'zh-Hans-CN' : 'en', { sensitivity: 'base' });
  const found = new Map<string, GlossaryEntry>();
  for (const topic of topics) {
    for (const { term, means } of plainWords[topic.id]?.[locale].words ?? []) {
      const name = term.trim().replace(/\s+/g, ' ');
      const entry = found.get(name.toLowerCase()) ?? { term: name, meanings: [] };
      found.set(name.toLowerCase(), entry);
      // "Token" at the start of one entry and "token" in another are one word.
      if (name === name.toLowerCase()) entry.term = name;
      if (entry.meanings.length < MOST)
        entry.meanings.push({ topic: topic.id, title: topic.title[locale], means });
    }
  }
  const letter = (term: string) => {
    const first = term
      .replace(/^[^\p{L}\p{N}]+/u, '')
      .charAt(0)
      .toUpperCase();
    if (/[A-Z]/.test(first)) return first;
    if (/[㐀-鿿]/.test(first)) {
      const at = starts.findLastIndex((s) => order.compare(s, first) <= 0);
      return initials[Math.max(at, 0)]!;
    }
    return '#';
  };
  const groups = new Map<string, GlossaryEntry[]>();
  for (const entry of [...found.values()].sort((a, b) => order.compare(a.term, b.term))) {
    const key = letter(entry.term);
    groups.set(key, [...(groups.get(key) ?? []), entry]);
  }
  return [...groups].sort(([a], [b]) => (a === '#' ? 1 : b === '#' ? -1 : a < b ? -1 : 1));
}
