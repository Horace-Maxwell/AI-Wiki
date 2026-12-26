import type { Question } from './lesson-questions';
import { today, type Progress } from './progress';
export const reviewLength = 8;
export interface Ticket {
  key: string;
  order: number[];
  tried: number[];
  x?: number;
  revealed?: boolean;
}
export interface Review {
  tickets: Ticket[];
  at: number;
  queue: string;
}
function shuffled<T>(list: T[], random: () => number) {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j]!, out[i]!];
  }
  return out;
}
export function deal(
  pool: Question[],
  kind: string,
  seen: Progress['practice'],
  random: () => number = Math.random,
): Review {
  const day = today();
  const ordered = shuffled(pool, random).sort(
    (a, b) => (seen[a.key]?.[1] ?? day) - (seen[b.key]?.[1] ?? day),
  );
  const tickets = shuffled(ordered.slice(0, reviewLength), random).map((q) => ({
    key: q.key,
    order: shuffled(
      q.options.map((_, i) => i),
      random,
    ),
    tried: [],
  }));
  return { at: 0, queue: kind, tickets };
}
export const ordered = (q: Question, ticket: Ticket) => ticket.order.map((k) => q.options[k]!);
export const answerAt = (ticket: Ticket, q: Question) =>
  ticket.order.findIndex((i) => q.options[i]?.right);
export const firstRight = (ticket: Ticket, q: Question) => ticket.tried[0] === answerAt(ticket, q);

/** Language handoff carries question keys and choice indices only. Validate
 * the permutation and each attempted answer against local content. */
export function recoverRound(value: unknown, bank: Map<string, Question>): Review | undefined {
  if (!value || typeof value !== 'object') return;
  const { tickets, at, queue } = value as Review;
  if (
    !Number.isInteger(at) ||
    at < 0 ||
    typeof queue !== 'string' ||
    !/^[a-z0-9-]{1,100}$/.test(queue) ||
    !Array.isArray(tickets) ||
    !tickets.length ||
    tickets.length > reviewLength ||
    at > tickets.length
  )
    return;
  const seen = new Set<string>();
  const valid: Ticket[] = [];
  for (const [i, row] of tickets.entries()) {
    if (!row || !bank.has(row.key) || seen.has(row.key)) return;
    seen.add(row.key);
    const q = bank.get(row.key)!;
    const n = q.options.length;
    const indices = (arr: number[]) =>
      Array.isArray(arr) &&
      arr.length <= n &&
      new Set(arr).size === arr.length &&
      arr.every((x) => Number.isInteger(x) && x >= 0 && x < n);
    if (
      !indices(row.order) ||
      row.order.length !== n ||
      !indices(row.tried) ||
      (i > at && row.tried.length)
    )
      return;
    const answer = answerAt(row, q);
    if (
      answer < 0 ||
      (i < at && row.tried.at(-1) !== answer) ||
      row.tried.slice(0, -1).includes(answer)
    )
      return;
    const x = Number.isFinite(row.x) ? row.x : undefined;
    valid.push({
      key: row.key,
      order: row.order,
      tried: row.tried,
      x,
      revealed: row.tried.length > 0 && row.revealed === true,
    });
  }
  return { at, tickets: valid, queue };
}
export function markTicket(r: Review, tried: number[], x: number, revealed: boolean): Review {
  const tickets = r.tickets.slice();
  tickets[r.at] = { ...tickets[r.at]!, tried, x, revealed };
  return { ...r, tickets };
}
