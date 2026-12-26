import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import katex from 'katex';
import { demoFor } from '../src/data/paper-experiments';
import type { Bilingual, PaperGuide, Source } from '../src/lib/types';
import type { Review } from '../src/data/research/review';

type RecordOfCheck = {
  id: string;
  paperSource: string;
  checked: string;
  reviewer: string;
  status: 'ai-self-check';
  method: string;
  original: string;
  companion: { url: string; authors: string; year: number };
  notes: string;
  textSHA256: string;
  contextSHA256: string;
};
export type ResearchManifest = { schema: 1; items: RecordOfCheck[] };
const hex = (v: string) => createHash('sha256').update(v).digest('hex');

/** Includes the two language summaries, bibliography entry, topic associations and worked example. */
export const contextDigest = (p: PaperGuide, s: Source) =>
  hex(JSON.stringify([p, s, demoFor.get(p.id) ?? null]));
export const textDigest = (id: string) => {
  if (!/^[a-z0-9-]+$/.test(id)) throw Error('Invalid review id');
  return hex(readFileSync(`src/data/research/${id}.ts`, 'utf8').replaceAll('\r\n', '\n'));
};

/** Make mismatches visible and never count a record that failed the gate.
 * This ties the editorial evidence to the checked files. It cannot judge a translation. */
export function inspectResearch(
  reviews: Review[],
  papers: PaperGuide[],
  sources: Source[],
  ledger: ResearchManifest,
) {
  const errors: string[] = [];
  const checked = new Set<string>();
  const listed = new Set<string>();
  const sourceById = new Map(sources.map((s) => [s.id, s]));
  const paperById = new Map(papers.map((p) => [p.id, p]));
  const safe = (url: string) => {
    try {
      const dest = new URL(url);
      return dest.protocol === 'https:' && !dest.username && !dest.password;
    } catch {
      return false;
    }
  };
  if (ledger.schema !== 1 || ledger.items.length !== reviews.length)
    errors.push('Unexpected research ledger version or size');
  for (const r of reviews) {
    const before = errors.length;
    const require = (ok: unknown, key: string) => {
      if (!ok) errors.push(`Research ${r.id}: ${key}`);
    };
    const present = (s?: string) =>
      typeof s === 'string' && s.trim().length > 0 && !/[\x60]|(?:TODO|FIXME)\b/i.test(s);
    const both = (v: Bilingual | undefined, name: string, allowLiteral = false) => {
      const english = v?.en,
        chinese = v?.zh;
      require(present(english) && present(chinese), name + ' missing or unfinished');
      if (!allowLiteral)
        require(english !== chinese &&
          /\p{Script=Han}/u.test(chinese ?? '') &&
          /[a-z]/i.test(english ?? ''), name + ' translation');
    };
    const p = paperById.get(r.id);
    const source = p && sourceById.get(p.source);
    const row = ledger.items.filter((item) => item.id === r.id);
    const entry = row[0];
    require(!listed.has(r.id) && row.length === 1, 'duplicate or missing record');
    listed.add(r.id);
    require(!!p && !!source && !!entry, 'paper or source link');
    if (!p || !entry || !source) continue;
    require(p.source === entry.paperSource &&
      !!source.authors &&
      p.url === source.url &&
      p.topics.length > 0 &&
      !!p.year, 'bibliography');
    require(entry.original === (r.fullText ?? p.url) &&
      safe(entry.original) &&
      present(r.edition), 'edition');
    require(entry.companion.url === r.next.url &&
      safe(r.next.url) &&
      r.next.url !== entry.original &&
      r.next.url !== p.url &&
      !!r.next.title &&
      !!entry.companion.authors &&
      Number.isInteger(entry.companion.year) &&
      entry.companion.year <= Number(entry.checked.slice(0, 4)), 'companion paper');
    if (r.next.guide)
      require(paperById.has(r.next.guide) && r.id !== r.next.guide, 'related guide');
    require(entry.status === 'ai-self-check' &&
      present(entry.reviewer) &&
      present(entry.method) &&
      present(entry.notes) &&
      /^\d{4}-\d{2}-\d{2}$/.test(entry.checked) &&
      !Number.isNaN(Date.parse(entry.checked)) &&
      Number(entry.checked.slice(0, 4)) >= p.year, 'review provenance');
    require(textDigest(r.id) === entry.textSHA256, 'changed text, recheck before publication');
    require(contextDigest(p, source) ===
      entry.contextSHA256, 'changed bibliography, demo or short guide');
    for (const key of [
      'baseline',
      'mechanism',
      'walk',
      'experiment',
      'interpretation',
      'caveat',
      'locations',
      'question',
    ] as const)
      both(r[key], key);
    both(r.next.where, 'companion locator');
    both(r.next.lesson, 'follow-up');
    require(r.checks.length >= 2, 'missing questions');
    for (const [question, answer] of r.checks) {
      both(question, 'question');
      both(answer, 'answer');
    }
    require(new Set(r.checks.map(([q]) => q.en)).size === r.checks.length, 'repeated question');
    require(present(r.formula), 'formula');
    try {
      katex.renderToString(r.formula, {
        displayMode: true,
        strict: 'error',
        trust: false,
        throwOnError: true,
      });
    } catch {
      require(false, 'invalid equation');
    }
    const { title, at, metric, unit, kind, direction, precision, rows, pair } = r.comparison;
    for (const [label, value] of Object.entries({ title, at, metric })) both(value, label);
    require((kind === 'reported' || kind === 'example') &&
      ['lower', 'higher', 'neutral'].includes(direction) &&
      rows.length >= 2, 'comparison semantics');
    require(Number.isInteger(precision) &&
      precision >= 0 &&
      precision <= 6, 'comparison precision');
    require(pair.length === 2 &&
      pair[0] !== pair[1] &&
      pair.every((i) => Number.isInteger(i) && rows[i]), 'starting pair');
    for (const [name, v] of rows) {
      both(name, 'row caption', true);
      require(Number.isFinite(v) &&
        Math.abs(v * 10 ** precision - Math.round(v * 10 ** precision)) < 1e-7, 'printed value');
      if (unit === '%') require(v >= 0 && v <= 100, 'percentage bounds');
    }
    for (const locale of ['en', 'zh'] as const)
      require(new Set(rows.map(([name]) => name[locale])).size === rows.length, 'duplicate ' +
        locale +
        ' label');
    if (errors.length === before) checked.add(r.id);
    else checked.delete(r.id);
  }
  for (const record of ledger.items)
    if (!listed.has(record.id)) errors.push('Orphan research record ' + record.id);
  return { errors, count: checked.size };
}
