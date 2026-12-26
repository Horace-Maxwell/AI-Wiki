import type { Data } from './tiny-gpt';
import { promptTokens } from './tiny-gpt';

/** Reconstruct the actual token stream, so blank lines and unusual whitespace
 * have identical semantics in Python and JS. Only JSON literals cross over. */
export function pythonSnapshot(code: string, data: Data, query: string, rates: number[]) {
  const words = (ids: number[]) => ids.map((i) => data.vocab[i]!).join(' ');
  const lines = (rows: number[][]) =>
    JSON.stringify(rows.map((ids) => words(ids.slice(1, -1))).join('\n'));
  const variables: Record<string, string> = {
    train: lines(data.train),
    held_out: lines(data.test),
    prompt: JSON.stringify(words((promptTokens(data, query) ?? [0]).slice(1))),
    rates: JSON.stringify(rates),
  };
  return code.replace(
    /^(train|held_out|prompt|rates) = .*$/gm,
    (_, name) => name + ' = ' + variables[name],
  );
}
