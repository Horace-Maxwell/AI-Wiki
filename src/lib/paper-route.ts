import type { PaperGuide } from './types';
import copies from '../data/paper-copies.json';

/** The original publication stays attached to its checked edition. An
 * alternate version has its own page numbering, or no page link at all. */
type Copy = { url: string; pages: (number | null)[] };
const checkedCopies = new Map<string, Copy>(Object.entries(copies));
export function readingCopy(id: string, index?: number) {
  const entry = checkedCopies.get(id);
  if (!entry) return;
  const page = index === undefined ? null : (entry.pages[index] ?? null);
  return {
    url: entry.url + (page ? '#page=' + page : ''),
    page,
    preprint: entry.pages.length === 0,
  };
}

export function evidenceLink(paper: Pick<PaperGuide, 'url' | 'where'>, index: number) {
  const { at, page } = paper.where[index]!;
  // Follow the edition used for the reading copy. A stored “1” in an
  // HTML transcript is the whole document, not page one of a PDF.
  const u = new URL(paper.url);
  if (u.hostname === 'arxiv.org') u.pathname = u.pathname.replace(/^\/(?:abs|html)\//, '/pdf/');
  const pdf =
    u.pathname.endsWith('.pdf') || (u.hostname === 'arxiv.org' && u.pathname.startsWith('/pdf/'));
  if (!pdf || !page) return { at, page: undefined, href: paper.url };
  u.hash = 'page=' + page;
  return { at, page, href: u.href };
}

export type Vocabulary = { term: string; means: string };
export type Piece = { text: string; entry?: number };
/** Only link a literal term in this guide, once per passage. Latin word
 * boundaries keep "AI" out of words such as "train". Never change prose. */
export function termPieces(line: string, words: Vocabulary[]): Piece[] {
  const matches: { start: number; end: number; entry: number }[] = [];
  for (const [entry, word] of words.entries()) {
    const short = word.term.split(/[（(]/)[0]!.trim();
    if ([...short].length < 2) continue;
    const ascii = /^[A-Za-z0-9]/.test(short);
    const example = short.replace(/[.*+?^$()|[\]\\]/g, '\\$&');
    const re = new RegExp(
      (ascii ? '(?<![A-Za-z0-9_])' : '') + example + (ascii ? '(?![A-Za-z0-9_])' : ''),
      ascii && short.toUpperCase() !== short ? 'iu' : 'u',
    );
    const match = re.exec(line);
    if (match) matches.push({ start: match.index, end: match.index + match[0].length, entry });
  }
  const result: Piece[] = [];
  let offset = 0;
  for (const { start, end, entry } of matches.sort((a, b) => a.start - b.start || b.end - a.end)) {
    if (start < offset) continue;
    if (start > offset) result.push({ text: line.slice(offset, start) });
    result.push({ text: line.slice(start, end), entry });
    offset = end;
  }
  if (offset < line.length) result.push({ text: line.slice(offset) });
  return result;
}
