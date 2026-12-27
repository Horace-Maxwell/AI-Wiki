/** Recognise notation in authored math. A letter such as W, H, p, π or θ
 * can change roles even within one page. Use explicit operators and
 * structures, never a guess about a variable. Keep TeX text runs out. */
export const signs = {
  unify: '≐',
  identified: '≡',
  labelled: '⟶',
  repeated: 'a*',
  independent: '⫫',
  array: '[i,j]',
  matrix: '[ ]',
  times: '×',
  dot: '⋅',
  limit: 'lim',
  choose: '(n k)',
  sine: 'sin',
  cosine: 'cos',
  tanh: 'tanh',
  implication: '⇒',
  arrow: '→',
  timescale: 'O(·)',
  brackets: '[a,b]',
  equality: '=',
  conjunction: '⋀',
  transpose: 'Aᵀ',
  softmax: 'softmax',
  partial: '∂',
  gradient: '∇',
  sum: '∑',
  product: '∏',
  fraction: 'a/b',
  root: '√',
  logarithm: 'log',
  exponential: 'exp',
  integral: '∫',
  expectation: '𝔼',
  variance: 'Var',
  probability: 'Pr',
  given: 'P(·|·)',
  argmax: 'arg max',
  argmin: 'arg min',
  maximum: 'max',
  minimum: 'min',
  norm: '‖x‖',
  pairwise: '⊙',
  belongs: '∈',
  real: 'ℝ',
  intersection: '∩',
  union: '∪',
  subset: '⊆',
  forall: '∀',
  exists: '∃',
  negate: '¬',
  both: '∧',
  either: '∨',
  equivalent: '⇔',
  less: '≤',
  more: '≥',
  approx: '≈',
  unequal: '≠',
  update: '←',
  abs: '|x|',
  floor: '⌊x⌋',
  ceil: '⌈x⌉',
  index: 'xᵢ',
  power: 'x²',
  hat: 'ŷ',
} as const;
export type Sign = keyof typeof signs;

// Longest command wins. For example, \\infty is not \\in and
// \\arg\\max has a different answer from \\max.
const keywords: Record<string, Sign> = {
  cdot: 'dot',
  times: 'times',
  lim: 'limit',
  binom: 'choose',
  tbinom: 'choose',
  dbinom: 'choose',
  sin: 'sine',
  cos: 'cosine',
  tanh: 'tanh',
  Rightarrow: 'implication',
  Longrightarrow: 'implication',
  implies: 'implication',
  to: 'arrow',
  rightarrow: 'arrow',
  longrightarrow: 'arrow',
  bigwedge: 'conjunction',
  softmax: 'softmax',
  partial: 'partial',
  nabla: 'gradient',
  sum: 'sum',
  prod: 'product',
  frac: 'fraction',
  tfrac: 'fraction',
  dfrac: 'fraction',
  sqrt: 'root',
  log: 'logarithm',
  ln: 'logarithm',
  exp: 'exponential',
  int: 'integral',
  iint: 'integral',
  iiint: 'integral',
  Pr: 'probability',
  Var: 'variance',
  var: 'variance',
  argmax: 'argmax',
  argmin: 'argmin',
  max: 'maximum',
  min: 'minimum',
  lVert: 'norm',
  odot: 'pairwise',
  in: 'belongs',
  cap: 'intersection',
  cup: 'union',
  subseteq: 'subset',
  forall: 'forall',
  exists: 'exists',
  neg: 'negate',
  lnot: 'negate',
  land: 'both',
  lor: 'either',
  iff: 'equivalent',
  Leftrightarrow: 'equivalent',
  Longleftrightarrow: 'equivalent',
  le: 'less',
  leq: 'less',
  leqslant: 'less',
  ge: 'more',
  geq: 'more',
  geqslant: 'more',
  approx: 'approx',
  ne: 'unequal',
  neq: 'unequal',
  leftarrow: 'update',
  lfloor: 'floor',
  lceil: 'ceil',
  hat: 'hat',
  widehat: 'hat',
};
export function notation(tex: string): Sign[] {
  const result = new Set<Sign>();
  const source = tex
    .replace(/\\\\/g, ' ')
    .replace(/\\(?:text|textrm|texttt|mbox)\s*\{(?:[^{}]|\{[^{}]*\})*\}/g, ' ')
    .replace(
      /\\(?:operatorname\*?|mathrm|rm)\s*\{\s*(arg\s*(?:max|min)|softmax|Var|var|Pr|max|min|exp|log|ln)\s*\}/g,
      (_, s: string) => '\\' + s.replace(/\s/g, '') + ' ',
    )
    .replace(/\\arg\s*(?:\\[,;! ]\s*)*\\(min|max)(?![A-Za-z])/g, '\\arg$1')
    .replace(/\\mathbb\s*(?:\{\s*([RE])\s*\}|([RE])(?![a-zA-Z]))/g, (_, a, b) =>
      (a || b) === 'R' ? '\\realNumbers ' : '\\expectedValue ',
    )
    .replace(/\\realNumbers\s*\^\s*(?:\{[^{}]*\}|\d+)/g, '\\realNumbers ')
    .replace(/\^\s*(?:\{\s*)?\\!\s*\\top(?![a-zA-Z])/g, '^\\top ')
    .replace(/\\sqrt\s*\[[^\]]*\]/g, ' ');
  if (/\\begin\{array\}/.test(source)) result.add('array');
  if (/\\perp\s*(?:\\!\s*)*\\perp\b/.test(source)) result.add('independent');
  if (/\\xrightarrow\{/.test(source)) result.add('labelled');
  if (/\\doteq(?![a-zA-Z])/.test(source)) result.add('unify');
  if (/\\begin\{(?:bmatrix|pmatrix|Bmatrix|matrix)\}/.test(source)) result.add('matrix');
  const given =
    /\b[Pp]\s*(?:_\w+|_\{[^}]+\})?\s*(?:\\(?:left|big|Big|bigl|Bigl)\s*)?[(\[]|\\Pr(?![a-zA-Z])/.test(
      source,
    );
  const tokens =
    /\^\s*(?:\{\s*)?\\top(?![a-zA-Z])|\\[a-zA-Z]+|_\s*(?=[\w{\\])|\^\s*(?:\{\s*[1-9]\d*\s*\}|[1-9])/g;
  for (const match of source.matchAll(tokens)) {
    const token = match[0];
    if (token.startsWith('^')) {
      if (token.endsWith('\\top')) result.add('transpose');
      else {
        // A limit above a sum or integral is not an exponent.
        const before = source.slice(0, match.index);
        if (
          !/\\(?:sum|prod|i{1,3}nt|bigcup|bigcap|bigwedge|bigvee)(?:\s*_(?:\{[^{}]*\}|\\[a-zA-Z]+|.))?\s*$/.test(
            before,
          )
        )
          result.add('power');
      }
      continue;
    }
    if (token.startsWith('_')) {
      result.add('index');
      continue;
    }
    const key = token.slice(1);
    if (key === 'realNumbers') result.add('real');
    else if (key === 'expectedValue') result.add('expectation');
    else if (key === 'mid' && given) result.add('given');
    else if (key === 'lvert' && source.includes('\\rvert')) result.add('abs');
    else if (Object.hasOwn(keywords, key)) result.add(keywords[key]!);
  }
  if (!result.size) {
    // Keep simple signs from crowding out a technical expression.
    if (/\\equiv(?![a-zA-Z])/.test(source)) result.add('identified');
    else if (/(?:\\mathrm\{is.*?a\}\)|\ba)\^\*/.test(source)) result.add('repeated');
    else if (/\bO\s*(?:\\(?:!|bigl?|Bigl?|left)\s*)*\(/.test(source)) result.add('timescale');
    else if (/^\s*\[\s*\d+(?:\s*,\s*\d+)+\s*\]\s*[.]?\s*$/.test(source)) result.add('brackets');
    else if (/(?<![:<>])=/.test(source)) result.add('equality');
  }
  // Indices and exponents occur on nearly every line. Lead with more
  // specific operations, and keep notation shared by both expressions once.
  const rank = (s: Sign) =>
    s === 'power' || s === 'index' || s === 'times' || s === 'dot' || s === 'arrow'
      ? 2
      : s === 'fraction' || s === 'less' || s === 'more'
        ? 1
        : 0;
  return [...result].sort((a, b) => rank(a) - rank(b));
}
