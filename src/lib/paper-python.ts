import type { ProgramSnapshot } from './studio-program';
import { traceValue } from './paper-trace';
import type { Trace } from './paper-trace';
import type { Recipe } from '../data/paper-python';
import type { Locale } from './types';

/** Print unrounded intermediate values to twelve significant digits. Expose actual
 * arithmetic, not a lookup of the precomputed answers. The import list and names
 * are part of the authored example. No snippet runs until the reader requests it. */
export function paperProgram(t: Trace, recipe: Recipe, index: number, locale: Locale): string {
  const row = t.rows[index];
  if (!row || !Number.isFinite(row[0])) throw new RangeError('Invalid example');
  const source = recipe.expressions.join(' ');
  const uses = [
    ...new Set([...source.matchAll(/\b(log2?|sqrt|exp|floor|ceil)\(/g)].map((m) => m[1]!)),
  ].sort();
  const program: string[] = [];
  if (uses.length) program.push('from math import ' + uses.join(', '), '');
  const [name] = recipe.names;
  program.push('# ' + t.input[locale], name + ' = ' + String(row[0]));
  recipe.expressions.forEach((expr, i) => {
    const variable = recipe.names[i + 1]!;
    program.push(
      '',
      '# ' + (i + 1) + '. ' + t.steps[i]!.label[locale],
      variable + ' = ' + expr,
      'print("' + variable + ' =", format(' + variable + ', ".12g"))',
    );
  });
  return program.join('\n');
}

export function walkthroughProgram(
  t: Trace,
  recipe: Recipe,
  index: number,
  locale: Locale,
): ProgramSnapshot {
  const code = paperProgram(t, recipe, index, locale);
  const values = t.rows[index]!;
  return {
    key: String(index),
    setting: traceValue(values[0]!),
    names: recipe.names,
    values,
    labels: [t.input, ...t.steps.map((s) => s.label)].map((l) => l[locale]),
    code,
  };
}
