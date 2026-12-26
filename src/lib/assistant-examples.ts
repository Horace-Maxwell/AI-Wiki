import type { Locale } from './types';
import { fitTurns } from './lesson-code';

/** Hand-labelled evidence in a fictional shop. The vectors are deliberately
 * tiny and span hours, price, ingredients in that order. A high dot product
 * is only a retrieval signal. A page can rank first and lack the answer. */
export const pageVectors = [
  [5, 0, 0],
  [0, 5, 1],
  [0, 1, 5],
] as const;
export const questions = [
  [3, 0, 0],
  [0, 3, 1],
  [0, 0, 3],
  [1, 3, 1],
] as const;

export function retrieveShop(question: number, hidden: number | null = null) {
  const q = questions[question]!;
  const rows = pageVectors.map((v, i) => {
    const terms = v.map((n, c) => n * q[c]!);
    return { i, v, terms, score: terms.reduce((a, b) => a + b, 0), enabled: i !== hidden };
  });
  const best = rows
    .filter((r) => r.enabled && r.score > 0)
    .sort((a, b) => b.score - a.score || a.i - b.i)[0];
  return { q, rows, best, hasEvidence: !!best && best.i === question };
}

export type SumOutcome =
  | { kind: 'ok'; numbers: number[]; running: number[]; request: string; result: string }
  | { kind: 'empty' | 'bad' | 'many' | 'limit' };
/** Fixed tool registry for this demo. Only sum is available, and every
 * argument must be valid before any calculation or result is returned. */
export function runSum(request: string): SumOutcome {
  const [command, tool, ...parts] = request.trim().split(/\s+/);
  if (command !== 'CALL' || tool !== 'sum') return { kind: 'bad' };
  if (parts.length === 0) return { kind: 'empty' };
  if (parts.length > 12) return { kind: 'many' };
  if (parts.some((p) => !/^[-+]?(?:\d+(?:\.\d{0,6})?|\.\d{1,6})$/.test(p))) return { kind: 'bad' };
  const numbers = parts.map(Number);
  if (numbers.some((v) => !Number.isFinite(v) || Math.abs(v) > 1000000)) return { kind: 'limit' };
  let total = 0;
  const running = numbers.map((n) => {
    // At most 12 × 1,000,000 × 10^6 = 12 × 10^12, safe in Number.
    total += Math.round(n * 1e6);
    return total / 1e6;
  });
  return { kind: 'ok', numbers, request, running, result: 'RESULT ' + running.at(-1) };
}

export function prepareSum(text: string) {
  const args = text.split(/[\s,，、]+/).filter(Boolean);
  return runSum(['CALL', 'sum', ...args].join(' '));
}

const chat = {
  en: [
    ['User', 'My stand sells cold tea.'],
    ['Assistant', 'Nice! How can I help?'],
    ['User', 'A cup costs 6 dollars.'],
    ['Assistant', 'Good to know.'],
    ['User', 'I sold 84 cups today.'],
    ['Assistant', 'That is a busy day.'],
    ['User', 'How much did I earn?'],
  ],
  zh: [
    ['User', '我的小摊卖冷饮。'],
    ['Assistant', '不错！要我帮什么？'],
    ['User', '一杯卖6元。'],
    ['Assistant', '好的，知道了。'],
    ['User', '今天卖了84杯。'],
    ['Assistant', '今天生意很好。'],
    ['User', '我一共收了多少钱？'],
  ],
} as const;

/** A suffix of whole messages, in words (English) or Unicode code points
 * (Chinese, including punctuation and digits). Tags and output use no room
 * in this toy policy. Real tokenizers do not count these units. */
export function conversationWindow(locale: Locale, sent: number, room: number) {
  const turns = chat[locale].map(([who, text]) => ({
    who,
    text,
    size: locale === 'zh' ? [...text].length : text.split(' ').length,
  }));
  const sizes = turns.map((t) => t.size);
  const total = (xs: number[]) => xs.reduce((a, b) => a + b, 0);
  const available = turns.slice(0, 2 * sent - 1);
  const cut = fitTurns(
    available.map((t) => t.size),
    room,
  );
  const used = total(sizes.slice(cut, available.length));
  const full = total(sizes);
  const priceFits = total(sizes.slice(2));
  const cupsFit = total(sizes.slice(4));
  return {
    turns,
    available,
    cut,
    used,
    full,
    priceFits,
    cupsFit,
    price: sent >= 2 && cut <= 2,
    cups: sent >= 3 && cut <= 4,
  };
}
